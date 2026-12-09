"""Synthetic evidence-miner regression witnesses."""
import hashlib
import io
import json
import unittest
import zipfile

from e08_reuse_suggestions import suggest

HEAD = "a"*40
METHOD = "test_registered_oracle"
MODULE = "tests.scientific.test_reference"

def encoded(value):
    return json.dumps(value, sort_keys=True).encode()

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def fixture(*, candidate=HEAD, extra="", count=3, wrong_hash=False, ambiguous=False):
    registry = encoded({"schema":"futodds-v6-independent-formula-registry-v1","entries":[{
        "id":"74","oracle":"tests/scientific/test_reference.py","case_counts":{METHOD:1},
        "version":"1","source":["src/reference.py"],"scope":"SYNTHETIC_OFFLINE_ONLY"}]})
    xml = (f'<testsuite><testcase classname="{MODULE}" name="{METHOD}"/>'
           '<testcase classname="other" name="test_slot_74_boundary[late]"/>'
           '<testcase classname="other" name="test_slot_74_skip"><skipped/></testcase>'
           + extra + "</testsuite>").encode()
    suites={g:{"tests":count,"errors":0,"failures":0,"skipped":1,"status":"PASS",
               "sha256":"0"*64 if wrong_hash else sha(xml)} for g in ("fast","hard")}
    verdict=encoded({"candidate_sha":candidate,"evidence_policy":"NO_CARRY_OVER_TO_A_DIFFERENT_SHA",
        "registered_formulas_in_this_gate":1,"proof":[{"id":"74","sha":candidate,
        "formula_version":"1","source":["src/reference.py"],"scope":"SYNTHETIC_OFFLINE_ONLY",
        "status":"REFERENCE_VERIFIED","expected_reference_cases":{METHOD:1},
        "passing_reference_cases":{METHOD:1}}],"suites":suites})
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w") as z:
        z.writestr("fast.xml",xml)
        z.writestr("hard.xml",xml)
        z.writestr("v6-science-report.json",verdict)
        if ambiguous:
            z.writestr("hidden/fast.xml",xml)
    return registry,buf.getvalue()

def run(registry,artifact,**options):
    return suggest(registry,artifact,candidate_sha=HEAD,registry_sha256=sha(registry),
                   artifact_sha256=options.pop("artifact_sha256",sha(artifact)),**options)

class EvidenceReuse(unittest.TestCase):
    def test_exact_vs_name_only_and_skipped_never_close(self):
        result=run(*fixture())
        self.assertEqual(result["certifications_added"],0)
        self.assertEqual(len(result["rows"]),2)
        for row in result["rows"]:
            self.assertEqual(row["accepted_exact_observations"],[(MODULE,METHOD)])
            self.assertEqual(row["proposed_name_only_review"],[("other","test_slot_74_boundary[late]")])
            self.assertEqual(row["gate_status"],"OPEN")

    def test_wrong_artifact_candidate_or_member_pin(self):
        for pair, opts in ((fixture(),{"artifact_sha256":"0"*64}),
                           (fixture(candidate="b"*40),{}),(fixture(wrong_hash=True),{})):
            with self.assertRaises(ValueError):
                run(*pair,**opts)

    def test_forged_and_ambiguous_suite_counts_refused(self):
        duplicates=f'<testcase classname="{MODULE}" name="{METHOD}"/>'
        for pair in (fixture(count=4),fixture(extra=duplicates,count=4),
                     fixture(extra='<testcase classname="unknown" name="test_case"><failure/></testcase>',count=4)):
            with self.assertRaises(ValueError):
                run(*pair)
