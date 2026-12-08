"""E12 isolated points/goals venue profile, not a feature feed or PIT certification."""
from dataclasses import dataclass
from itertools import islice

from e12_asof import JoinContractError, _instant

MAX_ROWS = 2_000
MAX_WINDOW = 20
VENUES = ("home", "away")


@dataclass(frozen=True)
class CompletedMatch:
    fixture: str
    competition: str
    home: str
    away: str
    kickoff_utc: str
    published_utc: str | None
    status: str
    home_goals: int
    away_goals: int


def _identity(value):
    return type(value) is str and 0 < len(value) <= 128 and bool(value.strip()) and value == value.strip()


def _totals(rows):
    n = len(rows)
    gf = sum(x for x, _ in rows)
    ga = sum(y for _, y in rows)
    # Points here are the stated generic 3/1/0 rule without adjustments.
    pts = sum(3 if x > y else 1 if x == y else 0 for x, y in rows)
    return {
        "games": n, "points": pts, "goals_for": gf, "goals_against": ga,
        "points_per_match": pts / n if n else None,
        "goals_for_per_match": gf / n if n else None,
        "goals_against_per_match": ga / n if n else None,
    }


def venue_profile(rows, *, team, competition, cutoff_utc, target_kickoff_utc,
                  window=5, research_estimated=False):
    """Last N prior same-competition results *per venue*, revised by publication.

    Strict result boundary: publication < cutoff < target kickoff. Source labels
    are caller-attested. Inferred rows are eligible only in research mode, and
    research output is labeled independently of the rows ultimately selected.
    """
    if not (_identity(team) and _identity(competition)):
        raise JoinContractError("competitions and teams must be nonempty stable IDs")
    if type(window) is not int or not 1 <= window <= MAX_WINDOW or type(research_estimated) is not bool:
        raise JoinContractError("bounded window and explicit boolean research flag required")
    cutoff, kickoff = _instant(cutoff_utc), _instant(target_kickoff_utc)
    if cutoff >= kickoff:
        raise JoinContractError("cutoff must strictly precede target kickoff")
    histories = {name: [] for name in VENUES}
    identities = {}
    seen = set()
    revisions = {}
    for i, row in enumerate(islice(rows, MAX_ROWS + 1)):
        if i >= MAX_ROWS:
            raise JoinContractError("row limit")
        if type(row) is not CompletedMatch:
            raise JoinContractError("invalid result type")
        if row.competition != competition:
            continue
        if row.status == "UNKNOWN":
            if row.published_utc is not None:
                raise JoinContractError("unknown publication must be null")
            continue
        if row.status not in ("VERIFIED", "INFERRED"):
            raise JoinContractError("unrecognized publication provenance")
        if row.status == "INFERRED" and not research_estimated:
            continue
        played, published = _instant(row.kickoff_utc), _instant(row.published_utc)
        if published <= played:
            raise JoinContractError("publication must follow result fixture kickoff")
        if published >= cutoff:
            continue
        if not all(map(_identity, (row.fixture, row.home, row.away))) or row.home == row.away:
            raise JoinContractError("invalid eligible match identity")
        if any(type(x) is not int or not 0 <= x <= 100 for x in (row.home_goals, row.away_goals)):
            raise JoinContractError("invalid eligible score")
        identity = (played, row.home, row.away)
        if identities.setdefault(row.fixture, identity) != identity:
            raise JoinContractError("conflicting eligible fixture identity")
        key = (row.fixture, published)
        if key in seen:
            raise JoinContractError("ambiguous eligible revision")
        seen.add(key)
        if row.fixture not in revisions or revisions[row.fixture][0] < published:
            revisions[row.fixture] = (published, played, row)
    played_times = set()
    for _, played, row in revisions.values():
        if team not in (row.home, row.away):
            continue
        if played in played_times:
            raise JoinContractError("simultaneous eligible fixtures for one team")
        played_times.add(played)
        if team == row.home:
            histories["home"].append((played, row.home_goals, row.away_goals))
        else:
            histories["away"].append((played, row.away_goals, row.home_goals))
    output = {name: _totals([(x, y) for _, x, y in sorted(histories[name])[-window:]])
              for name in VENUES}
    return {
        "scope": "ASSUMED_SOURCE_DAY_RESEARCH_ONLY" if research_estimated else "CALLER_ATTESTED_FIXTURE_ONLY",
        "provider_pit_verified": False, "window_per_venue": window, "venues": output,
    }
