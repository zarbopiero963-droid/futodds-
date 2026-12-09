import hashlib
import json
import os
from pathlib import Path
import pytest
from run_math_batch import anchored, execution_slot, private_state, record

def test_double_claim_does_not_run_second_worker(tmp_path):
    tmp_path.chmod(0o700)
    with execution_slot(tmp_path):
        with pytest.raises(BlockingIOError):
            with execution_slot(tmp_path):
                pytest.fail("overlapping claim")
    with execution_slot(tmp_path):
        pass

def test_owner_only_checkpoint_and_atomic_replace(tmp_path):
    tmp_path.chmod(0o700)
    assert private_state(tmp_path)==tmp_path
    record(tmp_path,{"state":"RUNNING"})
    record(tmp_path,{"state":"VERIFIED_ARITHMETIC_BATCH","count":1})
    p=tmp_path/"last-math-run.json"
    assert json.loads(p.read_bytes())=={"state":"VERIFIED_ARITHMETIC_BATCH","count":1}
    assert p.stat().st_mode&0o077==0
    tmp_path.chmod(0o755)
    with pytest.raises(ValueError):private_state(tmp_path)

def test_rejects_replaced_or_symlink_input(tmp_path):
    p=tmp_path/"data"
    p.write_bytes(b"approved")
    digest=hashlib.sha256(p.read_bytes()).hexdigest()
    assert anchored(p,digest)==p
    alias=tmp_path/"link"
    alias.symlink_to(p)
    with pytest.raises(ValueError):anchored(alias,digest)
    p.write_bytes(b"changed")
    with pytest.raises(ValueError):anchored(p,digest)
