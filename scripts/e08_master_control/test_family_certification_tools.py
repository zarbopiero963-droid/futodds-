import ast
import json
from pathlib import Path
import tempfile
import unittest

import numerical_call_audit as ca
import reconcile_legacy_dependencies as rd

class StaticAudit(unittest.TestCase):
    def test_explicit_import_and_shadowing_distinguished(self):
        tree=ast.parse("from .baseline import estimate as est\ndef a(x): return est(x)\ndef b(est): return est(5)")
        self.assertEqual(ca.module_symbols(tree,"futodds.science.child",False)["est"],
                        "futodds.science.baseline.estimate")
        f=[x for _,x in ca.functions(tree,"futodds.science.child")]
        self.assertNotIn("est",ca.local_shadow(f[0]))
        self.assertIn("est",ca.local_shadow(f[1]))

    def test_hints_not_reported_as_proven_bugs(self):
        self.assertEqual(ca.hints(ast.parse("1-p",mode="eval").body),"UNIT_COMPLEMENT")
        self.assertIsNone(ca.hints(ast.parse("1+p",mode="eval").body))

    def test_scheduling_review_retains_registered_arc(self):
        g={"A":{"B"},"B":{"A"}}
        layers={"catalog":g,"registered_math":{"A":{"B"}},"registered_integration":{}}
        review={("A","B"):("CONCEPT","doc"),("B","A"):("CONCEPT","doc")}
        cycles,ordered=rd.reconcile(g,layers,review)
        self.assertEqual(cycles,[["A","B"]])
        self.assertEqual(ordered,{"A":{"B"},"B":set()})
        with self.assertRaisesRegex(ValueError,"coverage"):
            rd.reconcile(g,layers,{("A","B"):("CONCEPT","doc")})
