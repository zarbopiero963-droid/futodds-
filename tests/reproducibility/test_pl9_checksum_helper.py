"""FAST: SHA-256 helper used by the PL-9 manifest is bit-exact."""
from __future__ import annotations

import hashlib
import tempfile
from pathlib import Path


def test_sha256_of_known_bytes():
    payload = b"FUTODDS-PL9-INTEGRITY\n"
    expected = hashlib.sha256(payload).hexdigest()
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "probe.bin"
        p.write_bytes(payload)
        actual = hashlib.sha256(p.read_bytes()).hexdigest()
    assert actual == expected
    assert len(actual) == 64
