from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

HERE=Path(__file__).resolve().parent
MODULES=("e08_linux_supervisor.py","e08_offline_gate_runner.py","run_math_batch.py","evaluate_component_certificate.py")


def pin(p):return sha256(p.read_bytes()).hexdigest()


class PackageTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root=Path(d.name)
        self.repo=self.root/"verified"
        self.repo.mkdir()
        self.modules=self.repo/"scripts"/"e08_master_control"
        self.modules.mkdir(parents=True)
        for name in MODULES:
            source=HERE.parent.parent/"scripts"/"e08_master_control"/name
            override=os.getenv("FUTODDS_PACKAGE_TEST_MODULES")
            if override:source=Path(override)/name
            shutil.copyfile(source,self.modules/name)
        t=self.repo/"tests"
        t.mkdir()
        self.test=t/"test_min.py"
        self.test.write_text("def test_case(): assert 1+1==2\n")
        sources=self.repo/"src"/"futodds"
        sources.mkdir(parents=True)
        (sources/"__init__.py").write_bytes(b"")
        (self.repo/"pyproject.toml").write_text("[tool.pytest.ini_options]\nmarkers = ['real_data: no','full: no']\n")
        (self.repo/"requirements.lock").write_text("# synthetic acceptance only\n")
        self.plan=self.root/"plan.json"
        files={str(f.relative_to(self.repo)):pin(f) for f in self.repo.rglob("*") if f.is_file()}
        self.plan.write_text(json.dumps({"candidate":"1"*40,"input_sha256":files,
             "jobs":[{"name":"synthetic","selectors":["tests/test_min.py::test_case"]}]}))
        self.prefix=self.root/"package"

    def stage_cmd(self,prefix=None):
        return [sys.executable,"-B",str(HERE/"e08_package.py"),"stage",
          "--checkout",str(self.repo),"--prefix",str(prefix or self.prefix),"--plan",str(self.plan),
          "--python",sys.executable,"--plan-sha256",pin(self.plan),
          *[v for flag,module in zip(("supervisor","runner","batch","certificate"),MODULES,strict=True)
              for v in ("--"+flag+"-sha256",pin(self.modules/module))]]

    def invoke(self,cmd,rc=0):
        proc=subprocess.run(cmd,capture_output=True,timeout=25)
        self.assertEqual(proc.returncode,rc,proc.stderr)
        if rc==0:return json.loads(proc.stdout)

    def call(self,op,rc=0):
        return self.invoke([sys.executable,"-B",str(self.prefix/"e08_package.py"),
                            op,"--prefix",str(self.prefix)],rc)

    def test_stage_private_no_autostart_then_explicit_real_cli(self):
        stage=self.invoke(self.stage_cmd())
        self.assertEqual(stage["state"],"STAGED_NOT_EXECUTED")
        self.assertFalse(stage["service_started"])
        self.assertEqual(stat.S_IMODE((self.prefix/"state").stat().st_mode),0o700)
        self.assertEqual(stat.S_IMODE((self.prefix/"plan.json").stat().st_mode),0o400)
        self.assertEqual(list((self.prefix/"state").iterdir()),[])
        unit=(self.prefix/"futodds-e08-offline.service").read_text()
        self.assertIn(f"ExecStart={sys.executable} -B {self.prefix}/e08_package.py",unit)
        self.assertIn("Restart=on-abnormal",unit)
        self.assertEqual(self.call("check")["state"],"LOCAL_PINS_VERIFIED_NOT_RUNNING")
        self.assertEqual(list((self.prefix/"state").iterdir()),[])
        self.assertEqual(self.call("run")["state"],"OFFLINE_NAMED_RUN_COMPLETE")
        self.assertEqual(self.call("run")["state"],"REUSED_VERIFIED_OFFLINE_RECEIPTS")

    def test_nothing_overwritten_wrong_pins_drift_or_unsafe_state(self):
        self.invoke(self.stage_cmd())
        self.invoke(self.stage_cmd(),2)
        (self.prefix/"state").chmod(0o755)
        self.call("check",2)
        (self.prefix/"state").chmod(0o700)
        self.test.write_text("def test_case(): assert False\n")
        self.call("check",2)
        target=self.root/"refused"
        self.invoke(self.stage_cmd(target),2)
        self.assertFalse(target.exists())

    def test_reproducible_mode_and_contents_except_configured_unit_path(self):
        target=self.root/"copy"
        self.invoke(self.stage_cmd());self.invoke(self.stage_cmd(target))
        for name in ["PACKAGE.json","plan.json","e08_package.py", *["runtime/"+m for m in MODULES]]:
            self.assertEqual(pin(self.prefix/name),pin(target/name))
        unsafe=self.root/"bad"
        unsafe.symlink_to(target,target_is_directory=True)
        self.invoke(self.stage_cmd(unsafe),2)


if __name__=="__main__":
    unittest.main()
