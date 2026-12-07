"""Portable, private aggregates of completed CPU checkpoints; no cloud I/O."""
from contextlib import closing
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import tempfile

MAX_BUNDLE = 32 * 1024**2
MAX_BODY = 8 * 1024**2
MAX_DB = 12 * 1024**2
MAX_JOBS = 256
HEX = re.compile("[0-9a-f]{64}")
FORMAT = "futodds-training-portable-completed-v1"


def encode(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False).encode("utf-8")


def sha(value):
    return hashlib.sha256(value).hexdigest()


def unique(items):
    output = {}
    for key,value in items:
        if key in output:
            raise ValueError("Duplicate JSON field")
        output[key] = value
    return output


def invalid(_):
    raise ValueError("Invalid JSON constant")


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique, parse_constant=invalid)


def keymap(keys):
    keys = tuple(keys)
    if not 1 <= len(keys) <= MAX_JOBS:
        raise ValueError("Invalid number of expected jobs")
    by_id = {}
    for key in keys:
        identity = sha(encode(key))
        if identity in by_id:
            raise ValueError("Repeated expected job identity")
        by_id[identity] = key
    return by_id


def validate_report(result, key):
    # Only the existing aggregate CPU result is portable. No model pickle,
    # input rows, match identifiers, secrets, or executable state.
    if (type(result) is not dict or set(result) not in (
        {"stage","availability","vendor","minimum_common_holdout_n","bootstrap_draws",
         "bootstrap_seed","unsupported_or_not_yet_tested","leagues"},
        {"stage","availability","vendor","minimum_common_holdout_n","bootstrap_draws",
         "bootstrap_seed","unsupported_or_not_yet_tested","paired_delta_direction","leagues"},
    ) or result["stage"] != "PREDICTIVE_PILOT_NOT_CERTIFIED"
            or result["vendor"] != "NOT_RUN_TIMESTAMPS_NOT_VERIFIED"
            or type(result["leagues"]) is not list or len(result["leagues"]) != 1
            or type(result["leagues"][0]) is not dict):
        raise ValueError("Only one league's aggregate predictive pilot is portable")
    league = result["leagues"][0]
    if (not set(league) <= {"country","competition","status","input_rows","eligible_rows","markets"}
            or type(league.get("country")) is not str or type(league.get("competition")) is not str
            or league["country"]+"|"+league["competition"] != key["league"]
            or type(league.get("markets")) is not dict):
        raise ValueError("Portable result belongs to a different league or schema")
    if not (
        result["availability"] in ("ESTIMATED_NEXT_DAY_UTC_WITH_MIN_LAG", "SYNTHETIC", "ESTIMATED")
        and all(_count(result[k]) for k in ("minimum_common_holdout_n", "bootstrap_draws", "bootstrap_seed"))
        and result.get("paired_delta_direction", _DIRECTION) == _DIRECTION
        and _map(result["unsupported_or_not_yet_tested"], _PENDING, lambda _: True)
        and all(reason == _PENDING[market] for market, reason in result["unsupported_or_not_yet_tested"].items())
        and all(_count(league[k]) for k in ("input_rows", "eligible_rows") if k in league)
        and league.get("status", "OK") in ("OK", "NO_INPUT_ROWS", "NO_ELIGIBLE_OUTCOMES")
        and _map(league["markets"], _MARKETS, _market)
    ):
        raise ValueError("Unexpected or non-aggregate field in portable result")


# Deliberately independent of the fit process: adding fields or model names to the
# producer does not silently expand what may leave the training workspace.
_DIRECTION = "CANDIDATE_MINUS_EMPIRICAL_BASELINE_LOWER_LOSS_IS_BETTER"
_PENDING = {
    "1x2_ht": "NO_TESTED_ENGINE_PATH",
    "asian_handicap": "NEEDS_PUSH_AND_SPLIT_SETTLEMENT_MODEL",
    "cards": "NEEDS_VERIFIED_TARGET_AND_PIT_FEATURES",
    "corners": "NEEDS_VERIFIED_TARGET_AND_PIT_FEATURES",
}
_MARKETS = {"1x2_ft", "over_under_2_5_ft", "btts_ft", "correct_score_ft", "over_under_0_5_ht"}
_MODELS = {
    "empirical_baseline", "poisson", "dixon_coles", "dynamic_elo", "gamma_poisson",
    "hierarchical_eb", "monthly_selection_and_calibration", "log_linear_ensemble",
}
_METRICS = {"accuracy", "brier", "ece", "log_loss"}
_COUNTS = {"eligible", "matched_n", "utc_day_blocks"}


def _count(value):
    return type(value) is int and 0 <= value <= 2**53 - 1


def _number(value):
    return (type(value) is int and abs(value) <= 2**53 - 1
            or type(value) is float and math.isfinite(value))


def _map(value, keys, check):
    return type(value) is dict and value.keys() <= set(keys) and all(check(v) for v in value.values())


def _interval(value):
    return type(value) is list and len(value) == 2 and all(_number(v) for v in value) and value[0] <= value[1]


def _score(value, with_intervals):
    keys = _METRICS | {"n"}
    if with_intervals:
        keys.add("interval_95_utc_day_bootstrap")
    return (type(value) is dict and value.keys() == keys and _count(value["n"])
            and all(_number(value[k]) for k in _METRICS)
            and (not with_intervals or _map(value["interval_95_utc_day_bootstrap"], _METRICS, _interval)))


def _delta(value):
    return (type(value) is dict and value.keys() == {"delta", "low", "high", "n_days"}
            and _count(value["n_days"]) and all(_number(value[k]) for k in ("delta", "low", "high"))
            and value["low"] <= value["high"])


def _table(value, *, paired=False, engine=False):
    if type(value) is not dict:
        return False
    status = value.get("status")
    if engine and status == "INSUFFICIENT_HISTORY_OR_HOLDOUT_NO_RANK":
        return value.keys() == {"status"}
    keys = _COUNTS | {"status", "per_candidate"}
    if paired:
        keys |= {"baseline", "scores", "deltas_vs_baseline"}
        valid = ("INSUFFICIENT_COMMON_SAMPLE_NO_COMPARISON", "DESCRIPTIVE_PAIRED_HOLDOUT_NOT_MODEL_PROMOTION")
    else:
        keys.add("models")
        valid = ("INSUFFICIENT_COMMON_SAMPLE_NO_RANK", "DESCRIPTIVE_HOLDOUT_NOT_MODEL_PROMOTION")
        if status == valid[1]:
            keys.add("descriptive_logloss_rank")
    if (value.keys() != keys or status not in valid or not all(_count(value[k]) for k in _COUNTS)
            or not _map(value["per_candidate"], _MODELS, _count)):
        return False
    if paired:
        return (value["baseline"] == "empirical_baseline"
                and _map(value["scores"], _MODELS, lambda v: _score(v, False))
                and _map(value["deltas_vs_baseline"], _MODELS - {"empirical_baseline"},
                         lambda v: _map(v, {"log_loss", "brier"}, _delta)))
    if not _map(value["models"], _MODELS, lambda v: _score(v, True)):
        return False
    if status == valid[0]:
        return not value["models"]
    ranks = value["descriptive_logloss_rank"]
    return (type(ranks) is list and len(ranks) == len(value["models"])
            and all(type(m) is str and m in value["models"] for m in ranks)
            and len(set(ranks)) == len(ranks))


def _market(value):
    return (type(value) is dict and value.keys() == {"single_models", "engines_and_ensembles", "paired_all_candidates"}
            and _table(value["single_models"])
            and _table(value["engines_and_ensembles"], engine=True)
            and _table(value["paired_all_candidates"], paired=True))


def _path(root, job_id):
    p = root / (job_id + ".sqlite3")
    if p.is_symlink() or (p.exists() and (not p.is_file() or p.stat().st_size>MAX_DB)):
        raise ValueError("Unsafe checkpoint file")
    return p


def _record(path):
    if not path.exists():
        return None
    with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True,timeout=5)) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, MAX_BODY)
        names = db.execute("SELECT type,name FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%'").fetchall()
        if names == []: # empty database after an interrupted new transaction
            return None
        if names != [("table","result")]:
            raise ValueError("Unexpected checkpoint database schema")
        rows = db.execute("SELECT id, body, sha FROM result LIMIT 2").fetchall()
        if not rows:
            return None
        if len(rows) != 1:
            raise ValueError("Unexpected checkpoint row count")
        row,body,digest = rows[0]
        if (row!=1 or type(body) is not bytes or len(body)>MAX_BODY or
                type(digest) is not str or not HEX.fullmatch(digest) or sha(body)!=digest):
            raise ValueError("Corrupt checkpoint content")
        return body,digest


def snapshot(root, keys, destination):
    root, destination = Path(root),Path(destination)
    expected=keymap(keys)
    if root.is_symlink() or (root.exists() and not root.is_dir()):
        raise ValueError("Unsafe local checkpoint directory")
    records=[]
    for job_id,key in sorted(expected.items()):
        row=_record(_path(root,job_id))
        if row is None:
            continue
        body,digest=row
        result=parse(body)
        validate_report(result,key)
        if encode(result)!=body:
            raise ValueError("Checkpoint is not canonically encoded")
        records.append({"job_id":job_id,"result":result,"result_sha256":digest})
    if not records:
        raise ValueError("No completed checkpoints available")
    data=encode({"format":FORMAT,"expected_jobs":sorted(expected),"records":records})
    if len(data)>MAX_BUNDLE:
        raise ValueError("Portable bundle exceeds limit")
    if destination.exists() or destination.is_symlink():
        raise FileExistsError("Use a new private destination for each snapshot")
    fd,draft=tempfile.mkstemp(prefix=".futodds-snapshot-",dir=destination.parent)
    try:
        with os.fdopen(fd,"wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        # Publish only a complete file, never replace an existing destination.
        os.link(draft,destination)
    finally:
        Path(draft).unlink(missing_ok=True)
    return {"bundle_sha256":sha(data),"completed_jobs":len(records),"expected_jobs":len(expected)}


def restore(source, expected_digest, root, keys):
    source,root=Path(source),Path(root)
    expected=keymap(keys)
    if source.is_symlink() or not source.is_file() or not HEX.fullmatch(expected_digest or ""):
        raise ValueError("Explicit local bundle and independently retained SHA-256 required")
    with source.open("rb") as f:
        data=f.read(MAX_BUNDLE+1)
    if len(data)>MAX_BUNDLE or sha(data)!=expected_digest:
        raise ValueError("Portable bundle digest/size mismatch")
    bundle=parse(data)
    if (type(bundle) is not dict or set(bundle)!={"format","expected_jobs","records"}
            or bundle["format"]!=FORMAT or bundle["expected_jobs"]!=sorted(expected)
            or type(bundle["records"]) is not list or not 1<=len(bundle["records"])<=len(expected)):
        raise ValueError("Portable bundle does not match these exact job identities")
    all_records={}
    for record in bundle["records"]:
        if type(record) is not dict or set(record)!={"job_id","result","result_sha256"}:
            raise ValueError("Invalid portable record")
        job_id=record["job_id"]
        if type(job_id) is not str or job_id not in expected or job_id in all_records:
            raise ValueError("Unknown or duplicate portable job")
        result=record["result"]
        validate_report(result,expected[job_id])
        body=encode(result)
        if len(body)>MAX_BODY or record["result_sha256"]!=sha(body):
            raise ValueError("Portable record digest or size mismatch")
        all_records[job_id]=(body,record["result_sha256"])

    if root.is_symlink() or (root.exists() and not root.is_dir()):
        raise ValueError("Unsafe local checkpoint directory")
    root.mkdir(mode=0o700,parents=True,exist_ok=True)
    # Check all current results before staging. Each write rechecks under its
    # SQLite lock. No overwrite; rerunning a partial restore is idempotent.
    for job_id,record in all_records.items():
        local=_record(_path(root,job_id))
        if local is not None and local!=record:
            raise ValueError("Local completed checkpoint conflicts with bundle")
    imported=0
    for job_id,(body,digest) in sorted(all_records.items()):
        path=_path(root,job_id)
        with closing(sqlite3.connect(path,timeout=30)) as db,db:
            db.execute("PRAGMA synchronous=FULL")
            db.execute("BEGIN IMMEDIATE")
            db.execute("CREATE TABLE IF NOT EXISTS result (id INTEGER PRIMARY KEY CHECK(id=1), body BLOB, sha TEXT)")
            if db.execute("SELECT type,name FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%'").fetchall() != [("table","result")]:
                raise ValueError("Unexpected checkpoint database schema")
            rows=db.execute("SELECT id,body,sha FROM result LIMIT 2").fetchall()
            if rows and rows!=[(1,body,digest)]:
                raise ValueError("Concurrent checkpoint conflicts with bundle")
            if not rows:
                db.execute("INSERT INTO result VALUES (1,?,?)",(body,digest))
                imported+=1
    return {"bundle_sha256":expected_digest,"records":len(all_records),"restored":imported}
