"""Hash-pinned E13 capture admission only; no provider, fit, scoring or custody."""
from dataclasses import dataclass
from hashlib import sha256
from hmac import compare_digest
import json
import re

from e13_history_model import Match, frozen_fingerprints
from e13_sealed_forecast import ForecastTarget
from e13_training_receipt import evidence_utc


@dataclass(frozen=True, slots=True)
class Admission:
    donors: tuple[Match, ...]
    targets: tuple[ForecastTarget, ...]
    donor_sha256: str
    target_sha256: str


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _pinned(raw, pin):
    if (type(raw) is not bytes or not 0 < len(raw) <= 2_000_000
            or type(pin) is not str or re.fullmatch(r"[a-f0-9]{64}", pin) is None
            or not compare_digest(sha256(raw).hexdigest(), pin)):
        raise ValueError("invalid or mismatched raw pin")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs)
    except (UnicodeError, RecursionError) as error:
        raise ValueError("invalid capture encoding or nesting") from error


def _shape(row, names):
    if type(row) is not dict or set(row) != set(names.split()):
        raise ValueError("unexpected record shape")


def _identifier(value):
    if type(value) is not str or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_./:-]{0,127}", value) is None:
        raise ValueError("invalid identifier")
    return value


def _stamp(value):
    if type(value) is not str or not 0 < len(value) <= 40:
        raise ValueError("invalid timestamp")
    return evidence_utc(value)


def admit(manifest_raw, capture_raw, *, manifest_sha256, capture_sha256, league):
    """Decode bounded capture slices against externally trusted raw pins.

    A pin binds supplied bytes, not provider authenticity or when a manifest
    was committed. Hashes returned below are observations, not trusted pins.
    Capture slices must not contain any held-out outcomes, used or unused.
    """
    _identifier(league)
    manifest = _pinned(manifest_raw, manifest_sha256)
    captures = _pinned(capture_raw, capture_sha256)
    _shape(manifest, "schema source_namespace canonical_namespace fixtures")
    _shape(captures, "schema source_namespace rows")
    if manifest["schema"] != "e13-capture-manifest-v1" or captures["schema"] != "e13-capture-slice-v1":
        raise ValueError("invalid schema")
    source_ns = _identifier(manifest["source_namespace"])
    _identifier(manifest["canonical_namespace"])
    if captures["source_namespace"] != source_ns:
        raise ValueError("source namespace mismatch")
    fixtures, rows = manifest["fixtures"], captures["rows"]
    if (type(fixtures) is not list or not 3 <= len(fixtures) <= 1200
            or type(rows) is not list or not len(fixtures) <= len(rows) <= 2 * len(fixtures)):
        raise ValueError("fixture or capture count outside bounds")

    mappings = {}
    teams_at_kickoff = set()
    seen_fixture_ids = set()
    used_ordinals = set()
    stages = {"fit": [], "calibration": [], "holdout": []}
    target_rows = []

    def bind(kind, source_id, canonical_id):
        for direction, key, value in ((0, source_id, canonical_id), (1, canonical_id, source_id)):
            if mappings.setdefault((kind, direction, key), value) != value:
                raise ValueError("inconsistent source to canonical mapping")

    def capture(ordinal, kind, identity):
        if type(ordinal) is not int or not 0 <= ordinal < len(rows) or ordinal in used_ordinals:
            raise ValueError("invalid or reused capture ordinal")
        used_ordinals.add(ordinal)
        row = rows[ordinal]
        suffix = "kickoff" if kind == "context" else "status home_goals away_goals"
        _shape(row, "type identity observed_at " + suffix)
        if row["type"] != kind or row["identity"] != identity:
            raise ValueError("capture role or source identity mismatch")
        return row

    for item in fixtures:
        _shape(item, "source canonical kickoff cutoff stage context_ordinal final_ordinal")
        source, canonical = item["source"], item["canonical"]
        for identity in (source, canonical):
            _shape(identity, "fixture home away competition season")
            for value in identity.values():
                _identifier(value)
            if identity["home"] == identity["away"]:
                raise ValueError("home and away must be distinct")
        for field in source:
            bind("team" if field in ("home", "away") else field, source[field], canonical[field])

        key, home, away = (canonical[name] for name in ("fixture", "home", "away"))
        if canonical["competition"] != league or key in seen_fixture_ids:
            raise ValueError("unexpected competition or duplicate fixture")
        seen_fixture_ids.add(key)
        kickoff, cutoff = _stamp(item["kickoff"]), _stamp(item["cutoff"])
        slots = {(kickoff, home), (kickoff, away)}
        if slots.intersection(teams_at_kickoff):
            raise ValueError("simultaneous same-team fixtures")
        teams_at_kickoff.update(slots)
        ctx = capture(item["context_ordinal"], "context", source)
        if not (_stamp(ctx["observed_at"]) < cutoff < kickoff) or _stamp(ctx["kickoff"]) != kickoff:
            raise ValueError("context outside cutoff or kickoff mismatch")

        stage = item["stage"]
        if type(stage) is not str or stage not in stages:
            raise ValueError("invalid fixture stage")
        if stage == "holdout":
            if item["final_ordinal"] is not None:
                raise ValueError("holdout cannot reference an outcome")
            target = ForecastTarget(key, home, away, league, kickoff.isoformat(), cutoff.isoformat())
            target_rows.append((cutoff, kickoff, target))
            stages[stage].append((cutoff, None, target))
        else:
            final = capture(item["final_ordinal"], "final", source)
            arrived = _stamp(final["observed_at"])
            goals = (final["home_goals"], final["away_goals"])
            if (not kickoff < arrived or final["status"] != "FINAL_REGULATION"
                    or any(type(goal) is not int or not 0 <= goal <= 100 for goal in goals)):
                raise ValueError("invalid regulation donor result or observation time")
            donor = Match(key=key, home=home, away=away, stage=stage, league=league,
                          kickoff=kickoff.isoformat(), cutoff=cutoff.isoformat(),
                          available=arrived.isoformat(), availability="CALLER_ATTESTED",
                          hg=goals[0], ag=goals[1])
            stages[stage].append((cutoff, arrived, donor))

    if len(used_ordinals) != len(rows):
        raise ValueError("unreferenced capture rows prohibited")
    if any(not block for block in stages.values()):
        raise ValueError("all chronological stages required")
    for previous, following in (("fit", "calibration"), ("calibration", "holdout")):
        if max(x[1] for x in stages[previous]) >= min(x[0] for x in stages[following]):
            raise ValueError("observation crosses chronological split")

    donor_rows = sorted(stages["fit"] + stages["calibration"], key=lambda row: (row[0], row[2].key))
    target_rows.sort(key=lambda row: (row[0], row[2].key))
    pins = frozen_fingerprints([(_stamp(r.kickoff), arrived, r) for _, arrived, r in donor_rows],
                               target_rows)
    return Admission(tuple(row[2] for row in donor_rows), tuple(row[2] for row in target_rows),
                     **pins)
