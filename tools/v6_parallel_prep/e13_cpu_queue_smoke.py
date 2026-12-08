"""Run actual E13 CPU fit behind the local queue, on generated fixtures only."""
import argparse
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from pathlib import Path
import random

import e13_cpu_queue
import e13_history_model
import e13_point_in_time
import e13_training_receipt


def _json(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _sha(data):
    return sha256(data).hexdigest()


def _fixture(seed):
    rng = random.Random(seed)
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    rows = []
    for i in range(120):
        kickoff = start + timedelta(days=i+(4 if i >= 75 else 0)+(4 if i >= 95 else 0))
        cutoff = kickoff-timedelta(minutes=1)
        home, away = ("synthetic-a", "synthetic-b") if i % 2 else ("synthetic-b", "synthetic-a")
        rows.append(e13_history_model.Match(
            f"generated:{seed}:{i}", home, away,
            "fit" if i < 75 else "calibration" if i < 95 else "holdout",
            kickoff.isoformat(), cutoff.isoformat(), (kickoff+timedelta(days=1)).isoformat(),
            "ESTIMATED_OFFLINE", rng.randrange(4), rng.randrange(3), f"synthetic:{seed}"))
    return rows


def _bundle(seed):
    rows = _fixture(seed)
    common = dict(schema=e13_point_in_time.SCHEMA, mode="synthetic",
                  source_namespace="test.generated:v1", canonical_namespace="test.canonical:v1")
    raw = _json(dict(common, fixtures=[
        dict(source_id=m.key, fixture=m.key, home=m.home, away=m.away,
             competition=m.league, season="test:2026", kickoff=m.kickoff, cutoff=m.cutoff)
        for m in rows]))
    history = _json([vars(m) for m in rows])
    source_pin = _sha(history)
    observations = []
    for i, m in enumerate(rows):
        for field in ("fixture_context", "final_result"):
            arrived = m.available if field == "final_result" else (
                datetime.fromisoformat(m.cutoff)-timedelta(seconds=1)).isoformat()
            observations.append(dict(capture_id=f"{m.key}:{field}", fixture=m.key,
                                     field=field, source_sha256=source_pin, source_ordinal=i,
                                     observed_at=arrived, basis="fixture"))
    receipt = _json(dict(common, dataset_sha256=_sha(raw), observations=observations))
    job = e13_cpu_queue.Job(f"synthetic-{seed}", raw, receipt, _sha(raw), _sha(receipt),
                            common["source_namespace"], common["canonical_namespace"],
                            ("fixture_context",), "synthetic")
    return job, rows, source_pin


def run_synthetic_cpu(directory, *, max_jobs=1):
    """Use only internally generated data; never accepts a dataset path."""
    fixtures = {bundle[0].name: bundle for bundle in (_bundle(13), _bundle(29))}
    modules = [Path(__file__)] + [Path(m.__file__) for m in (
        e13_cpu_queue, e13_history_model, e13_point_in_time, e13_training_receipt)]
    runner_sha = _sha(_json([(p.name, _sha(p.read_bytes())) for p in modules]))

    def run(job):
        expected, rows, source_pin = fixtures[job.name]
        if job != expected or job.mode != "synthetic":
            raise ValueError("non-synthetic input refused")
        if _sha(_json([vars(m) for m in rows])) != source_pin:
            raise ValueError("generated fixture bytes changed")
        report = e13_history_model.train(rows, league=rows[0].league, research_estimated=True,
                     lineage=dict(source_sha256=source_pin, manifest_sha256=job.receipt_sha256))
        return _json(dict(schema="e13-synthetic-cpu-evidence/v1", certification=False,
                          mode="SYNTHETIC_RESEARCH_ONLY", model_sha256=report["model_sha256"],
                          prediction_sha256=report["holdout"]["prediction_sha256"],
                          fit_rows=report["fit_rows"],
                          synthetic_evaluation_rows=report["holdout"]["rows"]))

    return e13_cpu_queue.run_queue(directory, [b[0] for b in fixtures.values()],
                                   runner_sha256=runner_sha, run_cpu=run,
                                   allow_research=True, max_jobs=max_jobs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True,
                        help="existing owner-only, local scratch directory")
    parser.add_argument("--max-jobs", type=int, choices=range(3), default=1)
    args = parser.parse_args()
    print(_json(run_synthetic_cpu(args.directory, max_jobs=args.max_jobs)).decode())


if __name__ == "__main__":
    main()
