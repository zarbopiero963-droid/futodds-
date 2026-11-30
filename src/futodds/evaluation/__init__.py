"""Shared evaluation utilities (scoring rules, block bootstrap, market encodings)."""

from futodds.evaluation.scoring import (
    BINARY_MARKET_ENCODINGS,
    MARKET_ENCODINGS,
    ScoringError,
    as_probability_vector,
    brier_score_multiclass,
    expected_calibration_error,
    log_loss_multiclass,
    mean_brier,
    mean_log_loss,
    monthly_log_loss,
    reliability_bins,
    score_records,
)
from futodds.evaluation.bootstrap import block_bootstrap_ci, block_bootstrap_delta_ci

__all__ = [
    "BINARY_MARKET_ENCODINGS",
    "MARKET_ENCODINGS",
    "ScoringError",
    "as_probability_vector",
    "block_bootstrap_ci",
    "block_bootstrap_delta_ci",
    "brier_score_multiclass",
    "expected_calibration_error",
    "log_loss_multiclass",
    "mean_brier",
    "mean_log_loss",
    "monthly_log_loss",
    "reliability_bins",
    "score_records",
]
