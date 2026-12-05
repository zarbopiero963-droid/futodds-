"""Offline byte-level regression checks for the recovered archive boundary."""
import hashlib
import os
import zipfile

import pytest

from agent37_v2.archive import pack, verify_zip
from agent37_v2.state import Stop


def members(*objects):
    return [{"name": name, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}
            for name, data in objects]


def test_zip_is_deterministic_for_same_members(tmp_path):
    payloads = (("b.parquet", b"second product"), ("a.parquet", b"first product"))
    for name, payload in payloads:
        (tmp_path / name).write_bytes(payload)
    first, second = tmp_path / "first.zip", tmp_path / "second.zip"
    pack(tmp_path, members(*payloads), first)
    for name, _ in payloads:
        os.utime(tmp_path / name, (1600000000, 1600000000))
    pack(tmp_path, members(*reversed(payloads)), second)
    assert first.read_bytes() == second.read_bytes()
    verify_zip(second, members(*payloads))


def test_wrong_hash_never_replaces_verified_destination(tmp_path):
    source = tmp_path / "input.zip"
    dest = tmp_path / "restore"
    dest.mkdir()
    target = dest / "table.parquet"
    target.write_bytes(b"correct")
    with zipfile.ZipFile(source, "w") as archive:
        archive.writestr("table.parquet", b"invalid")
    with pytest.raises(Stop, match="ZIP_MEMBER_HASH"):
        verify_zip(source, members(("table.parquet", b"correct")), extract=dest)
    assert target.read_bytes() == b"correct"
    assert list(dest.iterdir()) == [target]


def test_pack_does_not_publish_when_input_digest_differs(tmp_path):
    (tmp_path / "table.parquet").write_bytes(b"invalid")
    target = tmp_path / "output.zip"
    target.write_bytes(b"previous")
    with pytest.raises(Stop, match="ZIP_MEMBER_HASH"):
        pack(tmp_path, members(("table.parquet", b"correct")), target)
    assert target.read_bytes() == b"previous"
