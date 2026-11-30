"""PRE-MATCH engine facade.

Wraps the scientific library behind a stable, versioned call surface.
Outputs are technical forecasts, not scientifically validated predictions
and not a signal to stake real money.
"""

from __future__ import annotations

from typing import Iterable

from futodds.science.distributions import ModelName
from futodds.science.markets import ScoreMatrix, prematch_market_book
from futodds.science.ratings import expected_goals, fit_attack_defence


ENGINE_VERSION = "0.1.0"
STATUS = {
    "implementation": "IMPLEMENTED",
    "training": "NOT_TRAINED",
    "validation": "NOT_VALIDATED",
    "money": "NO_REAL_MONEY",
}


def forecast_from_lambdas(
    lambda_home: float,
    lambda_away: float,
    **kwargs,
) -> dict:
    book = prematch_market_book(lambda_home, lambda_away, **kwargs)
    book["engine_version"] = ENGINE_VERSION
    book["status"] = STATUS
    return book


def forecast_from_strengths(
    attack_home: float,
    defence_away: float,
    attack_away: float,
    defence_home: float,
    home_advantage: float,
    **kwargs,
) -> dict:
    lam_h, lam_a = expected_goals(
        attack_home, defence_away, attack_away, defence_home, home_advantage
    )
    return forecast_from_lambdas(lam_h, lam_a, **kwargs)


def score_matrix_from_lambdas(
    lambda_home: float,
    lambda_away: float,
    *,
    model: ModelName = "dixon_coles",
    **kwargs,
) -> ScoreMatrix:
    return ScoreMatrix.from_lambdas(lambda_home, lambda_away, model=model, **kwargs)


__all__ = [
    "ENGINE_VERSION",
    "STATUS",
    "forecast_from_lambdas",
    "forecast_from_strengths",
    "score_matrix_from_lambdas",
    "fit_attack_defence",
]
