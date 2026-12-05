"""Preserve, report and propagate any nonzero CI pytest exit status."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET


def main():
    directory = Path("evidence-v6")
    directory.mkdir(exist_ok=True)
    xml = directory / "regression.xml"
    xml.unlink(missing_ok=True)
    rc = subprocess.call([
        sys.executable, "-X", "faulthandler", "-m", "pytest",
        "-o", "addopts=", "--strict-markers", "-q", "-ra",
        "-m", "not real_data and not full", f"--junitxml={xml}",
    ])
    report = {"python": sys.version.split()[0], "platform": sys.platform, "returncode": rc,
              "junit_present": xml.is_file()}
    if xml.is_file():
        suites = list(ET.parse(xml).iter("testsuite"))
        totals = {k:sum(int(s.attrib.get(k, 0)) for s in suites)
                  for k in ("tests", "failures", "errors", "skipped")}
        report["junit_counts"] = totals
        if not totals["tests"] or totals["failures"] or totals["errors"] or totals["skipped"]:
            rc = rc or 1
        if rc and totals["tests"] and not any(totals[k] for k in ("failures", "errors", "skipped")):
            report["diagnostic"] = "nonzero process exit despite green JUnit; not a PASS"
    else:
        rc = rc or 1
    report["gate_exit"] = rc
    data = json.dumps(report, sort_keys=True)
    (directory / "regression-exit.json").write_text(data + "\n", encoding="utf-8")
    print(data, flush=True)
    return 1 if rc < 0 else rc


if __name__ == "__main__":
    raise SystemExit(main())
