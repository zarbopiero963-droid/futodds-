"""E09 isolated historical-form bridge for I23/I42 (alias) and I43."""
from dataclasses import dataclass
from datetime import datetime, timezone
import math
from statistics import mean, stdev

from futodds.science.indicators_prematch import defensive_reliability, scoring_consistency

IDS = {"I23": "scoring_consistency", "I42": "scoring_consistency", "I43": "defensive_reliability"}
# Resolve only with audited source semantics: confirm LIVE and move/implement a
# real event-time contract; or approve a formal scope/catalog change to PRE.
QUARANTINED = frozenset({"I82", "I83"})
MIN_HISTORY = 5
AVAILABILITY = {"VERIFIED", "ESTIMATED_RESEARCH_ONLY"}


def _identity(value):
    return isinstance(value, str) and bool(value.strip())


def _utc(instant):
    if not isinstance(instant, datetime) or instant.utcoffset() is None:
        raise ValueError("timezone-aware timestamp required")
    return instant.astimezone(timezone.utc)


@dataclass(frozen=True)
class Result:
    key: str
    league: str
    home: str
    away: str
    kickoff: datetime
    available_at: datetime
    availability: str
    hg: int
    ag: int


def calculate(results, *, league, team, cutoff, kickoff, research_estimates=False):
    """Call the indicator routines on previous same-league FT observations.

    VERIFIED is caller-attested, not proven here. Estimated timestamps are
    offline research only. For a relevant row before the cutoff, unknown
    provenance or an unapproved estimate blocks conservatively even if that
    row would fall outside the five-result window.
    """
    if not (_identity(league) and _identity(team)):
        raise ValueError("nonempty stable team and league IDs required")
    cutoff, kickoff = _utc(cutoff), _utc(kickoff)
    if cutoff >= kickoff:
        raise ValueError("cutoff must strictly precede kickoff")
    if type(research_estimates) is not bool:
        raise ValueError("explicit research flag required")
    history = []
    for r in results:
        if r.league != league or team not in (r.home, r.away):
            continue
        try:
            played, available = _utc(r.kickoff), _utc(r.available_at)
        except ValueError as exc:
            raise ValueError("invalid result availability") from exc
        if available <= played:
            raise ValueError("invalid result availability")
        if available >= cutoff:
            continue
        if r.availability not in AVAILABILITY:
            raise ValueError("unknown result availability evidence")
        if r.availability != "VERIFIED" and not research_estimates:
            raise ValueError("estimated history is research only")
        if not all(map(_identity, (r.key, r.league, r.home, r.away))):
            raise ValueError("nonempty stable result and team IDs required")
        if r.home == r.away or any(type(g) is not int or g < 0 for g in (r.hg, r.ag)):
            raise ValueError("invalid selected FT result")
        gf, ga = (r.hg, r.ag) if team == r.home else (r.ag, r.hg)
        history.append((played, r.key, gf, ga, r.availability))
    if len({r[1] for r in history}) != len(history) or len({r[0] for r in history}) != len(history):
        raise ValueError("duplicate or simultaneous games for one team")
    history.sort()
    history = history[-MIN_HISTORY:]
    if len(history) < MIN_HISTORY:
        return {"status": "NOT_TESTED_INSUFFICIENT_HISTORY", "values": {}, "estimated": 0}
    gf, ga = [r[2] for r in history], [r[3] for r in history]
    candidates = {"I23": scoring_consistency(gf), "I43": defensive_reliability(ga)}
    for ident, seq in (("I23", gf), ("I43", ga)):
        avg = mean(seq)
        reference = math.nan if not avg else avg / (avg + stdev(seq))
        value = candidates[ident]
        if math.isnan(reference):
            if not math.isnan(value):
                raise ValueError("undefined history disagrees with oracle")
            candidates[ident] = None
        elif not math.isclose(value, reference, abs_tol=1e-14, rel_tol=1e-14):
            raise ValueError("indicator disagrees with independent sample-variance oracle")
    values = {**candidates, "I42": candidates["I23"]}
    estimated = sum(r[4] != "VERIFIED" for r in history)
    return {"status": "ASSUMED_AVAILABILITY_RESEARCH_ONLY" if estimated else "INPUT_CONTRACT_ONLY",
            "values": values, "estimated": estimated}
