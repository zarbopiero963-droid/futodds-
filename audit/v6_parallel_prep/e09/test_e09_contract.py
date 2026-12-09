import copy
from datetime import datetime, timedelta, timezone
import json
import unittest
from e09_contract import CATALOG_BLOB, PLAN_BLOB, PRE, LAB, NAMESPACES, NO_CLAIM, pinned, classify, check_invocation
from historical_form import Result, calculate

class TestScope(unittest.TestCase):
    def setUp(self):
        self.cat=json.loads(pinned("src/futodds/science/data/catalog_511.json", CATALOG_BLOB))
        self.plan=pinned("docs/ROADMAP_V6_EXECUTION_PLAN.md", PLAN_BLOB).decode()
        self.reg=classify(self.cat, self.plan)
        self.pre=self.fixture("I01","2026-01-01T10:59:59Z")
        self.lab=self.fixture("I68","2026-01-01T11:00:00Z")

    def fixture(self, ident, cutoff):
        f={k:v for k,v in self.reg[ident].items() if k not in {"module","symbol","scope_quarantined"}}
        available = "2026-01-01T10:59:58Z" if f["scope"] == "PRE_MATCH" else cutoff
        f.update(kickoff_at="2026-01-01T11:00:00Z",cutoff_at=cutoff,
                 inputs=[{"name":"synthetic_feature","available_at":available}])
        return f

    def rejects(self, changes):
        f=copy.deepcopy(self.pre)
        f.update(changes)
        with self.assertRaises((ValueError,TypeError)):
            check_invocation(self.reg,f)

    def test_inventory(self):
        self.assertEqual(len(self.reg),97)
        self.assertEqual({k for k,v in self.reg.items() if v["scope"]=="PRE_MATCH"},PRE)
        self.assertEqual({k for k,v in self.reg.items() if v["scope"]=="LIVE_LAB"},LAB)
        self.assertEqual(check_invocation(self.reg,self.pre)["evidence"],NO_CLAIM)
        self.assertEqual(check_invocation(self.reg,self.lab)["evidence"],NO_CLAIM)

    def test_duplicate_catalog(self):
        self.cat["slots"].append(next(x for x in self.cat["slots"] if x["slot_id"]=="I01"))
        with self.assertRaises(ValueError):
            classify(self.cat,self.plan)

    def test_crossover(self):
        self.rejects({"id":"I68"})
        self.rejects({"namespace":NAMESPACES["LIVE_LAB"]})

    def test_known_scope_discrepancies(self):
        for ident in ("I82", "I83"):
            self.assertTrue(self.reg[ident]["scope_quarantined"])
            with self.assertRaisesRegex(ValueError, "scope unresolved"):
                check_invocation(self.reg,self.fixture(ident,self.lab["cutoff_at"]))

    def test_scope_catalog(self):
        next(x for x in self.cat["slots"] if x["slot_id"]=="I68")["batch3_scope"]="PRE_MATCH"
        with self.assertRaises(ValueError):
            classify(self.cat,self.plan)

    def test_endpoints(self):
        self.rejects({"cutoff_at":self.pre["kickoff_at"]})
        self.lab["cutoff_at"]=self.pre["cutoff_at"]
        self.lab["inputs"][0]["available_at"]=self.pre["cutoff_at"]
        with self.assertRaises(ValueError):
            check_invocation(self.reg,self.lab)

    def test_future_and_naive(self):
        self.rejects({"inputs":[{"name":"f","available_at":"2026-01-01T12:00:00+01:00"}]})
        self.rejects({"cutoff_at":"2026-01-01T10:57:00"})

    def test_absence_and_duplicates(self):
        self.rejects({"inputs":[]})
        self.rejects({"inputs":self.pre["inputs"]*2})

    def test_claim_or_production(self):
        self.rejects({"production_enabled":True})
        self.rejects({"production_enabled":0})
        self.rejects({"evidence":"SCIENTIFICALLY_VALIDATED"})
        self.rejects({"science_certified":True})



    def test_prematch_publication_boundary_matches_historical_i43(self):
        fixture = self.fixture("I43", self.pre["cutoff_at"])
        cutoff = datetime(2026, 1, 1, 10, 59, 59, tzinfo=timezone.utc)
        kickoff = cutoff + timedelta(seconds=1)
        history = [
            Result(str(i), "A", "H", "P", cutoff - timedelta(days=6-i),
                   cutoff - timedelta(days=6-i) + timedelta(hours=2), "VERIFIED", 1, i)
            for i in range(5)
        ]
        evaluate = dict(league="A", team="H", cutoff=cutoff, kickoff=kickoff)
        baseline = calculate(history, **evaluate)
        # GA=(0,1,2,3,4): independent mean=2, sample variance=5/2.
        self.assertAlmostEqual(baseline["values"]["I43"], 2/(2+(5/2)**0.5), places=14)
        old_match = cutoff - timedelta(days=1)
        cases = (
            ("2026-01-01T11:59:58.999999+01:00", -1),
            ("2026-01-01T11:59:59+01:00", 0),
            ("2026-01-01T11:59:59.000001+01:00", 1),
        )
        for publication, micros in cases:
            with self.subTest(publication=publication):
                fixture["inputs"] = [{"name":"result6", "available_at":publication}]
                instant = datetime.fromisoformat(publication)
                self.assertEqual(instant, cutoff + timedelta(microseconds=micros))
                latest = Result("6", "A", "H", "P", old_match, instant, "VERIFIED", 1, 1000)
                actual = calculate(history + [latest], **evaluate)
                if micros < 0:
                    self.assertEqual(check_invocation(self.reg, fixture)["contract"], "PASS")
                    # GA=(1,2,3,4,1000): mean=202 and sample variance=199002.5.
                    self.assertAlmostEqual(actual["values"]["I43"], 202/(202+199002.5**0.5), places=14)
                else:
                    with self.assertRaisesRegex(ValueError, "available before cutoff"):
                        check_invocation(self.reg, fixture)
                    self.assertEqual(actual, baseline)

    def test_live_lab_still_admits_equal_publication_and_rejects_later(self):
        self.lab["inputs"][0]["available_at"] = "2026-01-01T12:00:00+01:00"
        self.assertEqual(check_invocation(self.reg, self.lab)["contract"], "PASS")
        self.lab["inputs"][0]["available_at"] = "2026-01-01T12:00:00.000001+01:00"
        with self.assertRaisesRegex(ValueError, "input unavailable at cutoff"):
            check_invocation(self.reg, self.lab)
