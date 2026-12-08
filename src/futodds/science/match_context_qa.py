"""E07 #114/#116: pre-cutoff competitive stakes and squad injury bounds."""
from dataclasses import dataclass
from fractions import Fraction

from .spatial_exposure_qa import _identifier, _int


@dataclass(frozen=True)
class SeasonScenario:
    scenario_id: str
    match_outcome: str
    season_target_met: bool
    mass: int


@dataclass(frozen=True)
class MatchStakes:
    if_win: Fraction
    if_draw: Fraction
    if_loss: Fraction

    @property
    def win_loss_delta(self) -> Fraction:
        return self.if_win - self.if_loss


def conditional_match_stakes(
    scenarios: tuple[SeasonScenario, ...], *, available_ms: int, cutoff_ms: int,
) -> MatchStakes:
    """Conditional target reach rates of a supplied joint season model.

    Each row represents a disjoint simulation atom with an integer relative
    weight. The caller must qualify target definition, scenario completeness,
    rules, source and information history. This does not measure motivation.
    """
    cutoff = _int(cutoff_ms, 0, 2**63 - 1)
    _int(available_ms, 0, cutoff)
    total = dict.fromkeys(("WIN", "DRAW", "LOSS"), 0)
    success = total.copy()
    seen: set[str] = set()
    for row in scenarios:
        ident = _identifier(row.scenario_id)
        if ident in seen:
            raise ValueError("duplicate scenario")
        seen.add(ident)
        if row.match_outcome not in total or type(row.season_target_met) is not bool:
            raise ValueError("invalid outcome or target status")
        mass = _int(row.mass, 1, 2**63 - 1)
        total[row.match_outcome] += mass
        if row.season_target_met:
            success[row.match_outcome] += mass
    if not all(total.values()):
        raise ValueError("all outcome conditionals must have positive mass")
    return MatchStakes(*(Fraction(success[k], total[k]) for k in ("WIN", "DRAW", "LOSS")))


@dataclass(frozen=True)
class SquadStatus:
    player_id: str
    state: str
    known_ms: int


@dataclass(frozen=True)
class InjuryUnavailability:
    roster_size: int
    injury_count: int
    unknown_count: int

    @property
    def lower(self) -> Fraction:
        return Fraction(self.injury_count, self.roster_size)

    @property
    def upper(self) -> Fraction:
        return Fraction(self.injury_count + self.unknown_count, self.roster_size)


def injury_unavailability_bounds(
    roster: frozenset[str], statuses: tuple[SquadStatus, ...], *,
    roster_known_ms: int, cutoff_ms: int,
) -> InjuryUnavailability:
    """Sharp bounds for the fraction unavailable due to injury.

    Absence of a record is UNKNOWN, never fit. OTHER is qualified non-injury
    unavailability, not a medical inference. Inputs are a single caller-
    qualified roster snapshot and at most one current status per player.
    """
    cutoff = _int(cutoff_ms, 0, 2**63 - 1)
    _int(roster_known_ms, 0, cutoff)
    if type(roster) is not frozenset or not roster:
        raise ValueError("complete roster required")
    for ident in roster:
        _identifier(ident)
    seen: set[str] = set()
    injured = known = 0
    for status in statuses:
        ident = _identifier(status.player_id)
        if ident not in roster or ident in seen:
            raise ValueError("status is not unique within roster")
        seen.add(ident)
        _int(status.known_ms, 0, cutoff)
        if status.state not in ("AVAILABLE", "INJURY", "OTHER", "UNKNOWN"):
            raise ValueError("invalid availability state")
        known += status.state != "UNKNOWN"
        injured += status.state == "INJURY"
    return InjuryUnavailability(len(roster), injured, len(roster) - known)
