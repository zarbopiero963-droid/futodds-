"""Synthetic PRE-MATCH replay clock, not a model or PIT certification."""
from dataclasses import dataclass
from itertools import groupby

from e13_training_receipt import digest, evidence_utc


@dataclass(frozen=True)
class Fixture:
    key: str
    league: str
    kickoff: str
    cutoff: str


@dataclass(frozen=True)
class Release:
    key: str
    available: str
    label: int


def _identifier(value):
    return type(value) is str and 0 < len(value) <= 128 and value.strip() == value


def replay(fixtures, releases, *, minimum_history=1):
    """Report each fixture's as-of league history, not predictions.

    Callers supply *synthetic* fixture IDs and publication events separately.
    An absent outcome never becomes a donor. Labels published at the cutoff
    remain unavailable until a strictly later cutoff. This is rolling replay,
    deliberately separate from a frozen final holdout.
    """
    if type(fixtures) not in (list, tuple) or not 1 <= len(fixtures) <= 10_000:
        raise ValueError("bounded nonempty fixture sequence required")
    if type(releases) not in (list, tuple) or len(releases) > len(fixtures):
        raise ValueError("bounded release sequence required")
    if type(minimum_history) is not int or minimum_history < 1:
        raise ValueError("positive minimum history required")

    events = {}
    targets = []
    for row in fixtures:
        if type(row) is not Fixture or not all(map(_identifier, (row.key, row.league))):
            raise ValueError("validated fixture and league identities required")
        if row.key in events:
            raise ValueError("duplicate fixture")
        kick, cut = map(evidence_utc, (row.kickoff, row.cutoff))
        if cut >= kick:
            raise ValueError("cutoff must precede kickoff")
        events[row.key] = kick, row.league
        targets.append((cut, row.key))

    donors = []
    released = set()
    for row in releases:
        if type(row) is not Release or not _identifier(row.key) or row.key not in events:
            raise ValueError("release without known fixture")
        if row.key in released:
            raise ValueError("duplicate release")
        when = evidence_utc(row.available)
        kick, league = events[row.key]
        if when <= kick or type(row.label) is not int or row.label not in (0, 1):
            raise ValueError("invalid post-kickoff publication or binary label")
        released.add(row.key)
        donors.append((when, row.key, league, row.label))

    donors.sort()
    targets.sort()
    index, history, receipts = 0, {}, []
    empty = digest(["E13_SYNTHETIC_RELEASE_FRONTIER_V1"])
    for cut, peers in groupby(targets, lambda row: row[0]):
        while index < len(donors) and donors[index][0] < cut:
            when, key, league, label = donors[index]
            count, chain = history.get(league, (0, empty))
            history[league] = count + 1, digest([chain, key, when.isoformat(), label])
            index += 1
        for _, key in peers:
            kick, league = events[key]
            count, chain = history.get(league, (0, empty))
            receipts.append({"key": key, "league": league, "cutoff": cut.isoformat(),
                             "kickoff": kick.isoformat(), "history_count": count,
                             "history_sha256": chain, "status": "HISTORY_READY" if
                             count >= minimum_history else "INSUFFICIENT_HISTORY"})
    return {"scope": "SYNTHETIC_OFFLINE_ONLY", "promotion": False,
            "pit_certified": False, "receipts": receipts}
