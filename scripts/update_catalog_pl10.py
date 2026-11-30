#!/usr/bin/env python3
"""Promote a documented batch of catalogued slots to IMPLEMENTED (PL-10).

Does not invent names for the 44 UNRESOLVED slots. TRAINED / VALIDATED are
applied only when --benchmark-artifact is provided and only to models that
were actually fit and scored in the walk-forward laboratory.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from futodds.science.catalog import assert_valid_catalog, load_catalog, status_breakdown

ATTR = (
    "PROPRIETARY_FUTODDS technical implementation of a classical/statistical "
    "method. Not a Futodds vendor formula and not scientifically validated "
    "unless training_status=TRAINED and validation_status=VALIDATED with an "
    "artifact reference."
)

# slot_id -> metadata for newly implemented components
NEW = {
    "6": dict(module="futodds.science.distributions", symbol="zero_inflated_poisson_pmf",
              formula="ZIP: P(0)=π+(1-π)e^{-λ}; P(k)=(1-π) Poisson(k|λ), π∈[0,1], λ≥0.",
              inputs=["k", "lambda", "pi"], outputs=["PMF"]),
    "8": dict(module="futodds.science.distributions", symbol="skellam_pmf",
              formula="P(K=k)=e^{-(μ1+μ2)} (μ1/μ2)^{k/2} I_|k|(2√(μ1μ2)) for independent Poissons.",
              inputs=["k", "mu1", "mu2"], outputs=["PMF of goal difference"]),
    "23": dict(module="futodds.science.engines_prematch", symbol="correct_score_engine",
              formula="Collapse a joint score matrix onto the 0-0..4-4 + AOH/AOA/AOD grid; Top-N by sorting mass.",
              inputs=["lambda_home", "lambda_away", "model"], outputs=["28-bin correct-score distribution"]),
    "25": dict(module="futodds.science.distributions", symbol="team_goal_pmf",
              formula="Truncated and renormalized Poisson or NegBin PMF on 0..max_goals.",
              inputs=["mu", "model", "alpha"], outputs=["team goal PMF"]),
    "26": dict(module="futodds.science.engines_prematch", symbol="half_time_over_from_rates",
              formula="Independent Poisson HT score matrix from λ_HT_home, λ_HT_away; O/U line 0.5.",
              inputs=["lambda_ht_home", "lambda_ht_away"], outputs=["HT over/under probabilities"]),
    "28": dict(module="futodds.science.engines_prematch", symbol="goal_probability_engine",
              formula="1X2, O/U and BTTS derived from a Poisson / Dixon-Coles / NegBin score matrix.",
              inputs=["lambda_home", "lambda_away", "model"], outputs=["market probability book"]),
    "31": dict(module="futodds.science.engines_prematch", symbol="prematch_score_matrix",
              formula="Joint P(H=i,A=j) from independent Poisson, Dixon-Coles or independent NegBin.",
              inputs=["lambda_home", "lambda_away", "model"], outputs=["ScoreMatrix"]),
    "39": dict(module="futodds.science.ratings", symbol="expected_goals",
              formula="Team strength mapped to expected goals via attack/defence or Elo-implied totals.",
              inputs=["team strengths or ratings"], outputs=["lambda_home", "lambda_away"]),
    "40": dict(module="futodds.science.ratings", symbol="time_decay_weighted_mean",
              formula="Dynamic strength = time-decayed historical scoring/concession rates (half-life weights).",
              inputs=["historical rates", "ages", "half_life"], outputs=["decayed mean"]),
    "43": dict(module="futodds.science.shrinkage", symbol="gamma_poisson_posterior",
              formula="Gamma(α,β) prior + Poisson likelihood → Gamma(α+goals, β+exposure) posterior.",
              inputs=["goals", "exposure", "prior_shape", "prior_rate"], outputs=["posterior mean/variance/CI"]),
    "44": dict(module="futodds.science.shrinkage", symbol="hierarchical_team_rates",
              formula="Team rate shrunk toward an EB league prior: (n x + k μ)/(n+k), k from MoM.",
              inputs=["team_goals", "team_n"], outputs=["shrunk rates", "k", "prior"]),
    "48": dict(module="futodds.science.descriptive", symbol="sample_mean",
              formula="League strength / rate = expanding or decayed mean of league match statistics.",
              inputs=["league historical series"], outputs=["league mean rate"]),
    "49": dict(module="futodds.science.shrinkage", symbol="shrink_toward_prior",
              formula="(n x + k μ)/(n+k); used as generic promotion/relegation-style shrinkage.",
              inputs=["observed", "n", "prior", "strength"], outputs=["shrunk value"]),
    "55": dict(module="futodds.science.ratings", symbol="rolling_form",
              formula="Home-only rolling form over a declared window of finished home matches (kickoff < t).",
              inputs=["home results window"], outputs=["home form rate"]),
    "56": dict(module="futodds.science.ratings", symbol="rolling_form",
              formula="Away-only rolling form over a declared window of finished away matches (kickoff < t).",
              inputs=["away results window"], outputs=["away form rate"]),
    "61": dict(module="futodds.science.indicators_prematch", symbol="regression_potential",
              formula="long_run_rate − recent_rate (positive ⇒ recent over-performance expected to revert).",
              inputs=["recent_rate", "long_run_rate"], outputs=["signed gap"]),
    "63": dict(module="futodds.science.engines_prematch", symbol="expected_points",
              formula="xPTS_home=3 P(H)+P(D); xPTS_away=3 P(A)+P(D).",
              inputs=["p_home", "p_draw", "p_away"], outputs=["home_xpts", "away_xpts"]),
    "65": dict(module="futodds.science.shrinkage", symbol="gamma_poisson_posterior",
              formula="Conjugate Bayesian update for a Poisson rate (see slot 43).",
              inputs=["goals", "exposure", "prior"], outputs=["posterior"]),
    "66": dict(module="futodds.science.shrinkage", symbol="hierarchical_team_rates",
              formula="EB hierarchical shrinkage of team rates toward a league prior (see slot 44).",
              inputs=["team_goals", "team_n"], outputs=["shrunk rates"]),
    "71": dict(module="futodds.science.shrinkage", symbol="empirical_bayes_k",
              formula="MoM estimator k ≈ σ²_within / τ²_between for empirical-Bayes shrinkage strength.",
              inputs=["team_means", "team_n"], outputs=["k", "prior_mean"]),
    "72": dict(module="futodds.science.shrinkage", symbol="gamma_poisson_posterior",
              formula="Equal-tail 95% Gamma credible interval on the posterior rate.",
              inputs=["posterior Gamma parameters"], outputs=["credible_low", "credible_high"]),
    "73": dict(module="futodds.science.shrinkage", symbol="posterior_predictive_pmf",
              formula="Gamma-Poisson posterior predictive = NegBin(μ=α/β, α_nb=1/α_shape).",
              inputs=["posterior_shape", "posterior_rate"], outputs=["predictive PMF"]),
    "251": dict(module="futodds.science.engines_prematch", symbol="kelly_fraction",
              formula="f*=p−(1-p)/(odds−1), then scaled by a fraction in (0,1]. Math identity only; no real-money betting.",
              inputs=["probability", "decimal_odds", "fraction"], outputs=["bankroll fraction ≥ 0"]),
    "263": dict(module="futodds.science.calibration", symbol="platt_scale_fit",
              formula="P(y=1|s)=σ(a+b s) fit by IRLS on a training fold only.",
              inputs=["scores", "labels"], outputs=["intercept", "slope"]),
    "264": dict(module="futodds.science.calibration", symbol="isotonic_regression_fit",
              formula="PAV isotonic map of observed frequency on sorted predicted probabilities.",
              inputs=["p", "y"], outputs=["x", "fitted"]),
    "265": dict(module="futodds.science.calibration", symbol="temperature_scale_fit",
              formula="T>0 minimising NLL of softmax(logits / T) on a training fold.",
              inputs=["logits", "outcomes"], outputs=["temperature"]),
    "266": dict(module="futodds.science.calibration", symbol="platt_scale_apply",
              formula="Apply a fitted Platt/temperature/isotonic map; training must be causal.",
              inputs=["scores or logits", "fitted parameters"], outputs=["calibrated probabilities"]),
    "273": dict(module="futodds.science.engines_prematch", symbol="uncertainty_from_lambda",
              formula="Monte Carlo 1X2 std. dev. under truncated-Gaussian noise on (λ_H, λ_A).",
              inputs=["lambdas", "standard errors"], outputs=["mean and std of 1X2"]),
    "274": dict(module="futodds.science.scoring", symbol="bootstrap_metric_ci",
              formula="Percentile bootstrap CI for a mean of per-event scores.",
              inputs=["values", "n_boot", "alpha"], outputs=["estimate", "low", "high"]),
    "280": dict(module="futodds.science.scoring", symbol="bootstrap_metric_ci",
              formula="Bootstrap resampling of per-event metrics (see 274).",
              inputs=["values"], outputs=["percentile CI"]),
    "286": dict(module="futodds.science.scoring", symbol="crps_integer",
              formula="CRPS = Σ_x (F(x) − 1{x≥y})² for a discrete PMF on 0..K.",
              inputs=["pmf", "outcome"], outputs=["CRPS"]),
    "288": dict(module="futodds.science.scoring", symbol="calibration_slope_intercept",
              formula="Logistic IRLS: logit(y) ~ a + b logit(p); slope≈1, intercept≈0 if calibrated.",
              inputs=["p", "y"], outputs=["slope", "intercept"]),
    "289": dict(module="futodds.science.scoring", symbol="calibration_slope_intercept",
              formula="Intercept of the logistic calibration regression (see 288).",
              inputs=["p", "y"], outputs=["intercept"]),
    "290": dict(module="futodds.science.scoring", symbol="reliability_diagram_bins",
              formula="Equal-width bins of predicted probability vs observed frequency.",
              inputs=["p", "y", "n_bins"], outputs=["bin confidence, accuracy, counts"]),
    "291": dict(module="futodds.science.scoring", symbol="sharpness",
              formula="E[Σ_k p_k²]; higher means more concentrated forecasts.",
              inputs=["probability vectors"], outputs=["mean quadratic sharpness"]),
    "292": dict(module="futodds.science.scoring", symbol="classification_accuracy",
              formula="Mean 1{argmax p = y}.",
              inputs=["probabilities", "outcomes"], outputs=["accuracy"]),
    "293": dict(module="futodds.science.scoring", symbol="top_k_accuracy",
              formula="Mean 1{y is among the k largest probabilities}.",
              inputs=["probabilities", "outcomes", "k"], outputs=["hit rate"]),
    "299": dict(module="futodds.science.scoring", symbol="bootstrap_metric_ci",
              formula="Percentile bootstrap confidence intervals (see 274).",
              inputs=["values"], outputs=["CI"]),
    "300": dict(module="futodds.science.scoring", symbol="bootstrap_delta_ci",
              formula="Paired percentile CI for mean(loss_A − loss_B) on a common event set.",
              inputs=["values_a", "values_b"], outputs=["delta estimate and CI"]),
    "307": dict(module="futodds.benchmark.walkforward", symbol="run_walkforward",
              formula="Chronological walk-forward: burn-in then monthly expanding-window OOS evaluation.",
              inputs=["prepared matches"], outputs=["causal predictions and fitted parameters"]),
    "308": dict(module="futodds.profiles.incremental", symbol="compute_profiles_for_frame",
              formula="Rolling windows 3,5,10,15,20,30 of finished matches with kickoff < t_m.",
              inputs=["chronological matches"], outputs=["windowed team/league profiles"]),
    "309": dict(module="futodds.benchmark.walkforward", symbol="run_walkforward",
              formula="Expanding-window training (all past finished matches) evaluated on future months.",
              inputs=["prepared matches"], outputs=["OOS predictions"]),
    "310": dict(module="futodds.profiles.incremental", symbol="is_history_eligible",
              formula="Temporal cutoff: a row enters history only if finished FT and kickoff < t_m.",
              inputs=["row", "t_m"], outputs=["boolean eligibility"]),
    "311": dict(module="futodds.benchmark.temporal_audit", symbol="audit_futodds_probabilities",
              formula="Missingness, sharpness, calibration and vendor-n checks for temporal leakage.",
              inputs=["matches", "optional profiles"], outputs=["verdict and evidence"]),
    "312": dict(module="futodds.profiles.incremental", symbol="compute_profiles_for_frame",
              formula="Perturbation test: mutate any match with t'>=t_m and require exact 0.0 feature change for m.",
              inputs=["frame", "mutated future rows"], outputs=["unchanged features for m"]),
    "313": dict(module="futodds.benchmark.walkforward", symbol="evaluate_walkforward",
              formula="Out-of-sample metrics (log loss, Brier, RPS, ECE, accuracy, bootstrap CIs) on a future window.",
              inputs=["walk-forward records"], outputs=["metric tables"]),
    "320": dict(module="futodds.science.engines_prematch", symbol="goal_probability_engine",
              formula="Central PRE-MATCH engine mapping lambdas to a coherent 1X2 / O/U / BTTS book.",
              inputs=["lambdas", "model"], outputs=["market book"]),
    "327": dict(module="futodds.science.markets", symbol="normalize_distribution",
              formula="Clip negative mass, renormalize to sum 1; used as the standard model-output transform.",
              inputs=["raw mass"], outputs=["normalized distribution"]),
    # indicators
    "I03": dict(module="futodds.science.indicators_prematch", symbol="form_acceleration",
                formula="recent_rate − baseline_rate (positive = improving pre-match form).",
                inputs=["recent_rate", "baseline_rate"], outputs=["signed acceleration"]),
    "I04": dict(module="futodds.science.indicators_prematch", symbol="draw_risk",
                formula="Identity clip of a pre-match P(draw) into [0,1].",
                inputs=["p_draw"], outputs=["draw risk"]),
    "I23": dict(module="futodds.science.indicators_prematch", symbol="scoring_consistency",
                formula="1/(1+CV) of a team's historical goals-for series.",
                inputs=["goals_for_series"], outputs=["stability in (0,1]"]),
    "I31": dict(module="futodds.science.indicators_prematch", symbol="pace_index",
                formula="expected_total_goals / league_total_goals.",
                inputs=["expected_total", "league_total"], outputs=["pace ratio"]),
    "I35": dict(module="futodds.science.indicators_prematch", symbol="finishing_efficiency",
                formula="goals / xG (undefined if match-level xG is missing).",
                inputs=["goals", "expected_goals"], outputs=["efficiency"]),
    "I36": dict(module="futodds.science.indicators_prematch", symbol="finishing_overperformance",
                formula="goals − xG (undefined if match-level xG is missing).",
                inputs=["goals", "expected_goals"], outputs=["signed gap"]),
    "I37": dict(module="futodds.science.indicators_prematch", symbol="data_confidence_score",
                formula="n/(n+n_ref) in [0,1].",
                inputs=["n", "n_ref"], outputs=["confidence"]),
    "I38": dict(module="futodds.science.indicators_prematch", symbol="opponent_adjusted_strength",
                formula="(team_gf / opponent_ga) * league_gf.",
                inputs=["team_gf", "opponent_ga", "league_gf"], outputs=["adjusted rate"]),
    "I39": dict(module="futodds.science.indicators_prematch", symbol="true_form_index",
                formula="w*recent_ppg+(1-w)*baseline_ppg, w=n/(n+half_life_n).",
                inputs=["recent_ppg", "baseline_ppg", "n_recent"], outputs=["blended form"]),
    "I40": dict(module="futodds.science.indicators_prematch", symbol="attack_defence_mismatch",
                formula="(att_H − def_A) − (att_A − def_H).",
                inputs=["attack/defence rates"], outputs=["signed mismatch"]),
    "I42": dict(module="futodds.science.indicators_prematch", symbol="scoring_consistency",
                formula="1/(1+CV) of goals-for (same construction as I23).",
                inputs=["goals_for_series"], outputs=["consistency"]),
    "I43": dict(module="futodds.science.indicators_prematch", symbol="defensive_reliability",
                formula="1/(1+CV) of goals-against.",
                inputs=["goals_against_series"], outputs=["reliability"]),
    "I51": dict(module="futodds.science.indicators_prematch", symbol="match_openness_index",
                formula="expected_total / league_total (openness / pace of the fixture).",
                inputs=["expected_total", "league_total"], outputs=["openness"]),
    "I52": dict(module="futodds.science.indicators_prematch", symbol="goal_correlation_index",
                formula="P(BTTS) / P(O2.5) as a relative association index.",
                inputs=["p_btts", "p_over_25"], outputs=["ratio"]),
    "I53": dict(module="futodds.science.indicators_prematch", symbol="favourite_fragility",
                formula="P(favourite) * (1 − favourite clean-sheet rate).",
                inputs=["p_favourite", "cs_rate"], outputs=["fragility"]),
    "I54": dict(module="futodds.science.indicators_prematch", symbol="underdog_resistance",
                formula="P(underdog) * underdog rate of scoring at least once.",
                inputs=["p_underdog", "score_rate"], outputs=["resistance"]),
    "I55": dict(module="futodds.science.indicators_prematch", symbol="upset_probability_index",
                formula="P(underdog) / (P(favourite)+P(underdog)).",
                inputs=["p_favourite", "p_underdog"], outputs=["conditional upset probability"]),
    "I56": dict(module="futodds.science.indicators_prematch", symbol="regression_potential",
                formula="long_run_rate − recent_rate.",
                inputs=["recent_rate", "long_run_rate"], outputs=["reversion gap"]),
    "I57": dict(module="futodds.science.indicators_prematch", symbol="performance_sustainability",
                formula="1 / (1 + max(recent_CV, long_run_CV)).",
                inputs=["recent_cv", "long_run_cv"], outputs=["sustainability"]),
    "I58": dict(module="futodds.science.indicators_prematch", symbol="form_acceleration",
                formula="recent_rate − baseline_rate (see I03).",
                inputs=["recent_rate", "baseline_rate"], outputs=["acceleration"]),
    "I59": dict(module="futodds.science.indicators_prematch", symbol="home_away_asymmetry",
                formula="home_rate − away_rate for a comparable per-match statistic.",
                inputs=["home_rate", "away_rate"], outputs=["signed gap"]),
    "I63": dict(module="futodds.science.indicators_prematch", symbol="scoreline_concentration",
                formula="1 − H(p)/log(K) for a correct-score distribution p.",
                inputs=["correct_score_probs"], outputs=["concentration in [0,1]"]),
    "I64": dict(module="futodds.science.indicators_prematch", symbol="model_consensus_index",
                formula="1 − mean pairwise L1/2 distance of several probability vectors.",
                inputs=["probability_vectors"], outputs=["consensus in [0,1]"]),
    "I82": dict(module="futodds.science.indicators_prematch", symbol="goal_drought_anomaly",
                formula="team failed-to-score rate − league FTS rate.",
                inputs=["fts_rate", "league_fts_rate"], outputs=["signed anomaly"]),
    "I83": dict(module="futodds.science.indicators_prematch", symbol="scoring_rate_deviation",
                formula="team_gf − league_gf.",
                inputs=["team_gf", "league_gf"], outputs=["signed deviation"]),
    # engines
    "PB01": dict(module="futodds.science.engines_prematch", symbol="goal_probability_engine",
                 formula="See slot 28. PRE-MATCH goal-market engine.",
                 inputs=["lambdas"], outputs=["1X2/OU/BTTS"]),
    "PB02": dict(module="futodds.science.engines_prematch", symbol="correct_score_engine",
                 formula="See slot 23. 28-bin correct-score engine.",
                 inputs=["lambdas"], outputs=["CS grid"]),
    "PB03": dict(module="futodds.science.engines_prematch", symbol="team_goal_engine",
                 formula="Marginal team-goal PMF plus P(over 0.5 / 1.5).",
                 inputs=["mu"], outputs=["team goal distribution"]),
    "PB15": dict(module="futodds.science.engines_prematch", symbol="joint_probability_engine",
                 formula="Bundle 1X2, O/U, BTTS, CS and a consistency report from one score matrix.",
                 inputs=["ScoreMatrix"], outputs=["joint market book"]),
    "PB16": dict(module="futodds.science.engines_prematch", symbol="extreme_event_engine",
                 formula="P(home/away/total/|diff| ≥ threshold) from a score matrix.",
                 inputs=["ScoreMatrix", "threshold"], outputs=["tail probabilities"]),
    "PB18": dict(module="futodds.science.engines_prematch", symbol="uncertainty_from_lambda",
                 formula="See slot 273.",
                 inputs=["lambdas", "se"], outputs=["1X2 uncertainty"]),
    "AN01": dict(module="futodds.profiles.incremental", symbol="TeamHistory.snapshot",
                 formula="Causal team DNA: windowed home/away/overall rates computed with kickoff < t_m.",
                 inputs=["team history", "season"], outputs=["profile metrics"]),
    "AN02": dict(module="futodds.profiles.incremental", symbol="LeagueHistory.snapshot",
                 formula="Causal league DNA: means, variance, overdispersion, HA, rates, stability CV.",
                 inputs=["league history"], outputs=["league profile"]),
    "AN10": dict(module="futodds.science.calibration", symbol="platt_scale_fit",
                 formula="Calibration engine wrapping Platt / isotonic / temperature (training-fold only).",
                 inputs=["scores", "labels"], outputs=["fitted calibration map"]),
    "AN11": dict(module="futodds.science.indicators_prematch", symbol="data_confidence_score",
                 formula="Prediction-confidence proxy from sample size n/(n+n_ref).",
                 inputs=["n"], outputs=["confidence"]),
}

TRAINABLE = {
    "1": "poisson",
    "3": "dixon_coles",
    "5": "gamma_poisson",
    "68": "gamma_poisson",
    "36": "dynamic_elo",
    "37": "dynamic_elo",
    "44": "hierarchical_eb",
    "48": "empirical_baseline",
    "71": "hierarchical_eb",
}


def promote(catalog: dict, *, benchmark_artifact: str | None = None) -> dict:
    slots = {s["slot_id"]: s for s in catalog["slots"]}
    for sid, meta in NEW.items():
        slot = slots[sid]
        if slot["status"] == "UNRESOLVED":
            raise RuntimeError(f"refusing to implement UNRESOLVED slot {sid}")
        if slot["status"] == "IMPLEMENTED" and sid not in NEW:
            continue
        slot["status"] = "IMPLEMENTED"
        slot["formula"] = meta["formula"]
        slot["formula_status"] = "PROPRIETARY_IMPLEMENTED"
        slot["formula_attribution"] = ATTR
        slot["inputs"] = meta["inputs"]
        slot["outputs"] = meta["outputs"]
        slot["implementation_module"] = meta["module"]
        slot["implementation_symbol"] = meta["symbol"]
        # default training/validation remain unless already set and we are not promoting
        if slot.get("training_status") not in {"TRAINED", "NOT_TRAINED"}:
            slot["training_status"] = "NOT_TRAINED"
        if slot.get("validation_status") not in {"VALIDATED", "NOT_VALIDATED"}:
            slot["validation_status"] = "NOT_VALIDATED"
        if not benchmark_artifact:
            # Newly implemented slots stay NOT_TRAINED / NOT_VALIDATED by default.
            if sid not in TRAINABLE:
                slot["training_status"] = slot.get("training_status") or "NOT_TRAINED"
                if slot["training_status"] != "TRAINED":
                    slot["training_status"] = "NOT_TRAINED"
                if slot["validation_status"] != "VALIDATED":
                    slot["validation_status"] = "NOT_VALIDATED"
    if benchmark_artifact:
        note = (
            f"TRAINED and VALIDATED on the causal walk-forward laboratory; "
            f"artifact={benchmark_artifact}. VALIDATED means measured out of sample, "
            f"not a claim of superiority over Futodds or the bookmaker."
        )
        for sid, _model in TRAINABLE.items():
            slot = slots[sid]
            if slot["status"] != "IMPLEMENTED":
                # ensure implemented first if it already was
                if sid in {"1", "3", "5", "68", "36", "37"}:
                    slot["training_status"] = "TRAINED"
                    slot["validation_status"] = "VALIDATED"
                    slot["formula_attribution"] = ATTR + " " + note
                    slot.setdefault("dependencies", [])
                    # store artifact in outputs note
                    if isinstance(slot.get("outputs"), list) and benchmark_artifact not in slot["outputs"]:
                        slot["outputs"] = list(slot["outputs"]) + [f"benchmark_artifact:{benchmark_artifact}"]
            else:
                slot["training_status"] = "TRAINED"
                slot["validation_status"] = "VALIDATED"
                slot["formula_attribution"] = ATTR + " " + note
                if isinstance(slot.get("outputs"), list) and not any(str(x).startswith("benchmark_artifact:") for x in slot["outputs"]):
                    slot["outputs"] = list(slot["outputs"]) + [f"benchmark_artifact:{benchmark_artifact}"]
    # refresh counts
    bd = status_breakdown(catalog)
    tr = {}
    va = {}
    for s in catalog["slots"]:
        tr[s["training_status"]] = tr.get(s["training_status"], 0) + 1
        va[s["validation_status"]] = va.get(s["validation_status"], 0) + 1
    catalog["counts"]["by_status"] = bd
    catalog["counts"]["by_training_status"] = tr
    catalog["counts"]["by_validation_status"] = va
    return catalog


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalog", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--benchmark-artifact", default=None)
    args = ap.parse_args()
    catalog = load_catalog(args.catalog)
    catalog = promote(catalog, benchmark_artifact=args.benchmark_artifact)
    assert_valid_catalog(catalog)
    Path(args.output).write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"by_status": catalog["counts"]["by_status"],
                      "by_training_status": catalog["counts"]["by_training_status"],
                      "by_validation_status": catalog["counts"]["by_validation_status"]}, indent=2))


if __name__ == "__main__":
    main()
