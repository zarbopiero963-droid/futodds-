"""Audit synthetic scheduler receipts; no scheduler, clock or I/O side effects."""
import argparse
from datetime import datetime
import hashlib
import json
import re


ZERO = "0" * 64
FIELDS = {"job", "kind", "at", "previous", "payload"}


def digest(obj):
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()


def _sha(value):
    return isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value) is not None


def _utc(value):
    if not isinstance(value, str) or "T" not in value:
        raise ValueError("timestamp needs explicit timezone")
    ts = datetime.fromisoformat(value)
    if ts.utcoffset() is None:
        raise ValueError("timestamp needs explicit timezone")
    return ts


def audit(schedule, records, *, expected_schedule_sha, expected_tip_sha):
    """Check a bounded synthetic sequence against separately expected digests.

    Each job permits start, optional retry events, one commit strictly before
    kickoff, and read-only replays matching the committed payload, or a terminal
    missed/backfill at or after kickoff. An incomplete job is not a PASS.
    """
    if not isinstance(schedule, dict) or not 1 <= len(schedule) <= 100:
        raise ValueError("invalid bounded schedule")
    if not isinstance(records, (list, tuple)) or len(records) > 400:
        raise ValueError("invalid bounded journal")
    if not _sha(expected_schedule_sha) or digest(schedule) != expected_schedule_sha:
        raise ValueError("schedule digest mismatch")
    if not _sha(expected_tip_sha):
        raise ValueError("invalid expected checkpoint")
    windows = {}
    for job, item in schedule.items():
        if not isinstance(job, str) or not job or not isinstance(item, list) or len(item) != 2:
            raise ValueError("invalid schedule item")
        windows[job] = tuple(map(_utc, item))
        if windows[job][0] >= windows[job][1]:
            raise ValueError("cutoff must precede kickoff")
    states = {}
    tip = ZERO
    last = None
    for event in records:
        if not isinstance(event, dict) or set(event) != FIELDS:
            raise ValueError("invalid journal event")
        when = _utc(event["at"])
        if event["previous"] != tip or (last is not None and when < last):
            raise ValueError("journal link or time out of order")
        job, action, payload = event["job"], event["kind"], event["payload"]
        if not isinstance(job, str) or job not in windows:
            raise ValueError("job absent from schedule")
        cutoff, kickoff = windows[job]
        state, old = states.get(job, ("PENDING", None))
        if action in ("commit", "replay"):
            if not _sha(payload):
                raise ValueError("missing artifact digest")
        elif payload is not None:
            raise ValueError("unexpected artifact digest")
        if action == "start" and state == "PENDING" and cutoff <= when < kickoff:
            states[job] = ("IN_PROGRESS", None)
        elif action == "retry" and state == "IN_PROGRESS" and when < kickoff:
            pass
        elif action == "commit" and state == "IN_PROGRESS" and when < kickoff:
            states[job] = ("COMMITTED_PREMATCH", payload)
        elif action == "replay" and state == "COMMITTED_PREMATCH" and old == payload:
            pass
        elif action == "missed_backfill" and state in ("PENDING", "IN_PROGRESS") and when >= kickoff:
            states[job] = ("MISSED_BACKFILL_ONLY", None)
        else:
            raise ValueError("invalid transition, altered replay or missed cutoff")
        tip, last = digest(event), when
    if tip != expected_tip_sha:
        raise ValueError("checkpoint tip mismatch")
    return {"scope": "SYNTHETIC_OFFLINE_ONLY", "operational_h24": False,
            "schedule_sha256": expected_schedule_sha, "tip_sha256": tip,
            "jobs": {job: states.get(job, ("PENDING", None))[0] for job in sorted(windows)}}


def demo_fixture():
    def at(hour):
        return f"2026-01-01T{hour:02}:00:00Z"
    schedule = {"fixture-1": [at(8), at(12)], "fixture-2": [at(8), at(11)]}
    payload = digest({"synthetic": "prediction"})
    records = []
    for job, action, hour, artifact in (
        ("fixture-1", "start", 8, None), ("fixture-1", "retry", 9, None),
        ("fixture-1", "commit", 10, payload), ("fixture-2", "missed_backfill", 11, None),
        ("fixture-1", "replay", 12, payload),
    ):
        records.append({"job": job, "kind": action, "at": at(hour), "payload": artifact,
                        "previous": digest(records[-1]) if records else ZERO})
    return schedule, records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", required=True)
    parser.parse_args()
    schedule, records = demo_fixture()
    print(json.dumps(audit(schedule, records, expected_schedule_sha=digest(schedule),
                           expected_tip_sha=digest(records[-1])), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
