import unittest
from choose_missing_gates import FIELDS,P,choose

def row(i,na=True,**kw):
    d=dict.fromkeys(FIELDS,"PENDING")
    if na:
        d.update(dict.fromkeys(P,"NOT_APPLICABLE"))
    d.update({"id":i,"training_na_reason":"pure finite formula" if na else "",
              "certified":"False","named_or_scoped_observations":"REAL_DATA"})
    d.update(kw)
    return d

class MissingGates(unittest.TestCase):
    def test_scope_and_explicit_priority(self):
        rows=[row("3",False),row("20"),row("1")]
        out=choose(rows,"a"*40,"a"*40,{"20"})
        self.assertEqual([x["id"] for x in out],["20","1","3"])
        self.assertIn("REAL_DATA",out[0]["open_gates"])
        self.assertIn("REAL_DATA",out[0]["known_observations_not_gate_passes"])

    def test_stale_and_nonapplicability_rejected(self):
        with self.assertRaisesRegex(ValueError,"stale"):
            choose([row("20")],"a"*40,"b"*40)
        with self.assertRaisesRegex(ValueError,"unsupported"):
            choose([row("20",REAL_DATA="NOT_APPLICABLE")],"a"*40,"a"*40)

    def test_certificate_with_missing_guard_rejected(self):
        with self.assertRaisesRegex(ValueError,"contradicts"):
            choose([row("20",certified="True")],"a"*40,"a"*40)
