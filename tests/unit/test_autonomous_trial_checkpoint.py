import importlib.util
import json
from pathlib import Path
import pytest
from futodds.parquet_master.config import CROSS_FILE_GATE, DRIVE_RESTORE_GATE, INTRA_GATES, RESERVED_CHECKPOINT_NAME

SRC = Path(__file__).resolve().parents[2] / "scripts" / "run_parquet_master_autonomous.py"
spec = importlib.util.spec_from_file_location("autonomous_trial_cli", SRC)
cli = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cli)
DAYS = ["2025-09-29.parquet", "2025-09-30.parquet", "2025-10-01.parquet"]

def checkpoint():
    rows = []
    for i, day in enumerate(DAYS):
        rows.append({
            "source_file": day, "status": "MASTER_PASS",
            "source_sha256": "a" * 64, "official_intra_file_pass": True,
            CROSS_FILE_GATE: True, DRIVE_RESTORE_GATE: True,
            "evidence": {"intra_gates": dict.fromkeys(INTRA_GATES, True),
                CROSS_FILE_GATE: True, DRIVE_RESTORE_GATE: True, "n_products_verified": 1},
            "drive_restore": {DRIVE_RESTORE_GATE: True, "products": [{
                "file_id": str(i), "logical_name": "data.parquet", "bytes": 50,
                "local_sha256": "b" * 64, "remote_sha256": "b" * 64,
                DRIVE_RESTORE_GATE: True,
            }]},
        })
    return {"mode": "isolated", "committed": rows, "blocked": []}

def save(tmp_path, d):
    (tmp_path / RESERVED_CHECKPOINT_NAME).write_text(json.dumps(d), encoding="utf-8")

def test_valid_full_trial(tmp_path):
    save(tmp_path, checkpoint())
    assert cli.validate_selected_checkpoint(tmp_path, DAYS) == 3

@pytest.mark.parametrize("case", ["missing", "extra", "one_gate", "remote_hash", "production", "blocked", "legacy", "bad_dates"])
def test_negative_evidence_is_never_pass(tmp_path, case):
    d = checkpoint()
    if case == "missing": d["committed"].pop()
    if case == "extra": d["committed"].append(d["committed"][-1])
    if case == "one_gate": d["committed"][0]["evidence"]["intra_gates"][INTRA_GATES[0]] = False
    if case == "remote_hash": d["committed"][0]["drive_restore"]["products"][0]["remote_sha256"] = "c" * 64
    if case == "production": d["mode"] = "production"
    if case == "blocked": d["blocked"] = [{"error": "failed"}]
    if case == "legacy": d["committed"][1]["preserved"] = True
    save(tmp_path, d)
    with pytest.raises(ValueError):
        cli.validate_selected_checkpoint(tmp_path, DAYS[::-1] if case == "bad_dates" else DAYS)

def test_cli_exits_nonzero_on_incomplete_trial(tmp_path, monkeypatch):
    save(tmp_path, {"mode": "isolated", "committed": []})
    monkeypatch.setattr(cli.AutonomousSupervisor, "supervise", lambda *a, **k: {"committed": []})
    result = cli.main(["--work-dir", str(tmp_path), "--isolated-root-folder-id", "isolated", "--days", ",".join(DAYS)])
    assert result == 2

def test_local_staging_uses_os_temp(tmp_path, monkeypatch):
    from futodds.parquet_master import drive
    monkeypatch.delenv("FUTODDS_DRIVE_BRIDGE_DIR", raising=False)
    monkeypatch.setattr(drive.tempfile, "gettempdir", lambda: str(tmp_path))
    assert drive._json_tmp_dir() == tmp_path / "futodds-drive-json-tmp"

@pytest.mark.parametrize("bad","none original product missing".split())
def test_resumed_cross_file_predecessor_is_verified(tmp_path,bad):
    from types import SimpleNamespace
    import hashlib
    from futodds.parquet_master.errors import DriveError
    from futodds.parquet_master.runner import ArchiveRunner

    original = b'raw predecessor'
    product = b'verified snapshot'
    source_digest = hashlib.sha256(original).hexdigest()
    digest = hashlib.sha256(product).hexdigest()
    previous = DAYS[0]
    entry = {
        "source_file": previous, "status": "MASTER_PASS",
        "source_sha256": source_digest, DRIVE_RESTORE_GATE: True,
        "drive_restore": {"products": [{
            "logical_name": f"match_snapshots__{previous}",
            "local_sha256": digest, "remote_sha256": digest,
            "bytes": len(product), "file_id": "snapshots", DRIVE_RESTORE_GATE: True,
        }]},
    }
    class Store:
        def download(self, fid, p):
            data = original if fid == "raw" else product
            p.write_bytes(b'changed' if bad == ("original" if fid=="raw" else "product") else data)
            return p
    ctx=SimpleNamespace(checkpoint=SimpleNamespace(data={"committed":[entry]}),
        cfg=SimpleNamespace(store=Store()),restore_dir=tmp_path)
    originals=[] if bad=="missing" else [SimpleNamespace(name=previous,file_id="raw")]
    if bad!="none":
        with pytest.raises(DriveError):
            ArchiveRunner._restore_isolated_predecessor(ctx,DAYS[1],originals)
    else:
        restored=ArchiveRunner._restore_isolated_predecessor(ctx,DAYS[1],originals)
        assert restored["source_path"].read_bytes() == original
        assert restored["verified_match_paths"][0].read_bytes() == product
