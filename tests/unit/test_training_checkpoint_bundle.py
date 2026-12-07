"""Portable checkpoint tests on synthetic aggregate reports, no provider calls."""
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys

import pytest

from scripts import futodds_training_checkpoint_bundle as b
from scripts.futodds_training_center import checkpoint, ensure_local_checkpoint_dir


A = {"sha":"a"*40,"prepared":"b"*64,"anomalies":"c"*64,"league":"Italy|Serie A","backend":"local-cpu","schema":2,"runtime":{"python_minor":[3,12]}}
B = {**A,"league":"Italy|Serie B"}


def report(league="Serie A", count=37):
    return {"stage":"PREDICTIVE_PILOT_NOT_CERTIFIED","availability":"ESTIMATED",
            "vendor":"NOT_RUN_TIMESTAMPS_NOT_VERIFIED","minimum_common_holdout_n":50,
            "bootstrap_draws":200,"bootstrap_seed":20261205,"unsupported_or_not_yet_tested":{},
            "leagues":[{"country":"Italy","competition":league,"input_rows":count,"markets":{}}]}


@pytest.mark.fast
def test_snapshot_is_reproducible_no_clobber_and_caches_only_committed_rows(tmp_path):
    root=tmp_path/"local"
    checkpoint(root,A,report)
    def interrupted():
        raise RuntimeError("interruption before commit")
    with pytest.raises(RuntimeError):
        checkpoint(root,B,interrupted)
    f,g=tmp_path/"private1.json",tmp_path/"private2.json"
    assert b.snapshot(root,[B,A],f)==b.snapshot(root,[A,B],g)
    assert f.read_bytes()==g.read_bytes()
    assert len(b.parse(f.read_bytes())["records"])==1
    with pytest.raises(FileExistsError):
        b.snapshot(root,[A,B],f)


@pytest.mark.hard
def test_second_interpreter_resume_after_readback_skips_completed_job(tmp_path):
    source=tmp_path/"first"
    checkpoint(source,A,report)
    first,returned=tmp_path/"portable.json",tmp_path/"readback.json"
    manifest=b.snapshot(source,[A,B],first)
    shutil.copyfile(first,returned)  # local transport fixture, not authentic Drive
    root=tmp_path/"second"
    snippet="""
import sys,json
from pathlib import Path
from scripts import futodds_training_checkpoint_bundle as b
from scripts.futodds_training_center import checkpoint
bundle,sha,root,key_a,key_b=sys.argv[1:]
keys=[json.loads(key_a),json.loads(key_b)]
print(b.restore(Path(bundle),sha,Path(root),keys)['restored'])
def fail():
    raise RuntimeError('Completed job re-executed')
print(checkpoint(Path(root),keys[0],fail)[1])
print(checkpoint(Path(root),keys[1],lambda: {'executed_new_job': True})[1])
"""
    got=subprocess.check_output([sys.executable,"-c",snippet,str(returned),manifest["bundle_sha256"],
                                  str(root),b.encode(A).decode(),b.encode(B).decode()],
                                 cwd=Path(__file__).resolve().parents[2],text=True,timeout=30)
    assert got.splitlines()==["1","True","False"]


@pytest.mark.hard
def test_wrong_digest_runtime_and_job_set_refused_before_writing(tmp_path):
    src=tmp_path/"src"; checkpoint(src,A,report); f=tmp_path/"bundle.json"
    digest=b.snapshot(src,[A,B],f)["bundle_sha256"]
    dst=tmp_path/"dst"
    for want,keys in (("4"*64,[A,B]),(digest,[A]),
                      (digest,[{**A,"runtime":{"python_minor":[3,13]}},B]),
                      (digest,[{**A,"prepared":"d"*64},B])):
        with pytest.raises(ValueError):
            b.restore(f,want,dst,keys)
        assert not dst.exists()


@pytest.mark.hard
def test_tampered_inner_payload_and_duplicate_refused(tmp_path):
    src=tmp_path/"src"; checkpoint(src,A,report); f=tmp_path/"bundle.json"
    b.snapshot(src,[A,B],f)
    for change in ("wrong-result","duplicate","private-field"):
        a=b.parse(f.read_bytes())
        if change=="wrong-result":
            a["records"][0]["result"]["leagues"][0]["input_rows"]=1
        elif change=="duplicate":
            a["records"].append(a["records"][0])
        else:
            body=a["records"][0]["result"]
            body["leagues"][0]["markets"]["1x2"]={"match_ref":"never export"}
            a["records"][0]["result_sha256"]=b.sha(b.encode(body))
        q=tmp_path/f"{change}.fixture"
        q.write_bytes(b.encode(a))
        target=tmp_path/"never"
        with pytest.raises(ValueError):
            b.restore(q,b.sha(q.read_bytes()),target,[A,B])
        assert not target.exists()


@pytest.mark.hard
def test_local_conflict_refused_or_matching_records_preserved(tmp_path):
    src=tmp_path/"src"; dst=tmp_path/"dst"; checkpoint(src,A,report); f=tmp_path/"bundle.json"
    digest=b.snapshot(src,[A,B],f)["bundle_sha256"]
    assert b.restore(f,digest,dst,[A,B])["restored"]==1
    assert b.restore(f,digest,dst,[A,B])["restored"]==0
    other=tmp_path/"other"
    checkpoint(other,A,lambda:report(count=10))
    with pytest.raises(ValueError,match="conflicts"):
        b.restore(f,digest,other,[A,B])
    assert checkpoint(other,A,lambda:None)[0]["leagues"][0]["input_rows"]==10


@pytest.mark.hard
def test_corrupt_sqlite_payload_refused_at_export(tmp_path):
    src=tmp_path/"src"; checkpoint(src,A,report); f=tmp_path/"bundle.json"
    with sqlite3.connect(next(src.glob("*.sqlite3"))) as db:
        db.execute("UPDATE result SET body=?", (b"{}",))
    with pytest.raises(ValueError,match="Corrupt"):
        b.snapshot(src,[A],f)
    assert not f.exists()


@pytest.mark.fast
def test_legacy_or_future_result_cannot_be_exported(tmp_path):
    checkpoint(tmp_path,A,lambda:{"stage":"FOO","rows":[{"row_id":"secret"}]})
    with pytest.raises(ValueError,match="aggregate predictive pilot"):
        b.snapshot(tmp_path,[A],tmp_path/"private.json")


@pytest.mark.fast
def test_colab_drive_mount_is_not_sqlite_checkpoint_source():
    if sys.platform=="win32":
        pytest.skip("Colab runtime path is a POSIX guard")
    with pytest.raises(ValueError,match="Drive mount"):
        ensure_local_checkpoint_dir(Path("/content/drive/MyDrive/futodds"))


def _populated_report():
    value = report()
    counts = dict(eligible=50, matched_n=50, utc_day_blocks=12,
                  per_candidate={"empirical_baseline": 50})
    scores = dict(accuracy=0.5, brier=0.5, ece=0.1, log_loss=0.7, n=50)
    value["leagues"][0]["markets"]["1x2_ft"] = {
        "single_models": dict(**counts, status="DESCRIPTIVE_HOLDOUT_NOT_MODEL_PROMOTION",
                              models={"empirical_baseline": dict(**scores, interval_95_utc_day_bootstrap={
                                  "log_loss": [0.6, 0.8]})}, descriptive_logloss_rank=["empirical_baseline"]),
        "engines_and_ensembles": {"status": "INSUFFICIENT_HISTORY_OR_HOLDOUT_NO_RANK"},
        "paired_all_candidates": dict(**counts, status="INSUFFICIENT_COMMON_SAMPLE_NO_COMPARISON",
                                       baseline="empirical_baseline", scores={}, deltas_vs_baseline={}),
    }
    return value


@pytest.mark.hard
@pytest.mark.parametrize("change", ["rows", "model_name", "metric_string", "confidence_shape", "availability", "pending"])
def test_portable_strict_nested_schema_refuses_freshly_hashed_invalid_data(tmp_path, change):
    result = _populated_report()
    src = tmp_path / "source"
    checkpoint(src, A, lambda: result)
    good = tmp_path / "good.json"
    assert b.snapshot(src, [A], good)["completed_jobs"] == 1
    bundle = b.parse(good.read_bytes())
    original = bundle["records"][0]
    result = original["result"]
    table = result["leagues"][0]["markets"]["1x2_ft"]["single_models"]
    model = table["models"]["empirical_baseline"]
    if change == "rows":
        table["rows"] = [{"not_a_reserved_key": "unexpected"}]
    elif change == "model_name":
        table["models"]["unexpected"] = model
    elif change == "metric_string":
        model["log_loss"] = "unexpected"
    elif change == "confidence_shape":
        model["interval_95_utc_day_bootstrap"]["log_loss"] = [0.6, 0.8, 0.9]
    elif change == "availability":
        result["availability"] = {"unrecognized": "unexpected"}
    else:
        result["unsupported_or_not_yet_tested"] = {"corners": "unexpected"}
    original["result_sha256"] = b.sha(b.encode(result))
    invalid = tmp_path / "invalid.json"
    invalid.write_bytes(b.encode(bundle))
    with pytest.raises(ValueError, match="non-aggregate"):
        b.restore(invalid, b.sha(invalid.read_bytes()), tmp_path / "destination", [A])
    assert not (tmp_path / "destination").exists()
    invalid_source = tmp_path / "invalid-source"
    checkpoint(invalid_source, A, lambda: result)
    with pytest.raises(ValueError, match="non-aggregate"):
        b.snapshot(invalid_source, [A], tmp_path / "never.json")
    assert not (tmp_path / "never.json").exists()
