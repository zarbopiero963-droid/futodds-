"""Attest the locked dependency versions in the isolated CPU training runtime."""
import argparse
import hashlib
from importlib.metadata import distributions
import json
from pathlib import Path
import re
import sys
import tomllib

_PIN = re.compile(r"([A-Za-z0-9][A-Za-z0-9_.-]*)==([0-9][A-Za-z0-9.!+_-]*)")


def normalized(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def parse_lock(raw, *, platform=None):
    if platform is None:
        platform = sys.platform
    result, seen = {}, set()
    for row in raw.decode("utf-8").splitlines():
        pin, separator, marker = row.partition("; ")
        p = _PIN.fullmatch(pin)
        # Match the deliberately narrow marker grammar this lock uses. Never
        # skip an unknown condition: it could hide a package from attestation.
        windows_only = separator == "; " and marker == 'sys_platform == "win32"'
        if p is None or (separator and not windows_only):
            raise ValueError("Lock contains a non-exact dependency")
        name, version = normalized(p[1]), p[2]
        if name in seen or name in {"pip", "futodds"}:
            raise ValueError("Duplicate or reserved dependency")
        seen.add(name)
        if not windows_only or platform == "win32":
            result[name] = version
    if not result:
        raise ValueError("Empty dependency lock")
    return result


def compare(expected, installed, project_version):
    found = {}
    for name, version in installed:
        key = normalized(name)
        if key in found:
            raise ValueError("Duplicate installation metadata")
        found[key] = version
    if found.pop("futodds", None) != project_version:
        raise ValueError("Expected project package is not installed")
    found.pop("pip", None)
    if found != expected:
        raise ValueError("Installed versions differ from the CPU lock")


def attest(root):
    root = Path(root)
    if sys.prefix == sys.base_prefix or sys.version_info[:2] != (3,12):
        raise ValueError("Use an isolated Python 3.12 environment")
    raw = (root/"requirements.lock").read_bytes()
    expected = parse_lock(raw)
    project = tomllib.loads((root/"pyproject.toml").read_text(encoding="utf-8"))["project"]
    compare(expected, ((d.metadata["Name"],d.version) for d in distributions()), project["version"])
    return {"status":"CPU_DEPENDENCY_VERSIONS_PINNED", "locked_distributions":len(expected),
            "lock_sha256":hashlib.sha256(raw).hexdigest(), "python_minor":"3.12",
            "fit_started":False, "provisioning":"DISABLED"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    print(json.dumps(attest(Path(__file__).resolve().parents[1]),sort_keys=True))
