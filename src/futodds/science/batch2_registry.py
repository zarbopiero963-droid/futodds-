"""Authoritative PL-15 slot registry.

Every newly implemented slot has a *unique* ``implementation_symbol``.
Certification states are stored as independent flags and must never be
conflated: IMPLEMENTED is not HARD_TESTED, HARD_TESTED is not
REAL_DATA_TESTED, and none of those is SCIENTIFICALLY_VALIDATED,
TRAINED, CALIBRATED, or INTEGRATION_TESTED.
"""

from __future__ import annotations

from typing import Any

UNRESOLVED_SLOT_IDS: frozenset[str] = frozenset(
    {
        "108", "110", "111", "112", "114", "116",
        *[str(i) for i in range(128, 139)],
        *[str(i) for i in range(145, 151)],
        "176", "192", "193",
        *[str(i) for i in range(233, 251)],
    }
)

# Existing IMPLEMENTED slots that share a Python symbol (audit only; not modified).
# See docs/pl15_catalog_delta.json for the full existing-overlap table.

# Catalogued names that already have an implementation under another slot ID
# and are therefore NOT claimed as new PL-15 implementations:
#   204 Clean Sheet Engine      -> already PB11 (ScoreMatrix.clean_sheet)
#   205 Win to Nil Engine       -> already ScoreMatrix.win_to_nil (unmapped)
#   209 Goal Probability Engine -> already PB01 / slot 28
#   213 Conditional Probability Engine -> already PB14
#   260 Portfolio Standard Deviation   -> would be sqrt(slot 259); skipped

SKIPPED_AS_EXISTING_OR_ALIAS = {
    "204": "Already implemented as PB11 (ScoreMatrix.clean_sheet). Not double-counted.",
    "205": "Existing ScoreMatrix.win_to_nil would be a shared-symbol alias. Not claimed.",
    "209": "Already implemented as PB01 / slot 28 (goal_probability_engine). Not double-counted.",
    "213": "Already implemented as PB14 (conditional_probability). Not double-counted.",
    "260": "Would be sqrt(portfolio_variance) (slot 259). Not claimed.",
}

SLOTS: list[dict[str, Any]] = [
  {
    "slot_id": "7",
    "name": "Zero-Inflated Negative Binomial",
    "implementation_module": "futodds.science.count_models",
    "implementation_symbol": "zero_inflated_negative_binomial_pmf",
    "formula": "P(0)=\u03c0+(1-\u03c0)NB(0;\u03bc,\u03b1); P(k)=(1-\u03c0)NB(k;\u03bc,\u03b1); Var_NB=\u03bc+\u03b1\u03bc\u00b2.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "PMF in [0,1]; \u03c0=0 recovers NB; \u03b1=0 recovers ZIP; sums to ~1 over a long grid.",
    "family": "MATH_CALCULATION",
    "category": "Modelli matematici dei gol",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "k",
      "mu",
      "alpha",
      "pi"
    ],
    "outputs": [
      "PMF"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "9",
    "name": "xG Goal Model",
    "implementation_module": "futodds.science.count_models",
    "implementation_symbol": "xg_goal_model",
    "formula": "Independent Poisson with \u03bb_side = pre-match xG_side.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "E[home goals]=xG_home; raising xG_home raises P(home win) and leaves the away marginal unchanged.",
    "family": "MATH_CALCULATION",
    "category": "Modelli matematici dei gol",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "xg_home",
      "xg_away"
    ],
    "outputs": [
      "score_matrix",
      "PMFs"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "10",
    "name": "xGA Model",
    "implementation_module": "futodds.science.count_models",
    "implementation_symbol": "xga_model",
    "formula": "Poisson concession model P(home CS)=e^{-xGA_home}.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Increasing xGA_home strictly decreases P(home CS); distinct from slot 9 scoring PMFs.",
    "family": "MATH_CALCULATION",
    "category": "Modelli matematici dei gol",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "xga_home",
      "xga_away"
    ],
    "outputs": [
      "conceded PMFs",
      "CS probs"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "24",
    "name": "Remaining Goals Distribution",
    "implementation_module": "futodds.science.count_models",
    "implementation_symbol": "remaining_goals_pmf",
    "formula": "Poisson(k | \u03bb_FT * minutes_remaining / T).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Full horizon recovers Poisson(\u03bb_FT); 0 minutes puts mass 1 at 0.",
    "family": "MATH_CALCULATION",
    "category": "Modelli matematici dei gol",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "k",
      "full_time_lambda",
      "minutes_remaining"
    ],
    "outputs": [
      "PMF"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "27",
    "name": "Second-Half Goal Model",
    "implementation_module": "futodds.science.timing",
    "implementation_symbol": "second_half_goal_model",
    "formula": "2H Poisson PMFs and 1X2 with \u03bb_2H=(1-ht_share)\u03bb_FT.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "2H 1X2 is a simplex; ht_share outside (0,1) raises.",
    "family": "MATH_CALCULATION",
    "category": "Primo tempo, secondo tempo e timing",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambda_home",
      "lambda_away",
      "ht_share"
    ],
    "outputs": [
      "PMFs",
      "one_x_two"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "29",
    "name": "HT Score Matrix",
    "implementation_module": "futodds.science.timing",
    "implementation_symbol": "ht_score_matrix",
    "formula": "Independent Poisson HT joint with \u03bb_HT=ht_share \u03bb_FT.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Simplex matrix; home/away swap transposes the matrix.",
    "family": "MATH_CALCULATION",
    "category": "Primo tempo, secondo tempo e timing",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambda_home",
      "lambda_away"
    ],
    "outputs": [
      "ScoreMatrix"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "30",
    "name": "2H Score Matrix",
    "implementation_module": "futodds.science.timing",
    "implementation_symbol": "second_half_score_matrix",
    "formula": "Independent Poisson 2H joint with \u03bb_2H=(1-ht_share)\u03bb_FT.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Distinct object from slot 27. Simplex; swap symmetry.",
    "family": "MATH_CALCULATION",
    "category": "Primo tempo, secondo tempo e timing",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambda_home",
      "lambda_away"
    ],
    "outputs": [
      "ScoreMatrix"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "32",
    "name": "HT/FT Joint Model",
    "implementation_module": "futodds.science.timing",
    "implementation_symbol": "ht_ft_joint_matrix",
    "formula": "P(HT=h,FT=f)=P(HT=h)P(2H=f-h) for f>=h.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Mass for f<h is 0; summing over HT recovers a truncated FT marginal.",
    "family": "MATH_CALCULATION",
    "category": "Primo tempo, secondo tempo e timing",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambda_home",
      "lambda_away"
    ],
    "outputs": [
      "joint matrices"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "33",
    "name": "HT\u2192FT Transition Model",
    "implementation_module": "futodds.science.timing",
    "implementation_symbol": "ht_to_ft_transition",
    "formula": "FT | HT is the 2H Poisson matrix shifted by the HT score.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "P(FT_h < HT_h)=0; HT 0-0 \u21d2 FT 1X2 equals 2H 1X2.",
    "family": "MATH_CALCULATION",
    "category": "Primo tempo, secondo tempo e timing",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "ht_home",
      "ht_away",
      "lambdas"
    ],
    "outputs": [
      "ScoreMatrix"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "34",
    "name": "Period Goal Ratio Model",
    "implementation_module": "futodds.science.timing",
    "implementation_symbol": "period_goal_ratio_model",
    "formula": "Smoothed HT share (\u03a3HT + k\u03c0)/(\u03a3HT+\u03a32H+k).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Zero counts recover the prior; more HT goals strictly raise the HT share; output in (0,1).",
    "family": "MATH_CALCULATION",
    "category": "Primo tempo, secondo tempo e timing",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "ht_goals",
      "second_half_goals"
    ],
    "outputs": [
      "ht_share"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "35",
    "name": "Goal Timing Model",
    "implementation_module": "futodds.science.timing",
    "implementation_symbol": "goal_timing_model",
    "formula": "Competing Poisson first-goal probabilities at minute t.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "t=0 \u21d2 first-goal probs 0; home+away+scoreless=1; higher \u03bb_H raises P(home first).",
    "family": "MATH_CALCULATION",
    "category": "Primo tempo, secondo tempo e timing",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambdas",
      "minutes"
    ],
    "outputs": [
      "timing probabilities"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "41",
    "name": "State-Space Team Strength",
    "implementation_module": "futodds.science.strength_models",
    "implementation_symbol": "state_space_team_strength",
    "formula": "2-state local linear trend Kalman (level+slope).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Linear series recovered with matching slope sign; NaNs skip update; variances finite and >=0.",
    "family": "MATH_CALCULATION",
    "category": "Forza delle squadre, Elo e forma",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "observations"
    ],
    "outputs": [
      "level",
      "slope"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "42",
    "name": "Kalman Filter Team Strength",
    "implementation_module": "futodds.science.strength_models",
    "implementation_symbol": "kalman_filter_team_strength",
    "formula": "Scalar local-level Kalman filter (1 state, no slope).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Distinct from slot 41. Constant observations converge toward that constant; variances >0.",
    "family": "MATH_CALCULATION",
    "category": "Forza delle squadre, Elo e forma",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "observations"
    ],
    "outputs": [
      "filtered_mean",
      "variance"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "46",
    "name": "Plackett-Luce Ranking",
    "implementation_module": "futodds.science.strength_models",
    "implementation_symbol": "plackett_luce_pairwise_probs",
    "formula": "P(i beats j)=\u03bb_i/(\u03bb_i+\u03bb_j), \u03bb>0.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "P(i>j)+P(j>i)=1; equal \u03bb \u21d2 0.5; \u03bb<=0 raises.",
    "family": "MATH_CALCULATION",
    "category": "Forza delle squadre, Elo e forma",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "strengths"
    ],
    "outputs": [
      "pairwise matrix"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "47",
    "name": "Ordinal Ranking Model",
    "implementation_module": "futodds.science.strength_models",
    "implementation_symbol": "ordinal_thurstone_probs",
    "formula": "P(i>j)=\u03a6((s_i-s_j)/(\u03c3\u221a2)).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "P(i>j)+P(j>i)=1; equal ratings \u21d2 0.5; larger \u03c3 shrinks |P-0.5|.",
    "family": "MATH_CALCULATION",
    "category": "Forza delle squadre, Elo e forma",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "ratings",
      "scale"
    ],
    "outputs": [
      "pairwise matrix"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "57",
    "name": "H2H Model",
    "implementation_module": "futodds.science.strength_models",
    "implementation_symbol": "h2h_model",
    "formula": "Dirichlet-smoothed 1X2 (counts+prior)/(n+3 prior).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Zero counts + prior=1 recover uniform; output is a simplex.",
    "family": "MATH_CALCULATION",
    "category": "Forza delle squadre, Elo e forma",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "wins",
      "draws",
      "losses",
      "prior"
    ],
    "outputs": [
      "1X2"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "58",
    "name": "Weighted H2H",
    "implementation_module": "futodds.science.strength_models",
    "implementation_symbol": "weighted_h2h",
    "formula": "Time-decayed Dirichlet H2H; negative ages forbidden.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Empty history recovers the prior; a more recent win outweighs an older identical win.",
    "family": "MATH_CALCULATION",
    "category": "Forza delle squadre, Elo e forma",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "outcomes",
      "ages",
      "half_life"
    ],
    "outputs": [
      "1X2"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "59",
    "name": "Goal Momentum",
    "implementation_module": "futodds.science.strength_models",
    "implementation_symbol": "goal_momentum",
    "formula": "EWMA of historical goals-for, \u03b1=2/(span+1).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Constant series equals that constant; negative goals raise; all-NaN \u2192 NaN.",
    "family": "MATH_CALCULATION",
    "category": "Forza delle squadre, Elo e forma",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "goals",
      "span"
    ],
    "outputs": [
      "EWMA"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "60",
    "name": "Momentum Model",
    "implementation_module": "futodds.science.strength_models",
    "implementation_symbol": "momentum_model",
    "formula": "EWMA of historical points/results (distinct domain from slot 59).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Constant series equals that constant.",
    "family": "MATH_CALCULATION",
    "category": "Forza delle squadre, Elo e forma",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "results",
      "span"
    ],
    "outputs": [
      "EWMA"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "62",
    "name": "Luck Index",
    "implementation_module": "futodds.science.strength_models",
    "implementation_symbol": "luck_index",
    "formula": "(actual-xPTS)/sqrt(n Var(points)).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Same sign as slot 64; doubling n with proportional totals shrinks |luck| by \u221a2.",
    "family": "MATH_CALCULATION",
    "category": "Forza delle squadre, Elo e forma",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "actual",
      "expected",
      "n_matches"
    ],
    "outputs": [
      "standardised luck"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "64",
    "name": "Actual Points vs xPTS Gap",
    "implementation_module": "futodds.science.strength_models",
    "implementation_symbol": "actual_points_vs_xpts_gap",
    "formula": "Raw gap actual - expected.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "gap(5,5)=0; linear; non-finite \u2192 NaN.",
    "family": "MATH_CALCULATION",
    "category": "Forza delle squadre, Elo e forma",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "actual_points",
      "expected_points"
    ],
    "outputs": [
      "raw gap"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "67",
    "name": "Dynamic Bayesian Model",
    "implementation_module": "futodds.science.survival",
    "implementation_symbol": "dynamic_bayesian_update",
    "formula": "Sequential Gamma-Poisson: \u03b1_t=\u03b1_{t-1}+y_t, \u03b2_t=\u03b2_{t-1}+e_t.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Final mean equals (\u03b10+\u03a3y)/(\u03b20+\u03a3e); NaN matches skipped; means stay >0 for a positive prior.",
    "family": "MATH_CALCULATION",
    "category": "Modelli bayesiani e previsione temporale",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "goals",
      "exposures",
      "prior"
    ],
    "outputs": [
      "posterior path"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "70",
    "name": "Market-Aware Bayesian Update",
    "implementation_module": "futodds.science.survival",
    "implementation_symbol": "market_aware_bayesian_update",
    "formula": "posterior \u221d prior^{1/(1+\u03ba)} * market^{\u03ba/(1+\u03ba)} (logarithmic opinion pool), then renormalise.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "\u03ba=0 recovers the prior; identical prior and market is a fixed point; output is a simplex.",
    "family": "MATH_CALCULATION",
    "category": "Modelli bayesiani e previsione temporale",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "prior",
      "market",
      "market_strength"
    ],
    "outputs": [
      "posterior simplex"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "74",
    "name": "Hazard Model",
    "implementation_module": "futodds.science.survival",
    "implementation_symbol": "exponential_hazard_model",
    "formula": "Exponential h=\u03bb, S=e^{-\u03bbt}, H=\u03bbt, F=1-S.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Matches scipy.stats.expon; S(0)=1; S decreasing; h constant = \u03bb.",
    "family": "MATH_CALCULATION",
    "category": "Modelli bayesiani e previsione temporale",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "time",
      "rate"
    ],
    "outputs": [
      "hazard",
      "survival",
      "cdf"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "75",
    "name": "Weibull Hazard Model",
    "implementation_module": "futodds.science.survival",
    "implementation_symbol": "weibull_hazard_model",
    "formula": "h=(k/\u03bb)(t/\u03bb)^{k-1}, S=exp(-(t/\u03bb)^k).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Matches scipy.stats.weibull_min; k=1 reduces to exponential; S(0)=1.",
    "family": "MATH_CALCULATION",
    "category": "Modelli bayesiani e previsione temporale",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "time",
      "shape",
      "scale"
    ],
    "outputs": [
      "hazard",
      "survival",
      "cdf"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "76",
    "name": "Survival Analysis",
    "implementation_module": "futodds.science.survival",
    "implementation_symbol": "survival_analysis",
    "formula": "Curves plus median/mean lifetime for a named family.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Exponential median=ln2/\u03bb; Weibull median=\u03bb(ln2)^{1/k}; distinct from raw curves in 74/75.",
    "family": "MATH_CALCULATION",
    "category": "Modelli bayesiani e previsione temporale",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "time",
      "family",
      "parameters"
    ],
    "outputs": [
      "median_lifetime",
      "curves"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "77",
    "name": "Competing-Risks Hazard",
    "implementation_module": "futodds.science.survival",
    "implementation_symbol": "competing_risks_cif",
    "formula": "CIF_j=(\u03bb_j/\u039b)(1-e^{-\u039bt}) for constant cause-specific hazards.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "\u03a3 CIF_j = event CDF; CIF increasing; all-zero rates \u21d2 CIF=0.",
    "family": "MATH_CALCULATION",
    "category": "Modelli bayesiani e previsione temporale",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "time",
      "rates"
    ],
    "outputs": [
      "cif",
      "survival"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "107",
    "name": "Rest Engine",
    "implementation_module": "futodds.science.schedule",
    "implementation_symbol": "rest_engine",
    "formula": "Rest days plus concave effect 1-e^{-d/s} minus long-layoff penalty; advantage=effect_H-effect_A.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Equal rest \u21d2 advantage 0; more rest below the optimum raises the effect; negative days raise.",
    "family": "MATH_CALCULATION",
    "category": "Calendario, giocatori e arbitri",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "rest_days_home",
      "rest_days_away"
    ],
    "outputs": [
      "rest_advantage",
      "effects"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "109",
    "name": "Fixture Congestion Model",
    "implementation_module": "futodds.science.schedule",
    "implementation_symbol": "fixture_congestion_model",
    "formula": "Count of prior matches with age<=window; score=n/(window/3.5).",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Empty history \u21d2 0; age=window included; age>window excluded; negative ages raise.",
    "family": "MATH_CALCULATION",
    "category": "Calendario, giocatori e arbitri",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "match_ages_days",
      "window_days"
    ],
    "outputs": [
      "n_in_window",
      "congestion_score"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "113",
    "name": "Schedule Strength Model",
    "implementation_module": "futodds.science.schedule",
    "implementation_symbol": "schedule_strength_model",
    "formula": "Weighted mean of opponent strengths.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Uniform weights recover the arithmetic mean; empty/all-NaN \u21d2 NaN; negative weights raise.",
    "family": "MATH_CALCULATION",
    "category": "Calendario, giocatori e arbitri",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "opponent_strengths",
      "weights"
    ],
    "outputs": [
      "schedule_strength"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "115",
    "name": "Standings Engine",
    "implementation_module": "futodds.science.schedule",
    "implementation_symbol": "standings_engine",
    "formula": "League table from (home,away,hg,ag): 3/1/0 points, GD, positional sort.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "A 2-1 result awards 3/0 and +1/-1 GD; draws award 1 each; every team appears once.",
    "family": "MATH_CALCULATION",
    "category": "Calendario, giocatori e arbitri",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "results"
    ],
    "outputs": [
      "ordered table"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "139",
    "name": "Referee Model",
    "implementation_module": "futodds.science.schedule",
    "implementation_symbol": "referee_match_adjustment",
    "formula": "Shrunk referee rate (n r + k \u03bc)/(n+k); adjustment=posterior-league.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "n=0 recovers the league rate; large n recovers the raw referee rate; distinct from 140-144.",
    "family": "MATH_CALCULATION",
    "category": "Calendario, giocatori e arbitri",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "referee_rate",
      "league_rate",
      "n",
      "k"
    ],
    "outputs": [
      "posterior_rate",
      "adjustment"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "140",
    "name": "Referee Strictness",
    "implementation_module": "futodds.science.schedule",
    "implementation_symbol": "referee_strictness",
    "formula": "referee_cards_per_match / league_cards_per_match.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Equal rates \u21d2 1; league rate <=0 raises; output >=0.",
    "family": "MATH_CALCULATION",
    "category": "Calendario, giocatori e arbitri",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "referee_cards",
      "league_cards"
    ],
    "outputs": [
      "strictness ratio"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "141",
    "name": "Referee Home Bias",
    "implementation_module": "futodds.science.schedule",
    "implementation_symbol": "referee_home_bias",
    "formula": "referee home-win rate \u2212 league home-win rate.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Equal rates \u21d2 0; inputs must be in [0,1]; can be negative.",
    "family": "MATH_CALCULATION",
    "category": "Calendario, giocatori e arbitri",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "ref_home_win_rate",
      "league_home_win_rate"
    ],
    "outputs": [
      "signed bias"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "142",
    "name": "Referee Card Rate Model",
    "implementation_module": "futodds.science.schedule",
    "implementation_symbol": "referee_card_rate_model",
    "formula": "Poisson PMF of total cards and P(over 3.5).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "PMF is a (truncated) Poisson; \u03bb=0 puts mass 1 at 0; P(over 3.5) increases with \u03bb.",
    "family": "MATH_CALCULATION",
    "category": "Calendario, giocatori e arbitri",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "expected_cards"
    ],
    "outputs": [
      "pmf",
      "p_over_3_5"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "143",
    "name": "Referee Penalty Model",
    "implementation_module": "futodds.science.schedule",
    "implementation_symbol": "referee_penalty_model",
    "formula": "Poisson PMF of penalties; P(at least one)=1-e^{-\u03bb}.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "\u03bb=0 \u21d2 P(at least one)=0; increasing \u03bb raises that probability.",
    "family": "MATH_CALCULATION",
    "category": "Calendario, giocatori e arbitri",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "expected_penalties"
    ],
    "outputs": [
      "pmf",
      "p_at_least_one"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "144",
    "name": "Match Aggression Model",
    "implementation_module": "futodds.science.schedule",
    "implementation_symbol": "match_aggression_model",
    "formula": "E[fouls]=(home_rate+away_rate)*referee_strictness_factor.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "factor=1 recovers the sum of rates; factor=0 yields 0; negative rates raise.",
    "family": "MATH_CALCULATION",
    "category": "Calendario, giocatori e arbitri",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "foul rates",
      "strictness_factor"
    ],
    "outputs": [
      "expected_fouls"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "167",
    "name": "Weighted Ensemble",
    "implementation_module": "futodds.science.ensemble",
    "implementation_symbol": "ensemble_inverse_error_weights",
    "formula": "w_i \u221d 1/\u2113_i from validation losses, then linear pool.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Equal losses recover the uniform average; half the loss \u21d2 twice the weight (two models).",
    "family": "MATH_CALCULATION",
    "category": "Ensemble, Monte Carlo e copule",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "members",
      "losses"
    ],
    "outputs": [
      "weights",
      "pooled"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "168",
    "name": "Simple Probability Average",
    "implementation_module": "futodds.science.ensemble",
    "implementation_symbol": "simple_probability_average",
    "formula": "Uniform linear opinion pool, then renormalise.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Output is a simplex; two identical members recover that member.",
    "family": "MATH_CALCULATION",
    "category": "Ensemble, Monte Carlo e copule",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "members"
    ],
    "outputs": [
      "pooled simplex"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "169",
    "name": "Linear Probability Pool",
    "implementation_module": "futodds.science.ensemble",
    "implementation_symbol": "linear_probability_pool",
    "formula": "\u03a3 w_i p_i with user-supplied weights (renormalised).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Distinct from 167 (weights estimated) and 168 (uniform). Output is a simplex; one-hot weights recover that member.",
    "family": "MATH_CALCULATION",
    "category": "Ensemble, Monte Carlo e copule",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "members",
      "weights"
    ],
    "outputs": [
      "pooled simplex"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "170",
    "name": "Logarithmic Probability Pool",
    "implementation_module": "futodds.science.ensemble",
    "implementation_symbol": "logarithmic_probability_pool",
    "formula": "normalise(\u03a0 p_i^{w_i}).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Output is a simplex; a zero (clipped) component stays near-zero; equal weights and equal members recover the member.",
    "family": "MATH_CALCULATION",
    "category": "Ensemble, Monte Carlo e copule",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "members",
      "weights"
    ],
    "outputs": [
      "pooled simplex"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "173",
    "name": "Distributional Ensemble",
    "implementation_module": "futodds.science.ensemble",
    "implementation_symbol": "distributional_ensemble",
    "formula": "Linear pool of joint score matrices (not 1-d vectors).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Each input is renormalised; output is a simplex matrix; uniform weights recover the mean matrix.",
    "family": "MATH_CALCULATION",
    "category": "Ensemble, Monte Carlo e copule",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "matrices",
      "weights"
    ],
    "outputs": [
      "pooled score matrix"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "174",
    "name": "Dynamic Ensemble Weights",
    "implementation_module": "futodds.science.ensemble",
    "implementation_symbol": "dynamic_ensemble_weights",
    "formula": "Time-decayed inverse-error weights, half-life on the step clock.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Distinct from 167 (no decay). More recent losses weigh more; equal constant losses recover uniform weights.",
    "family": "MATH_CALCULATION",
    "category": "Ensemble, Monte Carlo e copule",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "losses_over_time",
      "half_life"
    ],
    "outputs": [
      "weights"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "177",
    "name": "Performance-Weighted Ensemble",
    "implementation_module": "futodds.science.ensemble",
    "implementation_symbol": "performance_boltzmann_ensemble",
    "formula": "w_i = softmax(-\u2113_i / T), then linear pool.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "T\u2192\u221e approaches uniform; T\u21920 concentrates on the unique lowest-loss model; distinct from inverse-error (167).",
    "family": "MATH_CALCULATION",
    "category": "Ensemble, Monte Carlo e copule",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "members",
      "losses",
      "temperature"
    ],
    "outputs": [
      "weights",
      "pooled"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "181",
    "name": "Monte Carlo Simulation",
    "implementation_module": "futodds.science.simulation",
    "implementation_symbol": "monte_carlo_poisson_matches",
    "formula": "IID independent Poisson match simulation, fixed seed.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "1X2 is a simplex; mean goals close to \u03bb for large n; seed reproducibility.",
    "family": "MATH_CALCULATION",
    "category": "Ensemble, Monte Carlo e copule",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambdas",
      "n_sims",
      "seed"
    ],
    "outputs": [
      "1X2 and totals estimates"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "184",
    "name": "Antithetic Variates",
    "implementation_module": "futodds.science.simulation",
    "implementation_symbol": "antithetic_monte_carlo",
    "formula": "Antithetic inverse-CDF Poisson pairs (U, 1-U).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Unbiased 1X2 (simplex); distinct sampling scheme from 181; seed reproducibility.",
    "family": "MATH_CALCULATION",
    "category": "Ensemble, Monte Carlo e copule",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambdas",
      "n_pairs",
      "seed"
    ],
    "outputs": [
      "1X2 estimates"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "185",
    "name": "Bivariate Poisson Monte Carlo",
    "implementation_module": "futodds.science.simulation",
    "implementation_symbol": "bivariate_poisson_monte_carlo",
    "formula": "Common-shock H=X+Z, A=Y+Z, Z~Pois(c), 0\u2264c\u2264min(\u03bbH,\u03bbA).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "c=0 matches the independent case in expectation; c>0 raises P(draw) vs independence; c>min(\u03bb) raises.",
    "family": "MATH_CALCULATION",
    "category": "Ensemble, Monte Carlo e copule",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambdas",
      "covariance",
      "n_sims"
    ],
    "outputs": [
      "1X2 estimates"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "187",
    "name": "Copula Model",
    "implementation_module": "futodds.science.copulas",
    "implementation_symbol": "copula_score_model",
    "formula": "Joint score PMF via discrete inversion of C(F_H, F_A) with Poisson margins.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Output is a simplex; Gaussian \u03c1=0 recovers (truncated) independence; distinct from CDF slots 188-190.",
    "family": "MATH_CALCULATION",
    "category": "Ensemble, Monte Carlo e copule",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambdas",
      "family",
      "parameter"
    ],
    "outputs": [
      "score PMF"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "188",
    "name": "Gaussian Copula",
    "implementation_module": "futodds.science.copulas",
    "implementation_symbol": "gaussian_copula_cdf",
    "formula": "C=\u03a6_\u03c1(\u03a6^{-1}(u),\u03a6^{-1}(v)), \u03c1\u2208(-1,1).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "C(u,1)=u; C(u,0)=0; C(u,u) increases with \u03c1; bounds in [0,1].",
    "family": "MATH_CALCULATION",
    "category": "Ensemble, Monte Carlo e copule",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "u",
      "v",
      "rho"
    ],
    "outputs": [
      "CDF"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "189",
    "name": "Clayton Copula",
    "implementation_module": "futodds.science.copulas",
    "implementation_symbol": "clayton_copula_cdf",
    "formula": "C=(u^{-\u03b8}+v^{-\u03b8}-1)^{-1/\u03b8}, \u03b8>0.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "C(u,1)=u; C(u,0)=0; output in [0,1].",
    "family": "MATH_CALCULATION",
    "category": "Ensemble, Monte Carlo e copule",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "u",
      "v",
      "theta"
    ],
    "outputs": [
      "CDF"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "190",
    "name": "Gumbel Copula",
    "implementation_module": "futodds.science.copulas",
    "implementation_symbol": "gumbel_copula_cdf",
    "formula": "C=exp(-[(-log u)^\u03b8+(-log v)^\u03b8]^{1/\u03b8}), \u03b8\u22651.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "\u03b8=1 recovers independence C=uv; C(u,1)=u; output in [0,1].",
    "family": "MATH_CALCULATION",
    "category": "Ensemble, Monte Carlo e copule",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "u",
      "v",
      "theta"
    ],
    "outputs": [
      "CDF"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "191",
    "name": "Tail Dependence Model",
    "implementation_module": "futodds.science.copulas",
    "implementation_symbol": "tail_dependence_coefficients",
    "formula": "Gaussian \u03bbL=\u03bbU=0; Clayton \u03bbL=2^{-1/\u03b8}, \u03bbU=0; Gumbel \u03bbL=0, \u03bbU=2-2^{1/\u03b8}.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Coefficients in [0,1]; Clayton \u03bbL decreases with \u03b8? wait 2^{-1/\u03b8} increases with \u03b8; Gumbel \u03bbU increases with \u03b8.",
    "family": "MATH_CALCULATION",
    "category": "Ensemble, Monte Carlo e copule",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "family",
      "parameter"
    ],
    "outputs": [
      "lambda_lower",
      "lambda_upper"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "195",
    "name": "1X2 HT Engine",
    "implementation_module": "futodds.science.markets_extended",
    "implementation_symbol": "one_x_two_ht",
    "formula": "HT 1X2 from the HT independent-Poisson score matrix.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Output is a simplex; swap home/away swaps H/A; higher \u03bb_H raises P(HT home).",
    "family": "MATH_CALCULATION",
    "category": "Probabilit\u00e0 dei mercati calcistici",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambdas",
      "ht_share"
    ],
    "outputs": [
      "HT 1X2"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "197",
    "name": "Asian Totals Engine",
    "implementation_module": "futodds.science.markets_extended",
    "implementation_symbol": "asian_totals",
    "formula": "O/U settlement on total goals, including quarter-line half-stake splits.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Over is decreasing in the line; quarter line equals the average of the two neighbouring half lines; probabilities in [0,1].",
    "family": "MATH_CALCULATION",
    "category": "Probabilit\u00e0 dei mercati calcistici",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambdas",
      "line"
    ],
    "outputs": [
      "over",
      "under",
      "push"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "203",
    "name": "Winning Margin Engine",
    "implementation_module": "futodds.science.markets_extended",
    "implementation_symbol": "winning_margin",
    "formula": "P(GD=k) bucketed as home/away by 1..m-1 and m+.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Buckets plus draw form a simplex; swapping sides swaps home/away buckets.",
    "family": "MATH_CALCULATION",
    "category": "Probabilit\u00e0 dei mercati calcistici",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambdas",
      "max_margin"
    ],
    "outputs": [
      "margin buckets"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "206",
    "name": "Team to Score Engine",
    "implementation_module": "futodds.science.markets_extended",
    "implementation_symbol": "team_to_score",
    "formula": "P(side scores \u2265 k) for k\u22651 (k=0 rejected so it cannot collapse to a clean sheet).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "k=1 equals 1-e^{-\u03bb}; increasing k strictly decreases the probability.",
    "family": "MATH_CALCULATION",
    "category": "Probabilit\u00e0 dei mercati calcistici",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambdas",
      "min_goals"
    ],
    "outputs": [
      "p_home",
      "p_away",
      "p_both"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "208",
    "name": "HT/FT Engine",
    "implementation_module": "futodds.science.markets_extended",
    "implementation_symbol": "ht_ft_engine",
    "formula": "9-way HH,HD,HA,DH,DD,DA,AH,AD,AA from HT matrix \u00d7 2H transition.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Nine probabilities form a simplex; HH+HD+HA equals P(HT home).",
    "family": "MATH_CALCULATION",
    "category": "Probabilit\u00e0 dei mercati calcistici",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambdas",
      "ht_share"
    ],
    "outputs": [
      "9-way book"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "214",
    "name": "P(Over 2.5 dato HT 0-0)",
    "implementation_module": "futodds.science.markets_extended",
    "implementation_symbol": "p_over25_given_ht_00",
    "formula": "P(FT over 2.5 | HT 0-0)=P(2H total>2.5).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Probability in [0,1]; higher 2H rates raise the over probability.",
    "family": "MATH_CALCULATION",
    "category": "Probabilit\u00e0 dei mercati calcistici",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambdas"
    ],
    "outputs": [
      "conditional over/under"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "215",
    "name": "P(BTTS dato primo gol casa)",
    "implementation_module": "futodds.science.markets_extended",
    "implementation_symbol": "p_btts_given_first_goal_home",
    "formula": "Integral of 1-exp(-\u03bb_A(1-t)) over the first-goal time law.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "\u03bb_A=0 \u21d2 0; \u03bb_A large \u21d2 near 1; output in [0,1].",
    "family": "MATH_CALCULATION",
    "category": "Probabilit\u00e0 dei mercati calcistici",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambdas"
    ],
    "outputs": [
      "conditional BTTS"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "216",
    "name": "P(Home Win dato espulsione ospite)",
    "implementation_module": "futodds.science.markets_extended",
    "implementation_symbol": "p_home_win_given_away_red",
    "formula": "PRE-MATCH counterfactual: \u03bb_H*=\u03bb_H\u00b7defence_factor, \u03bb_A*=\u03bb_A\u00b7attack_factor, then 1X2.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Output 1X2 is a simplex; default factors raise P(home) vs the unadjusted book; factors must be >0.",
    "family": "MATH_CALCULATION",
    "category": "Probabilit\u00e0 dei mercati calcistici",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "lambdas",
      "factors"
    ],
    "outputs": [
      "counterfactual 1X2"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "221",
    "name": "Synthetic Odds Generator",
    "implementation_module": "futodds.science.odds_value",
    "implementation_symbol": "synthetic_odds_from_probs",
    "formula": "Fair decimal odds = 1/p, clipped at max_odds.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "p=0.5 \u21d2 2; probs must be a simplex; output >=1.",
    "family": "MATH_CALCULATION",
    "category": "Analisi matematica delle quote",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "probs"
    ],
    "outputs": [
      "decimal odds"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "222",
    "name": "Closing Line Model",
    "implementation_module": "futodds.science.odds_value",
    "implementation_symbol": "closing_line_probabilities",
    "formula": "Multiplicative de-vig of a closing book.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Output is a simplex; fair (no overround) odds are recovered exactly.",
    "family": "MATH_CALCULATION",
    "category": "Analisi matematica delle quote",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "closing_odds"
    ],
    "outputs": [
      "de-vigged probabilities"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "223",
    "name": "CLV Model",
    "implementation_module": "futodds.science.odds_value",
    "implementation_symbol": "expected_clv_model",
    "formula": "E[CLV]=p_predicted_close - p_bet for a back (and sign-flipped for a lay).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Equal odds \u21d2 0; a shorter predicted close (back) is positive CLV; distinct from realised CLV (298).",
    "family": "MATH_CALCULATION",
    "category": "Analisi matematica delle quote",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "bet_odds",
      "predicted_closing_odds"
    ],
    "outputs": [
      "expected CLV"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "224",
    "name": "Edge Model",
    "implementation_module": "futodds.science.odds_value",
    "implementation_symbol": "edge_model",
    "formula": "edge = p_model - 1/odds.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "p=1/odds \u21d2 0; higher p raises the edge; odds<=1 raises.",
    "family": "MATH_CALCULATION",
    "category": "Analisi matematica delle quote",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "model_prob",
      "market_odds"
    ],
    "outputs": [
      "edge"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "225",
    "name": "Expected Value Model",
    "implementation_module": "futodds.science.odds_value",
    "implementation_symbol": "expected_value_model",
    "formula": "EV = p*odds - 1 = edge * odds (distinct from slot 224).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "p=1/odds \u21d2 0; EV has the same sign as the edge.",
    "family": "MATH_CALCULATION",
    "category": "Analisi matematica delle quote",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "model_prob",
      "market_odds"
    ],
    "outputs": [
      "EV"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "226",
    "name": "Market Inefficiency Scanner",
    "implementation_module": "futodds.science.odds_value",
    "implementation_symbol": "market_inefficiency_scanner",
    "formula": "Max absolute deviation of de-vigged books from their consensus.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Identical books \u21d2 score 0; requires at least two books.",
    "family": "MATH_CALCULATION",
    "category": "Analisi matematica delle quote",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "books"
    ],
    "outputs": [
      "consensus",
      "scanner_score"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "227",
    "name": "Market Consensus Model",
    "implementation_module": "futodds.science.odds_value",
    "implementation_symbol": "market_consensus_probabilities",
    "formula": "Weighted linear pool of de-vigged books.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Output is a simplex; uniform weights recover the mean de-vigged book.",
    "family": "MATH_CALCULATION",
    "category": "Analisi matematica delle quote",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "books",
      "weights"
    ],
    "outputs": [
      "consensus simplex"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "228",
    "name": "Opening-vs-Closing Model",
    "implementation_module": "futodds.science.odds_value",
    "implementation_symbol": "opening_vs_closing_move",
    "formula": "\u0394odds, log-return and \u0394 implied probability of a single open/close pair.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Equal odds \u21d2 all deltas 0; shortening implies positive \u0394 implied prob.",
    "family": "MATH_CALCULATION",
    "category": "Analisi matematica delle quote",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "opening_odds",
      "closing_odds"
    ],
    "outputs": [
      "deltas"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "229",
    "name": "Odds Movement Model",
    "implementation_module": "futodds.science.odds_value",
    "implementation_symbol": "odds_movement_model",
    "formula": "Total log-return and mean speed of a chronological odds series.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Distinct from 228 (a series, not a pair). A flat series has 0 return and 0 speed.",
    "family": "MATH_CALCULATION",
    "category": "Analisi matematica delle quote",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "odds_series",
      "timestamps"
    ],
    "outputs": [
      "total_log_return",
      "speed"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "230",
    "name": "Steam Detection",
    "implementation_module": "futodds.science.odds_value",
    "implementation_symbol": "steam_detection",
    "formula": "Flags |window log-return| >= a documented laboratory threshold.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "A flat series is not steam; a move larger than the threshold is flagged.",
    "family": "MATH_CALCULATION",
    "category": "Analisi matematica delle quote",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "odds_series",
      "threshold",
      "window"
    ],
    "outputs": [
      "steam_flag",
      "n_events"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "231",
    "name": "Sharp-vs-Soft Model",
    "implementation_module": "futodds.science.odds_value",
    "implementation_symbol": "sharp_vs_soft_divergence",
    "formula": "L1 and total variation between de-vigged sharp and soft books.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Identical books \u21d2 L1=0; TV=L1/2; output TV in [0,1].",
    "family": "MATH_CALCULATION",
    "category": "Analisi matematica delle quote",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "sharp_odds",
      "soft_odds"
    ],
    "outputs": [
      "l1",
      "total_variation"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "232",
    "name": "Closing-Line Prediction",
    "implementation_module": "futodds.science.odds_value",
    "implementation_symbol": "closing_line_prediction",
    "formula": "p_pred=(1-\u03b1)p_open+\u03b1 p_target, then 1/p fair odds. \u03b1=shrinkage.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "\u03b1=0 recovers opening fair odds; \u03b1=1 recovers the target; output odds >1.",
    "family": "MATH_CALCULATION",
    "category": "Analisi matematica delle quote",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "opening_odds",
      "consensus",
      "shrinkage"
    ],
    "outputs": [
      "predicted odds"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "298",
    "name": "CLV",
    "implementation_module": "futodds.science.odds_value",
    "implementation_symbol": "realized_clv",
    "formula": "Realised CLV = 1/odds_close - 1/odds_bet (sign-flipped for lays).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Distinct from 223 (predicted close). Equal odds \u21d2 0; a shorter close is positive for a back.",
    "family": "MATH_CALCULATION",
    "category": "Validazione statistica",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "bet_odds",
      "closing_odds"
    ],
    "outputs": [
      "realised CLV"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "252",
    "name": "Fractional Kelly",
    "implementation_module": "futodds.science.money",
    "implementation_symbol": "fractional_kelly",
    "formula": "f=\u03ba f* plus expected log-growth g(f)=p log(1+bf)+(1-p)log(1-f).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Distinct from slot 251 (stake only). \u03ba=1 recovers full Kelly; no edge \u21d2 stake 0 and growth 0; growth ratio in [0,1] when g(f*)>0.",
    "family": "MATH_CALCULATION",
    "category": "Money Management e matematica del rischio",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "probability",
      "odds",
      "fraction"
    ],
    "outputs": [
      "stake",
      "log_growth"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "253",
    "name": "Quarter Kelly",
    "implementation_module": "futodds.science.money",
    "implementation_symbol": "quarter_kelly",
    "formula": "\u03ba=1/4 with the identity stake=f*/4 and small-edge growth target 7/16.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "stake equals full_kelly/4; growth ratio is in (0,1) for a positive edge.",
    "family": "MATH_CALCULATION",
    "category": "Money Management e matematica del rischio",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "probability",
      "odds"
    ],
    "outputs": [
      "stake",
      "growth_ratio"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "254",
    "name": "Stake Cap Model",
    "implementation_module": "futodds.science.money",
    "implementation_symbol": "stake_cap_model",
    "formula": "Clip a raw stake into [min_stake, max_stake].",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Values inside the interval are unchanged; values outside are clipped; min<=max required.",
    "family": "MATH_CALCULATION",
    "category": "Money Management e matematica del rischio",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "raw_stake",
      "max_stake",
      "min_stake"
    ],
    "outputs": [
      "capped_stake"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "255",
    "name": "Markowitz Mean-Variance",
    "implementation_module": "futodds.science.money",
    "implementation_symbol": "markowitz_portfolio",
    "formula": "min w'\u03a3w s.t. w\u00b7\u03bc=r and 1'w=1 (closed-form Lagrange).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Weights sum to 1; achieved return matches the target (shorts allowed); \u03a3 must be invertible.",
    "family": "MATH_CALCULATION",
    "category": "Money Management e matematica del rischio",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "expected_returns",
      "covariance",
      "target_return"
    ],
    "outputs": [
      "weights",
      "variance"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "256",
    "name": "Minimum Variance Portfolio",
    "implementation_module": "futodds.science.money",
    "implementation_symbol": "minimum_variance_portfolio",
    "formula": "w \u221d \u03a3^{-1} 1, then 1'w=1.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Weights sum to 1; this variance is <= Markowitz variance at any achievable target (shorts allowed).",
    "family": "MATH_CALCULATION",
    "category": "Money Management e matematica del rischio",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "covariance"
    ],
    "outputs": [
      "weights",
      "variance"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "257",
    "name": "Efficient Frontier",
    "implementation_module": "futodds.science.money",
    "implementation_symbol": "efficient_frontier",
    "formula": "Markowitz portfolios on a grid of target returns.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "At least 2 points; variances are finite; returns are monotone in the target when shorts are allowed.",
    "family": "MATH_CALCULATION",
    "category": "Money Management e matematica del rischio",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "expected_returns",
      "covariance",
      "n_points"
    ],
    "outputs": [
      "frontier arrays"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "258",
    "name": "Expected Portfolio Return",
    "implementation_module": "futodds.science.money",
    "implementation_symbol": "expected_portfolio_return",
    "formula": "\u03bc_p = w \u00b7 \u03bc.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Uniform weights recover the mean return; mismatched lengths raise.",
    "family": "MATH_CALCULATION",
    "category": "Money Management e matematica del rischio",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "weights",
      "expected_returns"
    ],
    "outputs": [
      "scalar return"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "259",
    "name": "Portfolio Variance",
    "implementation_module": "futodds.science.money",
    "implementation_symbol": "portfolio_variance",
    "formula": "\u03c3\u00b2 = w' \u03a3 w.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "A one-hot weight recovers the corresponding diagonal; output is finite; 260 (std) is deliberately not claimed (would be sqrt of this).",
    "family": "MATH_CALCULATION",
    "category": "Money Management e matematica del rischio",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "weights",
      "covariance"
    ],
    "outputs": [
      "variance"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "261",
    "name": "Sharpe Ratio",
    "implementation_module": "futodds.science.money",
    "implementation_symbol": "sharpe_ratio",
    "formula": "(\u03bc - r_f)/\u03c3 with \u03c3>0.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "\u03bc=r_f \u21d2 0; larger \u03c3 shrinks |Sharpe|; \u03c3<=0 raises.",
    "family": "MATH_CALCULATION",
    "category": "Money Management e matematica del rischio",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "expected_return",
      "volatility",
      "risk_free"
    ],
    "outputs": [
      "sharpe"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "262",
    "name": "Correlation-Aware Bet Allocation",
    "implementation_module": "futodds.science.money",
    "implementation_symbol": "correlation_aware_allocation",
    "formula": "w \u221d clip(\u03a3^{-1} edge, 0), then renormalise.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "A single positive-edge independent bet receives weight 1; weights sum to 1 and are >=0.",
    "family": "MATH_CALCULATION",
    "category": "Money Management e matematica del rischio",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "edges",
      "correlation"
    ],
    "outputs": [
      "weights"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "267",
    "name": "Reliability Calibration",
    "implementation_module": "futodds.science.calibration_ext",
    "implementation_symbol": "reliability_calibration",
    "formula": "Reliability diagram plus ECE in one report.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Perfect forecasts have ECE near 0; diagram bin counts sum to n.",
    "family": "MATH_CALCULATION",
    "category": "Calibrazione delle probabilit\u00e0",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "probs",
      "outcomes",
      "n_bins"
    ],
    "outputs": [
      "ece",
      "diagram"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "268",
    "name": "Calibration by League",
    "implementation_module": "futodds.science.calibration_ext",
    "implementation_symbol": "calibration_by_league",
    "formula": "ECE within each league_id (min_group_size guard).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "grouping='league_id'; small groups are marked INSUFFICIENT_N not silently dropped.",
    "family": "MATH_CALCULATION",
    "category": "Calibrazione delle probabilit\u00e0",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "probs",
      "outcomes",
      "league_ids"
    ],
    "outputs": [
      "by_group ECE"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "269",
    "name": "Calibration by Market",
    "implementation_module": "futodds.science.calibration_ext",
    "implementation_symbol": "calibration_by_market",
    "formula": "ECE within each market_id (distinct grouping contract from 268).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "grouping='market_id'; same min_group_size behaviour.",
    "family": "MATH_CALCULATION",
    "category": "Calibrazione delle probabilit\u00e0",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "probs",
      "outcomes",
      "market_ids"
    ],
    "outputs": [
      "by_group ECE"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "270",
    "name": "Calibration by Time-to-Kickoff",
    "implementation_module": "futodds.science.calibration_ext",
    "implementation_symbol": "calibration_by_time_to_kickoff",
    "formula": "ECE inside documented hours-to-kickoff bins.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "grouping='hours_to_kickoff'; negative hours raise; edges must be strictly increasing.",
    "family": "MATH_CALCULATION",
    "category": "Calibrazione delle probabilit\u00e0",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "probs",
      "outcomes",
      "hours_to_kickoff"
    ],
    "outputs": [
      "by_bin ECE"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "272",
    "name": "Calibration Drift Detection",
    "implementation_module": "futodds.science.calibration_ext",
    "implementation_symbol": "calibration_drift_detection",
    "formula": "drift = ECE_b - ECE_a; flag if |drift|>=threshold.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Identical windows \u21d2 drift 0 and no flag; threshold=0 flags any nonzero drift.",
    "family": "MATH_CALCULATION",
    "category": "Calibrazione delle probabilit\u00e0",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "two windows",
      "threshold"
    ],
    "outputs": [
      "drift",
      "flag"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "275",
    "name": "Bayesian Credible Interval",
    "implementation_module": "futodds.science.uncertainty_ext",
    "implementation_symbol": "bayesian_credible_interval",
    "formula": "Equal-tail credible interval for Gamma, Beta or Normal posteriors.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "The mean/centre lies inside a 95% interval; a 50% interval is strictly narrower than a 95% interval.",
    "family": "MATH_CALCULATION",
    "category": "Incertezza matematica",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "family",
      "parameters",
      "level"
    ],
    "outputs": [
      "low",
      "high",
      "centre"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "276",
    "name": "Posterior Uncertainty",
    "implementation_module": "futodds.science.uncertainty_ext",
    "implementation_symbol": "posterior_uncertainty",
    "formula": "Posterior std and CV (not interval endpoints \u2014 distinct from 275).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "std>=0; CV=std/|mean|; Gamma var=shape/rate^2 is matched.",
    "family": "MATH_CALCULATION",
    "category": "Incertezza matematica",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "family",
      "parameters"
    ],
    "outputs": [
      "std",
      "cv"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "277",
    "name": "\u03bb Uncertainty",
    "implementation_module": "futodds.science.uncertainty_ext",
    "implementation_symbol": "lambda_uncertainty",
    "formula": "Gamma interval and CV on a Poisson rate.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Mean=shape/rate; low<mean<high at 95%.",
    "family": "MATH_CALCULATION",
    "category": "Incertezza matematica",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "posterior_shape",
      "posterior_rate"
    ],
    "outputs": [
      "lambda_mean",
      "low",
      "high"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "278",
    "name": "Team Strength Uncertainty",
    "implementation_module": "futodds.science.uncertainty_ext",
    "implementation_symbol": "team_strength_uncertainty",
    "formula": "Normal interval on a rating with known variance.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Zero variance collapses the interval to the rating; 95% half-width = 1.96 \u03c3.",
    "family": "MATH_CALCULATION",
    "category": "Incertezza matematica",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "rating",
      "rating_variance",
      "level"
    ],
    "outputs": [
      "low",
      "high"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "279",
    "name": "Market Probability Uncertainty",
    "implementation_module": "futodds.science.uncertainty_ext",
    "implementation_symbol": "market_probability_uncertainty",
    "formula": "Dirichlet(\u03bap) variances p_i(1-p_i)/(\u03ba+1).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Variances >=0; larger \u03ba strictly reduces every non-degenerate variance; means sum to 1.",
    "family": "MATH_CALCULATION",
    "category": "Incertezza matematica",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "probs",
      "concentration"
    ],
    "outputs": [
      "mean",
      "variance"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "294",
    "name": "ROI",
    "implementation_module": "futodds.science.performance",
    "implementation_symbol": "roi_on_bankroll",
    "formula": "ROI = profit / starting_bankroll (bankroll>0).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "profit=0 \u21d2 0; distinct normaliser from Yield (295).",
    "family": "MATH_CALCULATION",
    "category": "Validazione statistica",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "profit",
      "starting_bankroll"
    ],
    "outputs": [
      "ROI"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "295",
    "name": "Yield",
    "implementation_module": "futodds.science.performance",
    "implementation_symbol": "yield_on_stakes",
    "formula": "Yield = profit / total_stakes (stakes>0).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Distinct from ROI: different denominator. profit=0 \u21d2 0.",
    "family": "MATH_CALCULATION",
    "category": "Validazione statistica",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "profit",
      "total_stakes"
    ],
    "outputs": [
      "yield"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "296",
    "name": "Profit Factor",
    "implementation_module": "futodds.science.performance",
    "implementation_symbol": "profit_factor",
    "formula": "gross_wins / gross_losses; +inf if losses=0 and wins>0; NaN if both 0.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Equal wins and losses \u21d2 1; negative inputs raise.",
    "family": "MATH_CALCULATION",
    "category": "Validazione statistica",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "gross_wins",
      "gross_losses"
    ],
    "outputs": [
      "profit factor"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "297",
    "name": "Maximum Drawdown",
    "implementation_module": "futodds.science.performance",
    "implementation_symbol": "maximum_drawdown",
    "formula": "Peak-to-trough relative and absolute drawdown of an equity path.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "A non-decreasing path has MDD 0; a drop from 100 to 80 has relative MDD 0.2.",
    "family": "MATH_CALCULATION",
    "category": "Validazione statistica",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "equity_curve"
    ],
    "outputs": [
      "max_drawdown_abs",
      "max_drawdown_rel"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "302",
    "name": "Mutual Information",
    "implementation_module": "futodds.science.performance",
    "implementation_symbol": "mutual_information",
    "formula": "Discrete I(X;Y) from equal-width bins, in nats.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "I(X;X)>0 for non-degenerate X; I(X, independent Y)\u22480; I>=0 and I(X;Y)=I(Y;X).",
    "family": "MATH_CALCULATION",
    "category": "Validazione statistica",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "x",
      "y",
      "n_bins"
    ],
    "outputs": [
      "MI"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "305",
    "name": "League Predictability Model",
    "implementation_module": "futodds.science.performance",
    "implementation_symbol": "league_predictability",
    "formula": "1 - mean normalised entropy of 1X2 rows.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "All-uniform rows \u21d2 predictability 0; all-degenerate rows \u21d2 1.",
    "family": "MATH_CALCULATION",
    "category": "Validazione statistica",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "probability_rows"
    ],
    "outputs": [
      "predictability"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "314",
    "name": "Cross-Validation",
    "implementation_module": "futodds.science.validation_ext",
    "implementation_symbol": "k_fold_splits",
    "formula": "Shuffled K-fold index splits; test folds partition 0..n-1.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Folds are disjoint and cover every index once as test; n_splits in [2,n].",
    "family": "MATH_CALCULATION",
    "category": "Validazione temporale e coerenza matematica",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "n_samples",
      "n_splits",
      "seed"
    ],
    "outputs": [
      "fold indices"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "315",
    "name": "Stratified K-Fold",
    "implementation_module": "futodds.science.validation_ext",
    "implementation_symbol": "stratified_k_fold_splits",
    "formula": "K-fold preserving class frequencies; each class needs >= n_splits members.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Distinct from 314 (stratified, no global shuffle of classes). Each test fold contains every class.",
    "family": "MATH_CALCULATION",
    "category": "Validazione temporale e coerenza matematica",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "labels",
      "n_splits"
    ],
    "outputs": [
      "fold indices"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "316",
    "name": "Time-Series Split",
    "implementation_module": "futodds.science.validation_ext",
    "implementation_symbol": "time_series_splits",
    "formula": "Expanding chronological splits: train=[0,t), test=[t,t+test_size).",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "No shuffle; every train index is strictly less than every test index of the same split.",
    "family": "MATH_CALCULATION",
    "category": "Validazione temporale e coerenza matematica",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "n_samples",
      "n_splits",
      "test_size"
    ],
    "outputs": [
      "fold indices"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "324",
    "name": "HT/2H/FT Consistency Engine",
    "implementation_module": "futodds.science.validation_ext",
    "implementation_symbol": "ht_2h_ft_consistency",
    "formula": "E[HT goals]+E[2H goals] vs E[FT goals] under the period-split Poisson.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "The mean discrepancy is small relative to truncation; reports a consistent flag.",
    "family": "MATH_CALCULATION",
    "category": "Validazione temporale e coerenza matematica",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambdas",
      "ht_share"
    ],
    "outputs": [
      "discrepancy",
      "flag"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "325",
    "name": "Complementary Market Consistency",
    "implementation_module": "futodds.science.validation_ext",
    "implementation_symbol": "complementary_market_consistency",
    "formula": "DC identities: 1X=H+D, X2=D+A, 12=H+A, and 1X+X2+12=2 \u03a3 1X2.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "A valid simplex has simplex_ok and dc_sum_identity_ok True.",
    "family": "MATH_CALCULATION",
    "category": "Validazione temporale e coerenza matematica",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "p_home",
      "p_draw",
      "p_away"
    ],
    "outputs": [
      "identities"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "I08",
    "name": "Shot Quality Index",
    "implementation_module": "futodds.science.indicators_lab",
    "implementation_symbol": "shot_quality_index",
    "formula": "xG / shots; NaN if shots<=0.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "shots=10, xG=1 \u21d2 0.1; shots=0 \u21d2 NaN; negative inputs raise.",
    "family": "INDICATOR",
    "category": "Original 37",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "expected_goals",
      "shots"
    ],
    "outputs": [
      "index"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "I09",
    "name": "Conversion Pressure",
    "implementation_module": "futodds.science.indicators_lab",
    "implementation_symbol": "conversion_pressure",
    "formula": "goals/shots \u2212 xG/shots.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "goals=xG \u21d2 0; overperformance is positive; shots=0 \u21d2 NaN.",
    "family": "INDICATOR",
    "category": "Original 37",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "goals",
      "expected_goals",
      "shots"
    ],
    "outputs": [
      "residual"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "I15",
    "name": "Goal Imminence Score",
    "implementation_module": "futodds.science.indicators_lab",
    "implementation_symbol": "goal_imminence_score",
    "formula": "P(at least one goal in a window)=1-e^{-\u03bb w/T}.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "w=0 \u21d2 0; \u03bb=0 \u21d2 0; increasing \u03bb or w raises the score in [0,1).",
    "family": "INDICATOR",
    "category": "Original 37",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "lam",
      "window_minutes"
    ],
    "outputs": [
      "probability"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "I16",
    "name": "Market-Pressure Divergence",
    "implementation_module": "futodds.science.indicators_lab",
    "implementation_symbol": "market_pressure_divergence",
    "formula": "Total variation 0.5||p-q||_1 of model vs market 1X2.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Identical vectors \u21d2 0; output in [0,1].",
    "family": "INDICATOR",
    "category": "Original 37",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "model_probs",
      "market_probs"
    ],
    "outputs": [
      "TV"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "I17",
    "name": "Odds Momentum",
    "implementation_module": "futodds.science.indicators_lab",
    "implementation_symbol": "odds_momentum",
    "formula": "log(odds_now / odds_reference).",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Equal odds \u21d2 0; shortening is negative; odds<=1 raises.",
    "family": "INDICATOR",
    "category": "Original 37",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "odds_now",
      "odds_reference"
    ],
    "outputs": [
      "log-return"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "I18",
    "name": "Market Shock Index",
    "implementation_module": "futodds.science.indicators_lab",
    "implementation_symbol": "market_shock_index",
    "formula": "|\u0394 implied probability|.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Equal implied probs \u21d2 0; output in [0,1].",
    "family": "INDICATOR",
    "category": "Original 37",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "implied_now",
      "implied_reference"
    ],
    "outputs": [
      "abs delta"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "I19",
    "name": "Fair Price Gap",
    "implementation_module": "futodds.science.indicators_lab",
    "implementation_symbol": "fair_price_gap",
    "formula": "1/p_model \u2212 market_odds.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "p=1/odds \u21d2 0; a higher model p yields a more negative gap (model thinks the selection is shorter).",
    "family": "INDICATOR",
    "category": "Original 37",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "model_prob",
      "market_odds"
    ],
    "outputs": [
      "decimal gap"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "I20",
    "name": "Lay Value Index",
    "implementation_module": "futodds.science.indicators_lab",
    "implementation_symbol": "lay_value_index",
    "formula": "EV of a unit lay = 1 - p*odds.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "p=1/odds \u21d2 0; complementary to I21 (back EV is the negation).",
    "family": "INDICATOR",
    "category": "Original 37",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "model_prob",
      "lay_odds"
    ],
    "outputs": [
      "lay EV"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "I21",
    "name": "Back Value Index",
    "implementation_module": "futodds.science.indicators_lab",
    "implementation_symbol": "back_value_index",
    "formula": "EV of a unit back = p*odds - 1.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "p=1/odds \u21d2 0; equals -I20 on the same inputs.",
    "family": "INDICATOR",
    "category": "Original 37",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "model_prob",
      "back_odds"
    ],
    "outputs": [
      "back EV"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "I22",
    "name": "Dutching Opportunity Score",
    "implementation_module": "futodds.science.indicators_lab",
    "implementation_symbol": "dutching_opportunity_score",
    "formula": "1 - \u03a3 1/odds_i over a mutually exclusive set.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "A fair book (\u03a31/o=1) scores 0; \u03a31/o<1 (arbitrage) is positive.",
    "family": "INDICATOR",
    "category": "Original 37",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "odds"
    ],
    "outputs": [
      "opportunity"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "I24",
    "name": "Late Goal Index",
    "implementation_module": "futodds.science.indicators_lab",
    "implementation_symbol": "late_goal_index",
    "formula": "P(at least one goal in the last late_minutes) with total \u03bb.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "0 minutes \u21d2 0; \u03bb=0 \u21d2 0; distinct from I47 (concession \u03bb of one team).",
    "family": "INDICATOR",
    "category": "Original 37",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "total_lambda",
      "late_minutes"
    ],
    "outputs": [
      "probability"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "I25",
    "name": "First Goal Risk",
    "implementation_module": "futodds.science.indicators_lab",
    "implementation_symbol": "first_goal_risk",
    "formula": "P(home opens), P(away opens), P(scoreless) over the full match.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "The three probabilities sum to 1; both \u03bb=0 \u21d2 scoreless 1.",
    "family": "INDICATOR",
    "category": "Original 37",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "lambda_home",
      "lambda_away"
    ],
    "outputs": [
      "first-goal split"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "I26",
    "name": "Second Goal Risk",
    "implementation_module": "futodds.science.indicators_lab",
    "implementation_symbol": "second_goal_risk",
    "formula": "P(total>=2)=1-e^{-\u039b}(1+\u039b).",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "\u039b=0 \u21d2 0; increasing \u039b raises the risk in [0,1).",
    "family": "INDICATOR",
    "category": "Original 37",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "lambda_home",
      "lambda_away"
    ],
    "outputs": [
      "probability"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "I41",
    "name": "Expected Dominance Index",
    "implementation_module": "futodds.science.indicators_lab",
    "implementation_symbol": "expected_dominance_index",
    "formula": "(\u03bbH-\u03bbA)/(\u03bbH+\u03bbA) \u2208 [-1,1], 0 if both 0.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Equal \u03bb \u21d2 0; only home \u03bb \u21d2 1; swap flips the sign.",
    "family": "INDICATOR",
    "category": "PRE-MATCH I38\u2013I67",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "lambda_home",
      "lambda_away"
    ],
    "outputs": [
      "index"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "I45",
    "name": "First Half Explosiveness",
    "implementation_module": "futodds.science.indicators_lab",
    "implementation_symbol": "first_half_explosiveness",
    "formula": "P(HT total>=2) under the period-split Poisson.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Higher \u03bb or higher ht_share raises the probability in [0,1).",
    "family": "INDICATOR",
    "category": "PRE-MATCH I38\u2013I67",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "lambdas",
      "ht_share"
    ],
    "outputs": [
      "probability"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "I46",
    "name": "Second Half Acceleration",
    "implementation_module": "futodds.science.indicators_lab",
    "implementation_symbol": "second_half_acceleration",
    "formula": "\u03bb_2H/\u03bb_HT - 1 (0 = even split).",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "ht_share=0.5 \u21d2 0; distinct from I45 (a probability, not a ratio).",
    "family": "INDICATOR",
    "category": "PRE-MATCH I38\u2013I67",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "lambdas",
      "ht_share"
    ],
    "outputs": [
      "relative acceleration"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "I47",
    "name": "Late Goal Susceptibility",
    "implementation_module": "futodds.science.indicators_lab",
    "implementation_symbol": "late_goal_susceptibility",
    "formula": "P(a team concedes in the last window)=1-e^{-\u03bb_concede w/T}.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Distinct from I24 (uses one team's concession \u03bb, not total \u03bb).",
    "family": "INDICATOR",
    "category": "PRE-MATCH I38\u2013I67",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "lambda_concede",
      "late_minutes"
    ],
    "outputs": [
      "probability"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "I60",
    "name": "Rest Advantage Index",
    "implementation_module": "futodds.science.indicators_lab",
    "implementation_symbol": "rest_advantage_index",
    "formula": "(1-e^{-dH/s})-(1-e^{-dA/s}), no layoff penalty.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Equal rest \u21d2 0; distinct from slot 107 (which also applies a layoff penalty and returns a richer report).",
    "family": "INDICATOR",
    "category": "PRE-MATCH I38\u2013I67",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "rest_days_home",
      "rest_days_away"
    ],
    "outputs": [
      "index"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "I61",
    "name": "Schedule Fatigue Index",
    "implementation_module": "futodds.science.indicators_lab",
    "implementation_symbol": "schedule_fatigue_index",
    "formula": "1-exp(-n/2) for n matches in the last 7 days.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "n=0 \u21d2 0; increasing n raises the index toward 1; distinct from 109 (configurable window count).",
    "family": "INDICATOR",
    "category": "PRE-MATCH I38\u2013I67",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "matches_in_last_7_days"
    ],
    "outputs": [
      "index"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "I65",
    "name": "Prediction Stability Index",
    "implementation_module": "futodds.science.indicators_lab",
    "implementation_symbol": "prediction_stability_index",
    "formula": "1 - TV(p_a, p_b) \u2208 [0,1].",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Identical forecasts \u21d2 1; complementary of I16 on the same pair.",
    "family": "INDICATOR",
    "category": "PRE-MATCH I38\u2013I67",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "probs_a",
      "probs_b"
    ],
    "outputs": [
      "stability"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "I67",
    "name": "Match Predictability Index",
    "implementation_module": "futodds.science.indicators_lab",
    "implementation_symbol": "match_predictability_index",
    "formula": "1 - H(p)/log(K) of a single match market vector.",
    "formula_attribution": "PROPRIETARY_LAB_DEFINITION: catalog name from the issue tracker; formula is a documented laboratory definition, not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Uniform 1X2 \u21d2 0; a degenerate vector \u21d2 1; distinct from 305 (a league-level mean).",
    "family": "INDICATOR",
    "category": "PRE-MATCH I38\u2013I67",
    "formula_status": "PROPRIETARY_LAB_DEFINITION",
    "inputs": [
      "probs"
    ],
    "outputs": [
      "index"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "PB04",
    "name": "Timing Probability Engine",
    "implementation_module": "futodds.science.engines_ext",
    "implementation_symbol": "timing_probability_engine",
    "formula": "First-goal interval probabilities on a partition of the match.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Distinct from slot 35 (single-t CDF). Interval any-first masses plus P(scoreless) sum to 1.",
    "family": "PROBABILISTIC_ENGINE",
    "category": "18 probabilistic families",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambdas",
      "edges_minutes"
    ],
    "outputs": [
      "interval book"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "PB05",
    "name": "Corner Probability Engine",
    "implementation_module": "futodds.science.engines_ext",
    "implementation_symbol": "corner_probability_engine",
    "formula": "Poisson totals book on named corner lines.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Over is decreasing in the line; over+under+push \u2248 1.",
    "family": "PROBABILISTIC_ENGINE",
    "category": "18 probabilistic families",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "expected_corners",
      "lines"
    ],
    "outputs": [
      "O/U book"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "PB06",
    "name": "Card Probability Engine",
    "implementation_module": "futodds.science.engines_ext",
    "implementation_symbol": "card_probability_engine",
    "formula": "Poisson totals book on named card lines.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Same Poisson identities as PB05 but a distinct input (cards, not corners) and default lines.",
    "family": "PROBABILISTIC_ENGINE",
    "category": "18 probabilistic families",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "expected_cards",
      "lines"
    ],
    "outputs": [
      "O/U book"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "PB07",
    "name": "Shot Probability Engine",
    "implementation_module": "futodds.science.engines_ext",
    "implementation_symbol": "shot_probability_engine",
    "formula": "Poisson totals book on named shot lines.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Distinct input (shots) and default lines from PB05/PB06; over decreases in the line.",
    "family": "PROBABILISTIC_ENGINE",
    "category": "18 probabilistic families",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "expected_shots",
      "lines"
    ],
    "outputs": [
      "O/U book"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "PB09",
    "name": "Comeback Probability Engine",
    "implementation_module": "futodds.science.engines_ext",
    "implementation_symbol": "comeback_probability_engine",
    "formula": "P(home wins after conceding first), integrated over first-goal time.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Output in [0,1]; \u03bb_H=0 \u21d2 0; higher \u03bb_H raises the comeback probability.",
    "family": "PROBABILISTIC_ENGINE",
    "category": "18 probabilistic families",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambdas"
    ],
    "outputs": [
      "p_home_comeback"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "PB10",
    "name": "Score Transition Engine",
    "implementation_module": "futodds.science.engines_ext",
    "implementation_symbol": "score_transition_engine",
    "formula": "Markov kernel on (h,a) states over an interval_share of the match.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Rows of the kernel are simplexes; distinct from slot 33 (a single HT\u2192FT conditional matrix).",
    "family": "PROBABILISTIC_ENGINE",
    "category": "18 probabilistic families",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambdas",
      "interval_share"
    ],
    "outputs": [
      "transition kernel"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "PB13",
    "name": "Goal Sequence Engine",
    "implementation_module": "futodds.science.timing",
    "implementation_symbol": "goal_sequence_engine",
    "formula": "Opening-goal split plus two-goal path probabilities HH,HA,AH,AA.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "p_home_first_conditional + p_away_first_conditional = 1 when \u039b>0; the four two-goal path probs sum to P(N>=2).",
    "family": "PROBABILISTIC_ENGINE",
    "category": "18 probabilistic families",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambdas"
    ],
    "outputs": [
      "sequence probabilities"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "OP01",
    "name": "Fair Price Surface",
    "implementation_module": "futodds.science.pricing",
    "implementation_symbol": "fair_price_surface",
    "formula": "Fair decimal O/U odds on a grid of totals lines from a Poisson score matrix.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Fair over odds increase with the line; p_over is decreasing and in [0,1].",
    "family": "SCIENTIFIC_COMPONENT",
    "category": "Odds Pricing",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "lambdas",
      "ou_lines"
    ],
    "outputs": [
      "surface"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "OP03",
    "name": "Implied Intensity Engine",
    "implementation_module": "futodds.science.pricing",
    "implementation_symbol": "implied_intensity",
    "formula": "\u03bb = -log(P(no event))/horizon.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "P=1 \u21d2 \u03bb=0; P\u21920 \u21d2 \u03bb\u2192\u221e; P outside (0,1] raises.",
    "family": "SCIENTIFIC_COMPONENT",
    "category": "Odds Pricing",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "p_no_event",
      "horizon"
    ],
    "outputs": [
      "intensity"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "OP04",
    "name": "Implied Distribution Engine",
    "implementation_module": "futodds.science.pricing",
    "implementation_symbol": "implied_distribution_from_ou_ladder",
    "formula": "Invert a complete half-integer Over ladder into a totals PMF.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "A monotone consistent ladder (from a true Poisson) recovers a simplex PMF; non-complete ladders raise. Distinct from OP07 (payoff pricing).",
    "family": "SCIENTIFIC_COMPONENT",
    "category": "Odds Pricing",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "over_odds",
      "lines"
    ],
    "outputs": [
      "pmf"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "OP07",
    "name": "Risk-Neutral Pricing",
    "implementation_module": "futodds.science.pricing",
    "implementation_symbol": "risk_neutral_price",
    "formula": "price = p_RN \u00b7 payoff under the multiplicative de-vig measure.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "A sure payoff of 1 is priced at 1; pricing is linear in the payoff. Distinct from slot 220 (measure only) and from OP04 (ladder inversion).",
    "family": "SCIENTIFIC_COMPONENT",
    "category": "Odds Pricing",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "odds",
      "payoff"
    ],
    "outputs": [
      "price",
      "probabilities"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  },
  {
    "slot_id": "OP08",
    "name": "Real-World Probability Model",
    "implementation_module": "futodds.science.pricing",
    "implementation_symbol": "real_world_from_odds",
    "formula": "Shin (1993) de-vig as a real-world probability measure.",
    "formula_attribution": "Standard textbook formula. Technical laboratory implementation only. Not a Futodds vendor formula. Not scientifically validated OOS.",
    "acceptance_criteria": "Output is a simplex; a fair book (no overround) is recovered as the implied probabilities; distinct from OP07 (RN / multiplicative pricing).",
    "family": "SCIENTIFIC_COMPONENT",
    "category": "Odds Pricing",
    "formula_status": "STANDARD_IMPLEMENTED",
    "inputs": [
      "odds"
    ],
    "outputs": [
      "probabilities",
      "z"
    ],
    "technical_status": "IMPLEMENTED",
    "training_status": "NOT_TRAINED",
    "calibration_status": "NOT_CALIBRATED",
    "validation_status": "NOT_VALIDATED",
    "scientifically_validated_oos": False,
    "integration_tested": False,
    "unit_tested": None,
    "hard_tested": None,
    "real_data_tested": None,
    "certification_state": "NOT_SCIENTIFICALLY_CERTIFIED"
  }
]


def slot_ids() -> list[str]:
    return [s["slot_id"] for s in SLOTS]


def symbols() -> dict[str, str]:
    return {s["slot_id"]: f"{s['implementation_module']}::{s['implementation_symbol']}" for s in SLOTS}


def assert_unique_symbols() -> None:
    seen: dict[str, str] = {}
    for s in SLOTS:
        key = f"{s['implementation_module']}::{s['implementation_symbol']}"
        if key in seen:
            raise ValueError(f"shared symbol {key} used by {seen[key]} and {s['slot_id']}")
        seen[key] = s["slot_id"]
    overlap = set(slot_ids()) & UNRESOLVED_SLOT_IDS
    if overlap:
        raise ValueError(f"UNRESOLVED slots were touched: {sorted(overlap)}")


assert_unique_symbols()
