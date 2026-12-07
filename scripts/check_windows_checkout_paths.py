#!/usr/bin/env python3
"""Check all tracked file and directory names in Git's index for Windows checkout."""

from __future__ import annotations

import re
import subprocess
import sys
import unicodedata
from pathlib import Path

FORBIDDEN = re.compile(r'[<>:"\\|?*\x00-\x1f]')
DEVICES = re.compile(r'(?:con|prn|aux|nul|conin\$|conout\$|(?:com|lpt)[1-9¹²³])$', re.I)
MAX_COMPONENT = 255
# Relative budget: keep Room for a 59-code-unit checkout prefix and the NUL
# terminator under legacy MAX_PATH. Use a short checkout root on older hosts.
MAX_RELATIVE_PATH = 200


def validate_paths(paths: list[str]) -> list[str]:
    errors: list[str] = []
    spellings: dict[tuple[str, ...], tuple[str, ...]] = {}
    files = set()
    directories = set()
    for path in paths:
        parts = path.split("/")
        if len(path.encode("utf-16-le")) // 2 > MAX_RELATIVE_PATH:
            errors.append(f"{path!r}: path exceeds relative length budget")
        for index, name in enumerate(parts):
            if (not name or name.endswith((".", " ")) or FORBIDDEN.search(name)
                or DEVICES.fullmatch(name.partition(".")[0].rstrip(" "))
                or re.fullmatch(r"(?:\.git|git~[1-9])", name, re.I)
                or len(name.encode("utf-16-le")) // 2 > MAX_COMPONENT):
                errors.append(f"{path!r}: incompatible Windows component {name!r}")
            prefix = tuple(parts[:index + 1])
            key = tuple(unicodedata.normalize("NFC", part).casefold() for part in prefix)
            previous = spellings.setdefault(key, prefix)
            if previous != prefix:
                errors.append(f"{path!r}: case/normalization collision with {'/'.join(previous)!r}")
            (files if index == len(parts) - 1 else directories).add(key)
    errors.extend(f"{'/'.join(key)!r}: Windows file/directory collision" for key in sorted(files & directories))
    return errors


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    result = subprocess.check_output(["git", "ls-files", "-z"], cwd=root)
    paths = result.decode("utf-8").split("\0")[:-1]
    if not paths:
        print("No files in Git index; cannot validate a full checkout", file=sys.stderr)
        return 2
    errors = validate_paths(paths)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Validated {len(paths)} tracked paths for Windows compatibility")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
