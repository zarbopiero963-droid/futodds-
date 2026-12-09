from dataclasses import replace
import unittest

from e08_gate_ledger import HISTORICAL_PIN, build, decode, exact_methods, junction, module_name, unique


class LedgerTest(unittest.TestCase):
    def test_exact_module_method_and_parameter(self):
        module=module_name("tests/scientific/test_formula.py")
        xml=b"""<testsuites><testsuite>
          <testcase classname="tests.scientific.test_formula" name="test_oracle[good]" />
          <testcase classname="tests.scientific.test_formula" name="test_oracle_else[good]" />
          <testcase classname="tests.other.test_formula" name="test_oracle[wrong_module]" />
          <testcase classname="tests.scientific.test_formula" name="test_oracleSuffix" />
        </testsuite></testsuites>"""
        _, methods=junction(xml)
        taken=exact_methods(module,{"test_oracle":1},methods,strict=True)
        self.assertEqual(taken,{"test_oracle":[{"node":"test_oracle[good]","result":"PASSED"}]})
        self.assertEqual(exact_methods(module,{"test_missing":1},methods),{})
        with self.assertRaisesRegex(ValueError,"unproven"):
            exact_methods(module,{"test_oracle":2},methods,strict=True)

    def test_skip_and_failure_not_synthetic_reference_proof(self):
        for result in ("skipped","failure","error"):
            raw=(f'<testsuite><testcase classname="tests.x" name="test_oracle">'
                 f'<{result}/></testcase></testsuite>').encode()
            _, methods=junction(raw)
            with self.subTest(result=result), self.assertRaisesRegex(ValueError,"unproven"):
                exact_methods("tests.x",{"test_oracle":1},methods,strict=True)

    def test_duplicate_entities_rejected(self):
        with self.assertRaisesRegex(ValueError,"duplicate exact"):
            junction(b'<testsuite><testcase classname="m" name="test_x"/>'
                     b'<testcase classname="m" name="test_x"/></testsuite>')
        with self.assertRaisesRegex(ValueError,"unexpected JUnit"):
            junction(b'<!DOCTYPE testsuite><testsuite/>')
        with self.assertRaisesRegex(ValueError,"nonunique"):
            unique([{"id":"SD02"},{"id":"SD02"}],"id")
        with self.assertRaisesRegex(ValueError,"duplicate JSON"):
            decode(b'{"closure":"OPEN","closure":"PASS"}')

    def test_unpinned_registry_not_interpreted(self):
        with self.assertRaisesRegex(ValueError,"registry or plan pin"):
            build(b'{"entries":[]}',b"",b"")


class PinTests(unittest.TestCase):
    def test_candidate_pin_rejects_bad_identity(self):
        with self.assertRaisesRegex(ValueError, "Git identity"):
            replace(HISTORICAL_PIN, candidate="main")

    def test_artifact_pin_rejects_untrusted_bytes(self):
        from e08_gate_ledger import git_blob
        p=replace(HISTORICAL_PIN, registry_blob=git_blob(b"r"), plan_blob=git_blob(b"p"))
        with self.assertRaisesRegex(ValueError, "artifact pin"):
            build(b"r", b"p", b"different bundle", pin=p)

    def test_bad_pin_artifact_identity(self):
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            replace(HISTORICAL_PIN, artifact_sha="0"*63)


if __name__=="__main__":
    unittest.main()
