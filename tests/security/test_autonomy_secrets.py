"""FAST: autonomy sources and deploy kits must not embed secrets or AI API calls."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TREES = [
    ROOT / "src" / "futodds" / "autonomy",
    ROOT / "deploy" / "autonomy",
    ROOT / "docs" / "HANDOVER.md",
]

FORBIDDEN = [
    re.compile(r"-----BEGIN (RSA |OPENSSH |EC |DSA )?PRIVATE KEY-----"),
    re.compile("AKIA" + r"[0-9A-Z]{16}"),
    re.compile(r"(?i)api[_-]?key\s*[:=]\s*['\"][A-Za-z0-9_\-]{16,}['\"]"),
    re.compile(r"(?i)secret[_-]?key\s*[:=]\s*['\"][^'\"]+['\"]"),
    re.compile(r"(?i)password\s*[:=]\s*['\"][^'\"]+['\"]"),
    re.compile("AIza" + r"[0-9A-Za-z_\-]{20,}"),
    re.compile("ghp" + r"_[A-Za-z0-9]{20,}"),
    re.compile("xox" + r"[baprs]-[A-Za-z0-9-]{10,}"),
]

AI_CALLS = [
    re.compile(r"openrouter\.ai", re.I),
    re.compile(r"api\.openai\.com", re.I),
    re.compile(r"api\.anthropic\.com", re.I),
]


def _files() -> list[Path]:
    out: list[Path] = []
    for tree in TREES:
        if tree.is_file():
            out.append(tree)
            continue
        if not tree.exists():
            continue
        for path in tree.rglob("*"):
            if path.is_file() and path.suffix.lower() in {".py", ".md", ".ps1", ".xml", ".sh", ".conf", ".service", ".timer", ".txt"}:
                out.append(path)
    return out


def test_autonomy_tree_has_no_embedded_secrets() -> None:
    offenders: list[str] = []
    for path in _files():
        text = path.read_text(encoding="utf-8", errors="replace")
        for pattern in FORBIDDEN:
            if pattern.search(text):
                offenders.append(f"{path.relative_to(ROOT)} matches {pattern.pattern}")
    assert not offenders, "possible secrets:\n" + "\n".join(offenders)


def test_autonomy_has_no_llm_api_calls() -> None:
    offenders: list[str] = []
    for path in _files():
        if path.suffix != ".py":
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for pattern in AI_CALLS:
            if pattern.search(text):
                offenders.append(f"{path.relative_to(ROOT)} matches {pattern.pattern}")
    assert not offenders
