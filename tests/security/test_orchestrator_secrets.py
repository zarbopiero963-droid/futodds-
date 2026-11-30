"""FAST: orchestrator sources must not contain embedded secrets."""

from __future__ import annotations

import re
from pathlib import Path

ORCH_ROOT = Path(__file__).resolve().parents[2] / "src" / "futodds" / "orchestrator"

# Literal credential material. Environment *variable names* are allowed.
FORBIDDEN = [
    re.compile(r"-----BEGIN (RSA |OPENSSH |EC |DSA )?PRIVATE KEY-----"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"(?i)api[_-]?key\s*[:=]\s*['\"][A-Za-z0-9_\-]{16,}['\"]"),
    re.compile(r"(?i)secret[_-]?key\s*[:=]\s*['\"][^'\"]+['\"]"),
    re.compile(r"(?i)password\s*[:=]\s*['\"][^'\"]+['\"]"),
    re.compile(r"AIza[0-9A-Za-z_\-]{20,}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
]


def test_orchestrator_tree_has_no_embedded_secrets():
    assert ORCH_ROOT.is_dir(), ORCH_ROOT
    offenders: list[str] = []
    for path in ORCH_ROOT.rglob("*"):
        if not path.is_file() or path.suffix not in {".py", ".md", ".json", ".yml", ".yaml", ".txt"}:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for pattern in FORBIDDEN:
            if pattern.search(text):
                offenders.append(f"{path.relative_to(ORCH_ROOT)} matches {pattern.pattern}")
    assert not offenders, "possible secrets:\n" + "\n".join(offenders)
