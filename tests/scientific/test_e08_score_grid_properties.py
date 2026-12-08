"""Synthetic dyadic-atom invariants for E08 score-grid slots 19–22."""
from collections import Counter

import numpy as np
import pytest

from futodds.science.markets import ScoreMatrix


def _atoms(width, seed):
    # Non-symmetric deterministic sparse integer counts, independent of production.
    return [
        (h, a, 1 + ((17 * h + 13 * a + seed) % 31))
        for h in range(width)
        for a in range(width)
        if (37 * h + 41 * a + seed) % 11 < 3
    ]


def _raw(width, atoms):
    covered = sum(n for _, _, n in atoms)
    denom = 1 << (covered.bit_length() + 1)
    raw = np.zeros((width, width))
    for h, a, n in atoms:
        raw[h, a] = n / denom
    return raw, denom, 1 - covered / denom


@pytest.mark.hard
@pytest.mark.parametrize("width,seed", [(3, 5), (9, 17), (31, 991)])
def test_e08_dyadic_transpose_and_raw_tail_19_22(width, seed):
    atoms = _atoms(width, seed)
    raw, denom, tail = _raw(width, atoms)
    f = ScoreMatrix(raw, tail_mass=tail, renormalized=False)
    r = ScoreMatrix(raw.T, tail_mass=tail, renormalized=False)
    ft, rt = f.correct_score(), r.correct_score()
    assert ft["other"] == rt["other"] == tail
    assert sum(ft.values()) == sum(rt.values()) == 1
    for h, a, n in atoms:
        assert ft[f"{h}-{a}"] == rt[f"{a}-{h}"] == n / denom
        assert f.correct_score(h, a) == {"probability": n / denom, "in_grid": True}
    assert f.goal_count_distribution() == r.goal_count_distribution()
    assert f.goal_difference_distribution() == {
        -d: p for d, p in r.goal_difference_distribution().items()
    }
    conditional = ScoreMatrix(raw, tail_mass=tail).correct_score()
    assert conditional["other"] == 0
    assert sum(conditional.values()) == pytest.approx(1, rel=0, abs=1e-14)


@pytest.mark.hard
def test_e08_dyadic_grid_numeric_stress_19_22():
    # The contract is square; use 257² cells, including structural zeros.
    width = 257
    atoms = _atoms(width, 902)
    raw, denom, tail = _raw(width, atoms)
    grid = ScoreMatrix(raw, tail_mass=tail, renormalized=False)
    # Exact integer atom ledger, independent of masks and floating reductions.
    totals, differences = Counter(), Counter()
    for home, away, count in atoms:
        totals[home + away] += count
        differences[home - away] += count
    assert grid.goal_count_distribution() == {
        t: totals[t] / denom for t in range(2 * width - 1)
    }
    assert grid.goal_difference_distribution() == {
        d: differences[d] / denom for d in range(1 - width, width)
    }
    scores = grid.correct_score()
    assert len(scores) == width**2 + 1
    wanted = {f"{h}-{a}": n / denom for h, a, n in atoms}
    assert scores.pop("other") == tail
    assert all(p == wanted.get(k, 0) for k, p in scores.items())
    assert sum(scores.values()) + tail == 1


@pytest.mark.hard
@pytest.mark.parametrize(
    "slot,anchor,replacement",
    [
        ("19", "self.matrix = cleaned", "self.matrix = cleaned if self.renormalized else cleaned / covered"),
        ("20", "totals = self.home_goals[:, None] + self.away_goals[None, :]",
         "totals = self.home_goals[:, None] - self.away_goals[None, :]"),
        ("21", "diff = self.home_goals[:, None] - self.away_goals[None, :]",
         "diff = self.away_goals[None, :] - self.home_goals[:, None]"),
        ("22", 'out["other"] = self.tail_mass if not self.renormalized else 0.0', 'out["other"] = 0.0'),
    ],
    ids=["19-raw-normalized", "20-total-as-difference", "21-reversed-difference", "22-dropped-tail"],
)
def test_e08_dyadic_grid_rejects_named_mutation(slot, anchor, replacement, monkeypatch):
    """Produce only an in-memory copy; compilation errors are not mutant kills."""
    from pathlib import Path
    import sys
    import types
    from futodds.science import markets

    source = Path(markets.__file__).read_text(encoding="utf-8")
    if slot == "20":
        prefix = "    def goal_count_distribution(self) -> dict[int, float]:\n        "
        anchor, replacement = prefix + anchor, prefix + replacement
    assert source.count(anchor) == 1, f"source anchor drift for slot {slot}"
    name = f"futodds.science._e08_grid_mutant_{slot}"
    module = types.ModuleType(name)
    module.__package__ = "futodds.science"
    monkeypatch.setitem(sys.modules, name, module)
    exec(compile(source.replace(anchor, replacement, 1), markets.__file__, "exec"), module.__dict__)
    test_e08_dyadic_grid_numeric_stress_19_22()
    monkeypatch.setitem(globals(), "ScoreMatrix", module.ScoreMatrix)
    with pytest.raises(AssertionError):
        test_e08_dyadic_grid_numeric_stress_19_22()
