from hashlib import sha256
import json
import unittest

from e20_formula_admission import BY_ID, LIVE, PREMATCH, plan


def pin(value):
    return sha256(value.encode()).hexdigest()


def fixture():
    ids = list(BY_ID) + [str(i) for i in range(100, 100 + 511 - len(BY_ID))]
    return (("slot_id,family\n"+"\n".join(i+",DEMO" for i in ids)).encode(),
            json.dumps({"schema":"futodds-v6-independent-formula-registry-v1",
                        "entries":[{"id":i} for i in ids[:135]]}).encode())


class AdmissionTest(unittest.TestCase):
    def make(self, tokens=(), source=LIVE, prior=(), change=None):
        a,b = fixture()
        recipes = {name:{field:pin(f"{name}-{field}") for field in
                         ("code_sha256","oracle_sha256","tolerance_sha256","runtime_sha256")}
                   for name in ("COUNT_ARITHMETIC","XG_POSITIONAL_ARITHMETIC")}
        if change:
            recipes[change]["tolerance_sha256"] = pin("replacement tolerance")
        return plan(a,b,catalog_sha=sha256(a).hexdigest(),priority_sha=sha256(b).hexdigest(),
                    source=source,scope_sha=pin("scope"),
                    capabilities={name:dict(source=source, scope_sha256=pin("scope"),
                                            input_sha256=pin(name)) for name in tokens},
                    recipe_pins=recipes,reusable_keys=prior)

    def test_explicit_census_not_certification(self):
        report=self.make(("CAPTURED_SCORE_COHORT",))
        rows=report["rows"]
        self.assertEqual(len({x["id"] for x in rows}),511)
        self.assertEqual(sum(r["priority_e08"] for r in rows),135)
        self.assertTrue(all(r["priority_e08"] for r in rows[:135]))
        self.assertFalse(report["certifies"])
        self.assertFalse(report["implements_execution"])
        result={r["id"]:r for r in rows}
        self.assertEqual(result["3"]["missing"],["QUALIFIED_DIXON_COLES_RHO"])
        self.assertEqual(result["3"]["state"],"INPUT_MISSING")
        self.assertEqual(result["100"]["state"],"UNKNOWN_REQUIREMENTS")

    def test_xg_and_tolerance_only_invalidate_explicit_family(self):
        before=self.make(("CAPTURED_SCORE_COHORT",))["rows"]
        prior=tuple(r["run_key"] for r in before if r["run_key"])
        inputs=("CAPTURED_SCORE_COHORT","PINNED_POSITIONAL_XG_PAIRS")
        after=self.make(inputs,prior=prior)["rows"]
        self.assertEqual({r["id"] for r in after if r["state"]=="PLAN_EXECUTION"},{"9"})
        self.assertEqual({r["id"] for r in after if r["state"]=="REUSE"},{"1","2","8","QR04"})
        prior+=tuple(r["run_key"] for r in after if r["state"]=="PLAN_EXECUTION")
        changed=self.make(inputs,prior=prior,change="XG_POSITIONAL_ARITHMETIC")["rows"]
        self.assertEqual({r["id"] for r in changed if r["state"]=="PLAN_EXECUTION"},{"9"})
        ready=self.make(inputs+("QUALIFIED_DIXON_COLES_RHO",),prior=prior)["rows"]
        self.assertEqual({r["id"] for r in ready if r["state"]=="PLAN_EXECUTION"},set())
        self.assertEqual(next(r for r in ready if r["id"]=="3")["state"],"RUNNER_NOT_QUALIFIED")

    def test_sources_not_crossed(self):
        with self.assertRaisesRegex(ValueError,"cross-source"):
            self.make(("PINNED_POSITIONAL_XG_PAIRS",),source=PREMATCH)
        csv=self.make(("CSV_DERIVED_FT_COHORT",),source=PREMATCH)["rows"]
        self.assertEqual({r["id"] for r in csv if r["state"]=="PLAN_EXECUTION"},{"1","2","8","QR04"})
        self.assertEqual(next(r for r in csv if r["id"]=="9")["state"],"NO_REGISTERED_ROUTE_FOR_SOURCE")

    def test_duplicate_catalog_or_scope_mismatch(self):
        a,b=fixture()
        for bad,binding in ((a.replace(b"100,DEMO",b"101,DEMO"),
                              dict(source=LIVE,scope_sha256=pin("scope"),input_sha256=pin("scores"))),
                             (a,dict(source=LIVE,scope_sha256=pin("other"),input_sha256=pin("scores")))):
            with self.assertRaises(ValueError):
                plan(bad,b,catalog_sha=sha256(bad).hexdigest(),priority_sha=sha256(b).hexdigest(),
                     source=LIVE,scope_sha=pin("scope"),capabilities={"CAPTURED_SCORE_COHORT":binding},
                     recipe_pins={})
