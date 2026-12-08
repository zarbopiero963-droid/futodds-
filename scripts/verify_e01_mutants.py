"""Deterministic E01 mutation smoke: the new regressions must catch removed checks."""
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
MUTANTS = (
    ("SP03", "src/futodds/science/stat_physics.py",
     '    a0 = require_positive("a0", _sp_real(a0,"a0").item())\n',
     "tests/scientific/test_batch3b_independent_verification.py::"
     "test_sp03_rejects_invalid_gamma_priors_and_checks_constant_hazard"),
    ("180", "src/futodds/science/model_selection.py",
     '    ece_challenger = require_probability("ece_challenger", ece_challenger)\n',
     "tests/scientific/test_batch3_independent_verification.py::"
     "test_promotion_rejects_invalid_calibration_inputs"),
)

def main():
    if "--ci-ephemeral-checkout" not in sys.argv[1:]:
        raise SystemExit("Run only in an ephemeral checkout")
    with tempfile.TemporaryDirectory() as work:
        for slot, relative_path, check, node in MUTANTS:
            source = ROOT / relative_path
            original = source.read_bytes()
            guard = check.encode("utf-8")
            if original.count(guard) != 1:
                raise SystemExit(f"{slot}: expected exactly one guard")
            report = Path(work) / f"{slot}.xml"
            try:
                source.write_bytes(original.replace(guard, b"", 1))
                result = subprocess.run(
                    [sys.executable, "-B", "-m", "pytest", "-q", "-o", "addopts=",
                     "-p", "no:cacheprovider", node, f"--junitxml={report}"],
                    cwd=ROOT, capture_output=True, text=True, timeout=90,
                )
            finally:
                source.write_bytes(original)
            if result.returncode != 1 or not report.is_file():
                raise SystemExit(f"{slot}: expected a test failure, not an execution error")
            cases = list(ET.parse(report).iter("testcase"))
            if (len(cases) != 1 or cases[0].get("name") != node.split("::")[-1]
                    or cases[0].find("failure") is None
                    or cases[0].find("error") is not None):
                raise SystemExit(f"{slot}: intended regression did not detect the mutant")
            print(f"E01_MUTANT_KILLED_{slot}")

if __name__ == "__main__":
    main()
