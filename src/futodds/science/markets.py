"""Coherent PRE-MATCH market probabilities derived from a joint score matrix.

All markets are aggregations of P(H=i, A=j). Complementary markets are
constructed so that identities hold up to numerical tolerance. This is a
proprietary FUTODDS engine, not a Futodds vendor formula.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Iterable, Literal, Mapping

import numpy as np
from numpy.typing import NDArray

from futodds.science.distributions import ModelName, score_matrix_from_lambdas
from futodds.science.scoring import fair_odds

Side = Literal["home", "away"]


class MarketError(ValueError):
    """Invalid score matrix or market request."""


def normalize_distribution(mass: np.ndarray, *, tol: float = 1e-15) -> tuple[np.ndarray, float]:
    """Clip tiny negatives, return (pmf, discarded_negative_mass)."""
    arr = np.asarray(mass, dtype=float)
    if np.any(~np.isfinite(arr) & ~np.isnan(arr)):
        raise MarketError("distribution contains non-finite values")
    discarded = float(np.abs(arr[arr < 0].sum())) if np.any(arr < 0) else 0.0
    arr = np.clip(arr, 0.0, None)
    total = float(np.nansum(arr))
    if total <= tol:
        raise MarketError("cannot normalize a distribution with non-positive mass")
    return arr / total, discarded


def conditional_probability(prob_a_and_b: float, prob_b: float, *, eps: float = 1e-15) -> float:
    """P(A|B)=P(A∩B)/P(B) for P(B)>0, else NaN.

    Candidate identity quoted in issue #4 (PB14); not a certified Futodds formula.
    """
    for name, value in ("P(A∩B)", prob_a_and_b), ("P(B)", prob_b):
        if not math.isfinite(value) or value < -1e-12:
            raise MarketError(f"{name} must be a finite number >= 0")
    if prob_b <= eps:
        return float("nan")
    if prob_a_and_b - prob_b > 1e-8:
        raise MarketError("P(A∩B) cannot exceed P(B)")
    return prob_a_and_b / prob_b


def _is_multiple(value: float, step: float, *, tol: float = 1e-9) -> bool:
    return abs(value / step - round(value / step)) <= tol


def _split_quarter_line(line: float) -> tuple[float, float] | None:
    """Return the two half-stake lines for a quarter handicap, else None."""
    if not math.isfinite(line):
        raise MarketError("handicap line must be finite")
    if not _is_multiple(line, 0.25):
        raise MarketError(f"unsupported handicap line {line}")
    # Integer and half lines (multiples of 0.5) are settled in one shot.
    if _is_multiple(line, 0.5):
        return None
    return (line - 0.25, line + 0.25)


@dataclass
class ScoreMatrix:
    """Joint score grid, conditional by default or raw with explicit tail.

    Raw grids preserve finite subprobability mass; other outcomes outside
    the grid are not silently distributed across in-grid markets.
    """

    matrix: NDArray[np.floating]
    tail_mass: float = 0.0
    model: str = "unspecified"
    renormalized: bool = True
    discarded_negative_mass: float = 0.0
    metadata: dict[str, object] = field(default_factory=dict)

    def __post_init__(self) -> None:
        mat = np.asarray(self.matrix, dtype=float)
        if mat.ndim != 2 or mat.shape[0] != mat.shape[1]:
            raise MarketError("score matrix must be a square 2-d array")
        if mat.shape[0] < 1:
            raise MarketError("score matrix is empty")
        tail = float(self.tail_mass)
        if not math.isfinite(tail) or not 0 <= tail <= 1:
            raise MarketError("tail_mass must be a finite probability")
        if not np.all(np.isfinite(mat)):
            raise MarketError("score matrix must contain finite values")
        discarded = float(-mat[mat < 0].sum())
        if discarded > 1e-12:
            raise MarketError("score matrix contains material negative mass")
        cleaned = np.maximum(mat, 0)
        covered = float(cleaned.sum())
        if not math.isfinite(covered):
            raise MarketError("score matrix total mass is not finite")
        if self.renormalized:
            if covered <= 1e-15:
                raise MarketError("cannot normalize a score matrix with non-positive mass")
            cleaned = cleaned / covered
        elif not math.isclose(covered + tail, 1.0, rel_tol=0, abs_tol=1e-10):
            raise MarketError("raw score matrix and tail must have unit mass")
        self.matrix = cleaned
        self.discarded_negative_mass = max(0.0, discarded)
        self.max_goals = int(mat.shape[0] - 1)
        self.tail_mass = tail

    @classmethod
    def from_lambdas(
        cls,
        lambda_home: float,
        lambda_away: float,
        *,
        model: ModelName = "dixon_coles",
        rho: float = 0.0,
        covariance: float = 0.0,
        max_goals: int = 10,
        renormalize: bool = True,
    ) -> "ScoreMatrix":
        matrix, tail = score_matrix_from_lambdas(
            lambda_home,
            lambda_away,
            model=model,
            rho=rho,
            covariance=covariance,
            max_goals=max_goals,
            renormalize=renormalize,
        )
        return cls(
            matrix=matrix,
            tail_mass=tail,
            model=model,
            renormalized=renormalize,
            metadata={
                "lambda_home": lambda_home,
                "lambda_away": lambda_away,
                "rho": rho,
                "covariance": covariance,
            },
        )

    @property
    def home_goals(self) -> np.ndarray:
        return np.arange(self.max_goals + 1)

    @property
    def away_goals(self) -> np.ndarray:
        return np.arange(self.max_goals + 1)

    def _prob_where(self, mask: np.ndarray) -> float:
        return float(self.matrix[mask].sum())

    def one_x_two(self) -> dict[str, float]:
        ii = self.home_goals[:, None]
        jj = self.away_goals[None, :]
        p_home = self._prob_where(ii > jj)
        p_draw = self._prob_where(ii == jj)
        p_away = self._prob_where(ii < jj)
        return {"home": p_home, "draw": p_draw, "away": p_away}

    def double_chance(self) -> dict[str, float]:
        o = self.one_x_two()
        return {
            "1X": o["home"] + o["draw"],
            "X2": o["draw"] + o["away"],
            "12": o["home"] + o["away"],
        }

    def draw_no_bet(self) -> dict[str, float]:
        o = self.one_x_two()
        denom = o["home"] + o["away"]
        if denom <= 0:
            return {"home": float("nan"), "away": float("nan"), "push": o["draw"]}
        return {
            "home": o["home"] / denom,
            "away": o["away"] / denom,
            "push": o["draw"],
        }

    def over_under(self, line: float) -> dict[str, float]:
        if not math.isfinite(line):
            raise MarketError("line must be finite")
        totals = self.home_goals[:, None] + self.away_goals[None, :]
        return {
            "line": float(line),
            "over": self._prob_where(totals > line),
            "under": self._prob_where(totals < line),
            "push": self._prob_where(totals == line),
        }

    def over_under_monotonicity(self, lines: Iterable[float]) -> bool:
        ordered = sorted(lines)
        overs = [self.over_under(line)["over"] for line in ordered]
        unders = [self.over_under(line)["under"] for line in ordered]
        overs_ok = all(overs[i] + 1e-12 >= overs[i + 1] for i in range(len(overs) - 1))
        unders_ok = all(unders[i] <= unders[i + 1] + 1e-12 for i in range(len(unders) - 1))
        return overs_ok and unders_ok

    def btts(self) -> dict[str, float]:
        ii = self.home_goals[:, None]
        jj = self.away_goals[None, :]
        both = (ii > 0) & (jj > 0)
        return {"yes": self._prob_where(both), "no": self._prob_where(~both)}

    def clean_sheet(self) -> dict[str, float]:
        # P(away scored 0), P(home scored 0)
        home_cs = float(self.matrix[:, 0].sum())
        away_cs = float(self.matrix[0, :].sum())
        return {"home": home_cs, "away": away_cs}

    def win_to_nil(self) -> dict[str, float]:
        # Home wins  n-0; away wins 0-n, n>=1
        home = float(self.matrix[1:, 0].sum())
        away = float(self.matrix[0, 1:].sum())
        return {"home": home, "away": away}

    def team_totals(self, side: Side, line: float) -> dict[str, float]:
        if side not in ("home", "away"):
            raise MarketError("side must be 'home' or 'away'")
        goals = self.home_goals if side == "home" else self.away_goals
        # marginal
        if side == "home":
            pmf = self.matrix.sum(axis=1)
        else:
            pmf = self.matrix.sum(axis=0)
        return {
            "side": side,
            "line": float(line),
            "over": float(pmf[goals > line].sum()),
            "under": float(pmf[goals < line].sum()),
            "push": float(pmf[goals == line].sum()),
        }

    def correct_score(self, home: int | None = None, away: int | None = None) -> dict[str, float]:
        if (home is None) != (away is None):
            raise MarketError("supply both scores or neither")
        if home is None and away is None:
            out = {
                f"{i}-{j}": float(self.matrix[i, j])
                for i in range(self.max_goals + 1)
                for j in range(self.max_goals + 1)
            }
            out["other"] = self.tail_mass if not self.renormalized else 0.0
            return out
        if any(isinstance(v, (bool, np.bool_)) or not isinstance(v, (int, np.integer))
               for v in (home, away)):
            raise MarketError("scores must be integers")
        if home < 0 or away < 0:
            raise MarketError("scores cannot be negative")
        if home > self.max_goals or away > self.max_goals:
            return {"probability": 0.0, "in_grid": False}
        return {"probability": float(self.matrix[home, away]), "in_grid": True}

    def goal_count_distribution(self) -> dict[int, float]:
        totals = self.home_goals[:, None] + self.away_goals[None, :]
        out: dict[int, float] = {}
        for t in range(0, 2 * self.max_goals + 1):
            out[t] = self._prob_where(totals == t)
        return out

    def goal_difference_distribution(self) -> dict[int, float]:
        diff = self.home_goals[:, None] - self.away_goals[None, :]
        out: dict[int, float] = {}
        for d in range(-self.max_goals, self.max_goals + 1):
            out[d] = self._prob_where(diff == d)
        return out

    def asian_handicap(self, line: float, *, side: Side = "home") -> dict[str, float]:
        """Asian handicap settlement probabilities from the home team's perspective line.

        ``line`` is the handicap applied to ``side`` (negative means that side
        gives goals away). Quarter lines are split evenly across the two
        neighbouring half/integer lines.
        """
        if side not in ("home", "away"):
            raise MarketError("side must be 'home' or 'away'")
        split = _split_quarter_line(line)
        if split is None:
            return self._asian_single(line, side=side)
        a, b = split
        pa = self._asian_single(a, side=side)
        pb = self._asian_single(b, side=side)
        keys = ("win", "half_win", "push", "half_loss", "loss", "expected_payoff")
        merged = {k: 0.5 * (pa[k] + pb[k]) for k in keys}
        merged.update({"line": float(line), "side": side, "split_of": [a, b]})
        return merged

    def _asian_single(self, line: float, *, side: Side) -> dict[str, float]:
        # Covered difference: for home side, margin = (H-A) + line
        # Win if margin > 0, push if 0, loss if < 0. Half lines never push.
        ii = self.home_goals[:, None]
        jj = self.away_goals[None, :]
        raw_diff = ii - jj if side == "home" else jj - ii
        margin = raw_diff + line
        # For integer/half lines, settlement is all-or-nothing / push
        win = self._prob_where(margin > 1e-12)
        loss = self._prob_where(margin < -1e-12)
        push = self._prob_where(np.abs(margin) <= 1e-12)
        # expected decimal-stake payoff: win +1, push 0, loss -1 (plus stake return
        # is not included; this is the profit on a 1-unit stake at even money,
        # used to invert a fair price with push).
        expected = win - loss
        return {
            "line": float(line),
            "side": side,
            "win": win,
            "half_win": 0.0,
            "push": push,
            "half_loss": 0.0,
            "loss": loss,
            "expected_payoff": expected,
        }

    def fair_binary_odds(self, probability: float) -> float:
        return fair_odds(probability, settlement="binary_no_push")

    def consistency_report(self, *, lines: Iterable[float] = (0.5, 1.5, 2.5, 3.5, 4.5)) -> dict[str, object]:
        o = self.one_x_two()
        dc = self.double_chance()
        btts = self.btts()
        s = float(self.matrix.sum())
        flags = {
            "non_negative": bool(np.all(self.matrix >= -1e-15)),
            "sums_to_one": abs(s - 1.0) < 1e-9,
            "one_x_two_sums_to_one": abs(o["home"] + o["draw"] + o["away"] - 1.0) < 1e-9,
            "double_chance_1X": abs(dc["1X"] - (o["home"] + o["draw"])) < 1e-12,
            "double_chance_X2": abs(dc["X2"] - (o["draw"] + o["away"])) < 1e-12,
            "double_chance_12": abs(dc["12"] - (o["home"] + o["away"])) < 1e-12,
            "btts_complements": abs(btts["yes"] + btts["no"] - 1.0) < 1e-12,
            "over_under_monotonic": self.over_under_monotonicity(lines),
        }
        if not self.renormalized:
            # Distinct audit names: raw partitions sum to covered mass, not one.
            for key in ("sums_to_one", "one_x_two_sums_to_one", "btts_complements"):
                del flags[key]
            flags.update({
                "raw_mass_and_tail_sum_to_one": math.isclose(s + self.tail_mass, 1.0, rel_tol=0, abs_tol=1e-10),
                "one_x_two_sums_to_covered": abs(sum(o.values()) - s) < 1e-9,
                "btts_sums_to_covered": abs(sum(btts.values()) - s) < 1e-9,
            })
        return {"ok": all(flags.values()), "flags": flags, "one_x_two": o, "matrix_sum": s}


def prematch_market_book(
    lambda_home: float,
    lambda_away: float,
    *,
    model: ModelName = "dixon_coles",
    rho: float = 0.0,
    covariance: float = 0.0,
    max_goals: int = 10,
    ou_lines: Iterable[float] = (0.5, 1.5, 2.5, 3.5, 4.5),
    ah_lines: Iterable[float] = (0.0, -0.25, -0.5, -0.75, -1.0, 0.25, 0.5),
) -> dict[str, object]:
    """Convenience snapshot of the core PRE-MATCH markets from λ_H, λ_A."""
    sm = ScoreMatrix.from_lambdas(
        lambda_home,
        lambda_away,
        model=model,
        rho=rho,
        covariance=covariance,
        max_goals=max_goals,
    )
    book: dict[str, object] = {
        "model": model,
        "lambda_home": lambda_home,
        "lambda_away": lambda_away,
        "tail_mass": sm.tail_mass,
        "1X2_FT": sm.one_x_two(),
        "double_chance": sm.double_chance(),
        "draw_no_bet": sm.draw_no_bet(),
        "btts": sm.btts(),
        "over_under_FT": {str(line): sm.over_under(line) for line in ou_lines},
        "team_goals": {
            "home_1.5": sm.team_totals("home", 1.5),
            "away_1.5": sm.team_totals("away", 1.5),
        },
        "asian_handicap": {str(line): sm.asian_handicap(line, side="home") for line in ah_lines},
        "correct_score_top": _top_scores(sm, n=10),
        "consistency": sm.consistency_report(lines=ou_lines),
    }
    return book


def _top_scores(sm: ScoreMatrix, n: int) -> list[dict[str, object]]:
    flat = [
        {"score": f"{i}-{j}", "probability": float(sm.matrix[i, j])}
        for i in range(sm.max_goals + 1)
        for j in range(sm.max_goals + 1)
    ]
    flat.sort(key=lambda row: row["probability"], reverse=True)
    return flat[:n]
