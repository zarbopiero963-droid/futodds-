import json

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from agent37_v2.science_checkpoint import ScienceCheckpoint
from agent37_v2.state import Stop
from futodds.parquet_master.gates import walk
from futodds.parquet_master.nested_verify import FIELDS, verify


def prepare(root, *, corrupt=False, extra=False):
    source, product = root / "day.parquet", root / "nested.parquet"
    values = [json.dumps({"a": [None, chr(92) + "N"]}), "{}", "{\"b\":5}"]
    pq.write_table(pa.table({"id": [1, 2, 3], "event_id": [7] * 3, "values": values}),
                   source, row_group_size=1)
    output = [dict(zip(FIELDS, ("day.parquet", i, i+1, 7, "values", *record, False)))
              for i, raw in enumerate(values) for record in walk(json.loads(raw), "values")]
    if corrupt:
        output[-1]["value_raw"] = "6"
    if extra:
        output.append(output[-1])
    pq.write_table(pa.Table.from_pylist(output), product, row_group_size=2)
    return source, product


def run(source, product, journal, load=json.loads):
    return verify(source, [product], source.name, ["values"], walk, load, journal,
                  target_bytes=lambda: 4096, block_rows=1)


def test_restored_science_resumes_after_completed_block_without_reparsing(tmp_path):
    source, product = prepare(tmp_path)
    journal = tmp_path / "receipt.json"
    visited = []

    def interrupted(raw):
        visited.append(raw)
        if raw == "{}":
            raise RuntimeError("interrupted")
        return json.loads(raw)

    with pytest.raises(RuntimeError), ScienceCheckpoint(journal, source, [product], []) as checkpoint:
        run(source, product, checkpoint, interrupted)
    assert len(visited) == 2

    def resume(raw):
        assert raw != visited[0]
        return json.loads(raw)

    with ScienceCheckpoint(journal, source, [product], []) as checkpoint:
        assert len(checkpoint.receipts()) == 1
        result = run(source, product, checkpoint, resume)
    assert result["complete"] is True and result["source_rows"] == 3
    with ScienceCheckpoint(tmp_path / "clean.json", source, [product], []) as checkpoint:
        assert run(source, product, checkpoint) == result

    product.write_bytes(product.read_bytes() + b"tampered")
    with pytest.raises(Stop, match="CHECKPOINT_INVALID"), ScienceCheckpoint(journal, source, [product], []):
        pytest.fail("accepted changed product")


@pytest.mark.parametrize("defect", ["corrupt", "extra"])
def test_science_rejects_mismatch_and_extra_even_in_last_row(tmp_path, defect):
    source, product = prepare(tmp_path, **{defect: True})
    with ScienceCheckpoint(tmp_path / "receipt.json", source, [product], []) as checkpoint:
        result = run(source, product, checkpoint)
        assert not result["complete"] and result["source_row"] == 2
        assert len(checkpoint.receipts()) == 2


def test_science_checkpoint_survives_sigkill(tmp_path):
    import os
    import signal
    import subprocess
    import sys

    source, product = prepare(tmp_path)
    journal = tmp_path / "receipt.json"
    code = """
import json, os, signal, sys
from pathlib import Path
from test_science_checkpoint import ScienceCheckpoint, run

source, product, journal = map(Path, sys.argv[1:])
def killed(raw):
    if raw == "{}":
        os.kill(os.getpid(), signal.SIGKILL)
    return json.loads(raw)
with ScienceCheckpoint(journal, source, [product], []) as checkpoint:
    run(source, product, checkpoint, killed)
"""
    assert subprocess.run([sys.executable, "-c", code, source, product, journal],
                          timeout=20).returncode == -signal.SIGKILL
    with ScienceCheckpoint(journal, source, [product], []) as checkpoint:
        assert len(checkpoint.receipts()) == 1
        assert run(source, product, checkpoint)["complete"]


@pytest.mark.parametrize("start,end", [(2, 3), (0, 1), (1, 3)])
def test_resume_rejects_skipped_duplicated_or_widened_blocks(tmp_path, start, end):
    source, product = prepare(tmp_path)
    journal = tmp_path / "receipt.json"
    with ScienceCheckpoint(journal, source, [product], []) as checkpoint:
        assert run(source, product, checkpoint)["complete"]
        first = checkpoint.receipts()[0]
        # Even with a valid outer journal digest, nonsensical ranges must fail.
        checkpoint.journal.data["events"] = []
        checkpoint.append(first)
        checkpoint.append(dict(first, start=start, end=end))
    with pytest.raises(ValueError, match="Invalid nested verification receipt"):
        with ScienceCheckpoint(journal, source, [product], []) as checkpoint:
            run(source, product, checkpoint)
