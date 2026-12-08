import copy
import json
import unittest
from e09_contract import CATALOG_BLOB, PLAN_BLOB, PRE, LAB, NAMESPACES, NO_CLAIM, pinned, classify, check_invocation

class TestScope(unittest.TestCase):
    def setUp(self):
        self.cat=json.loads(pinned("src/futodds/science/data/catalog_511.json", CATALOG_BLOB))
        self.plan=pinned("docs/ROADMAP_V6_EXECUTION_PLAN.md", PLAN_BLOB).decode()
        self.reg=classify(self.cat, self.plan)
        self.pre=self.fixture("I01","2026-01-01T10:59:59Z")
        self.lab=self.fixture("I68","2026-01-01T11:00:00Z")

    def fixture(self, ident, cutoff):
        f={k:v for k,v in self.reg[ident].items() if k not in {"module","symbol","scope_quarantined"}}
        f.update(kickoff_at="2026-01-01T11:00:00Z",cutoff_at=cutoff,
                 inputs=[{"name":"synthetic_feature","available_at":cutoff}])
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

