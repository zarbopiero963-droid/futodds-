"""E07 #114/#116 exact independent combinatorial checks."""
from dataclasses import replace
from fractions import Fraction
from itertools import product
from random import Random

import pytest

from futodds.science.match_context_qa import (
    SeasonScenario, SquadStatus, conditional_match_stakes, injury_unavailability_bounds,
)


CLOCK = {"available_ms": 1000, "cutoff_ms": 1000}
ROSTER_CLOCK = {"roster_known_ms": 1000, "cutoff_ms": 1000}
ROWS = (
    SeasonScenario("a", "WIN", True, 3), SeasonScenario("b", "WIN", False, 2),
    SeasonScenario("c", "DRAW", True, 1),
    SeasonScenario("d", "LOSS", True, 1), SeasonScenario("e", "LOSS", False, 1),
)


def test_weighted_stakes_and_negative_not_clamped():
    answer = conditional_match_stakes(ROWS, **CLOCK)
    assert (answer.if_win, answer.if_draw, answer.if_loss) == (Fraction(3, 5), 1, Fraction(1, 2))
    assert answer.win_loss_delta == Fraction(1, 10)
    invert = tuple(replace(x, season_target_met=not x.season_target_met) for x in ROWS)
    assert conditional_match_stakes(invert, **CLOCK).win_loss_delta == -Fraction(1, 10)


def test_stakes_against_enumerated_equiprobable_atoms():
    rng = Random(114)
    for _ in range(120):
        sample = tuple(SeasonScenario(str(i), outcome, bool(rng.randrange(2)), rng.randrange(1, 9))
                       for i, outcome in enumerate(("WIN", "DRAW", "LOSS") * 7))
        expanded = [(x.match_outcome, x.season_target_met) for x in sample for _ in range(x.mass)]

        def conditional(outcome):
            pool = [int(target_met) for label, target_met in expanded if label == outcome]
            return Fraction(pool.count(1), len(pool))

        out = conditional_match_stakes(tuple(reversed(sample)), **CLOCK)
        assert [out.if_win, out.if_draw, out.if_loss] == list(map(conditional, ("WIN", "DRAW", "LOSS")))
        assert out.win_loss_delta == conditional("WIN") - conditional("LOSS")


@pytest.mark.parametrize("rows,opts", [
    (ROWS[:-2], {}),
    (ROWS + (ROWS[0],), {}),
    (ROWS + (replace(ROWS[0], scenario_id="f", mass=0),), {}),
    (ROWS + (replace(ROWS[0], scenario_id="f", mass=True),), {}),
    (ROWS + (replace(ROWS[0], scenario_id="f", season_target_met=1),), {}),
    (ROWS + (replace(ROWS[0], scenario_id="f", match_outcome="UNKNOWN"),), {}),
    (ROWS, {"available_ms": 1001}),
])
def test_bad_stakes_input(rows, opts):
    with pytest.raises(ValueError):
        conditional_match_stakes(rows, **(CLOCK | opts))


def test_injury_bounds_against_exhaustive_unknown_assignments():
    roster = frozenset("abcd")
    for labels in product(("INJURY", "AVAILABLE", "OTHER", "UNKNOWN", None), repeat=4):
        observed = tuple(
            SquadStatus(player, state, 900) for player, state in zip("abcd", labels) if state is not None
        )
        possibilities = [(0, 1) if s in (None, "UNKNOWN") else (int(s == "INJURY"),) for s in labels]
        rates = [Fraction(sum(p), 4) for p in product(*possibilities)]
        out = injury_unavailability_bounds(roster, observed, **ROSTER_CLOCK)
        assert (out.lower, out.upper) == (min(rates), max(rates))
        assert out.unknown_count == labels.count("UNKNOWN") + labels.count(None)


@pytest.mark.parametrize("statuses,opts", [
    ((SquadStatus("a", "INJURY", 1001),), {}),
    ((SquadStatus("a", "INJURY", True),), {}),
    ((SquadStatus("b", "OTHER", 900),), {}),
    ((SquadStatus("a", "RUMOR", 900),), {}),
    ((SquadStatus("a", "OTHER", 900), SquadStatus("a", "INJURY", 901)), {}),
    ((), {"roster_known_ms": 1001}),
])
def test_bad_injury_input(statuses, opts):
    with pytest.raises(ValueError):
        injury_unavailability_bounds(frozenset("a"), statuses, **(ROSTER_CLOCK | opts))
