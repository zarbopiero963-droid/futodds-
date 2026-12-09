import os
import subprocess
from pathlib import Path
import tempfile
import unittest

import certification_controller as c

def inputs():
    ids=set(c.PURE)|{i for j in c.JOBS for i in j.ids}
    retained=sorted(ids)+[f"E{n}" for n in range(135-len(ids))]
    owner=[dict(slot_id=i,primary_pr="43") for i in retained]
    owner += [dict(slot_id=f"other{i}",primary_pr="45") for i in range(376)]
    ledger=dict(scope="PINNED_NAMED_EVIDENCE_ONLY",candidate_sha="a"*40,rows=[
        dict(id=i,reference={"status":"VERIFIED_NAMED_SYNTHETIC_AT_CANDIDATE"},
             gates={g:dict(status="OPEN_NAMED_CASES_OBSERVED") for g in ("FAST","HARD","REGRESSION")})
        for i in retained])
    return owner,ledger

class ControllerTests(unittest.TestCase):
    def test_scoped_real_not_full_gate_and_no_false_na(self):
        owner,proof=inputs()
        ledger=c.inventory(owner,proof,{"1"},{c.PURE["1"]:"b"*40})
        self.assertEqual(len(ledger),135)
        self.assertEqual(ledger["1"]["gates"]["MATH_REFERENCE"]["status"],"PASS")
        self.assertTrue(ledger["1"]["gates"]["REAL_DATA"]["observed"])
        self.assertEqual(ledger["1"]["gates"]["REAL_DATA"]["status"],"PENDING")
        self.assertEqual(ledger["1"]["gates"]["TRAINING"]["status"],"NOT_APPLICABLE")
        self.assertEqual(ledger["2"]["gates"]["TRAINING"]["status"],"NOT_APPLICABLE")
        self.assertEqual(ledger["8"]["gates"]["TRAINING"]["status"],"PENDING")
        self.assertFalse(any(r["certified"] for r in ledger.values()))

    def test_wrong_owner_and_duplicate_proof_fail_closed(self):
        owner,proof=inputs()
        with self.assertRaisesRegex(ValueError,"outside"):
            c.inventory(owner,proof,{"other0"},{})
        with self.assertRaisesRegex(ValueError,"duplicate"):
            c.inventory(owner,{**proof,"rows":[*proof["rows"],proof["rows"][0]]},set(),{})

    def test_routing_prefers_missing_real_ids(self):
        owner,proof=inputs()
        ledger=c.inventory(owner,proof,set(c.JOBS[0].ids),{})
        self.assertEqual(c.job_order(c.JOBS,ledger)[0].name,"head_to_head_series_a")

    def test_tampered_receipt_refused(self):
        with tempfile.TemporaryDirectory() as d:
            db=c.database(Path(d)/"state.sqlite")
            j=c.JOBS[0]
            key="p"
            item=c.canonical({"pin":key,"name":j.name,"ids":j.ids,"dataset_sha256":"a"*64,
                              "status":"SCOPED_ARITHMETIC_ONLY","metrics":{"scope":j.scope,
                                 "fixtures":1,"history_eligible":1,"home_away_eligible":1}})
            db.execute("INSERT INTO jobs VALUES (?,?,?)",(key,c.digest(item),item.decode()))
            self.assertEqual(c.checked_receipt(db,key,j,"a"*64)["status"],"SCOPED_ARITHMETIC_ONLY")
            db.execute("UPDATE jobs SET digest='bad'")
            with self.assertRaisesRegex(ValueError,"digest"):
                c.checked_receipt(db,key,j,"a"*64)
            db.close()

    def test_database_refuses_world_readable_existing(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"wrong";p.write_text("");os.chmod(p,0o644)
            with self.assertRaisesRegex(ValueError,"owner only"):
                c.database(p)

    def test_scoped_observation_does_not_hide_unrun_exact_recipe(self):
        owner,proof=inputs()
        ledger=c.inventory(owner,proof,{"34"},{})
        self.assertIn("period_share_series_a",[j.name for j in c.novel_jobs(c.JOBS,ledger)])
        ledger["34"]["gates"]["REAL_DATA"]=c.entry("PASS","exact receipt",True)
        self.assertNotIn("period_share_series_a",[j.name for j in c.novel_jobs(c.JOBS,ledger)])

    def test_scoped_observation_cannot_cross_candidate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"observed.json"
            content=c.canonical({"dataset":"d"*64,"scientific_source":"1"*40,
                "status":"REVIEWED_SCOPED_EVIDENCE_FOR_ROUTING_ONLY","rows":[
                {"id":"34","artifact_sha256":"e"*64}]})
            p.write_bytes(content)
            self.assertEqual(c.load_observations(p,c.digest(content),"d"*64,"1"*40),{"34"})
            with self.assertRaisesRegex(ValueError,"pin differs"):
                c.load_observations(p,c.digest(content),"d"*64,"2"*40)

    def test_exact_source_and_tree_checked_against_git(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve()
            def git(*args):
                return subprocess.check_output(["git","-C",d,*args],text=True).strip()
            git("init","-q")
            paths={"src/futodds/__init__.py","pyproject.toml","requirements.lock",
                   *(j.file for j in c.JOBS),*c.PURE.values()}
            for name in paths:
                p=root/name
                p.parent.mkdir(parents=True,exist_ok=True)
                p.write_text(name)
            git("add",".")
            git("-c","user.name=QA","-c","user.email=qa@example.invalid","commit","-qm","fixture")
            sha,tree=git("rev-parse","HEAD"),git("rev-parse","HEAD^{tree}")
            self.assertEqual(set(c.source_pins(root,root,sha,tree)),paths)
            with self.assertRaisesRegex(ValueError,"tree mismatch"):
                c.source_pins(root,root,sha,"f"*40)
            (root/"requirements.lock").write_text("stale")
            with self.assertRaisesRegex(ValueError,"pinned entry differs"):
                c.source_pins(root,root,sha,tree)


    def test_gate_requires_independently_nominated_nonzero_commit_and_head(self):
        pin={"candidate_sha":"a"*40,"pr_head":"b"*40}
        c.validate_ledger_pin(pin,"a"*40,"b"*40)
        for wrong in ("NOT_A_SHA","0"*40,"c"*40):
            with self.assertRaisesRegex(ValueError,"Git identity"):
                c.validate_ledger_pin(pin,wrong,"b"*40)

    def test_metric_free_receipt_not_accepted(self):
        j=c.JOBS[0]
        with self.assertRaisesRegex(ValueError,"positive"):
            c.validate_metrics(j,{"scope":j.scope})
