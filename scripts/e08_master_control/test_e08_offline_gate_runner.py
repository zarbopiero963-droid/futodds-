from hashlib import sha256
from pathlib import Path
import tempfile
import unittest

from e08_offline_gate_runner import verify_plan,open_path,worker_cap

class Runner(unittest.TestCase):
    def setup_files(self,root):
        files=["src/futodds/example.py","tests/test_ok.py","pyproject.toml","requirements.lock"]
        for f in files:
            p=root/f
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text("# Fixture\n")
        return {"candidate":"a"*40,"input_sha256":{f:sha256((root/f).read_bytes()).hexdigest() for f in files},
                "jobs":[{"name":"scope","selectors":["tests/test_ok.py::test_math"]}]}

    def test_exact_pins_and_applicable_tests(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve(); config=self.setup_files(root)
            self.assertEqual(len(verify_plan(root,config)),64)
            with self.assertRaisesRegex(ValueError,"unapproved"):
                open_path(root,"tests/../requirements.lock")
            (root/"src/futodds/example.py").write_text("# Changed")
            with self.assertRaisesRegex(ValueError,"dependency changed"):
                verify_plan(root,config)

    def test_duplicate_jobs_refused(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve(); config=self.setup_files(root)
            config["jobs"].append({"name":"next","selectors":["tests/test_ok.py::test_math"]})
            with self.assertRaisesRegex(ValueError,"duplicate"):
                verify_plan(root,config)
            self.assertGreaterEqual(worker_cap(2),1)
            self.assertLessEqual(worker_cap(2),2)
