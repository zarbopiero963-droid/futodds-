"""Audit whether historical Futodds `prob_*` columns are temporally legitimate.

A Futodds historical probability is labelled TEMPORALLY_VERIFIED only if we
can demonstrate it was produced before kickoff and not recalculated after
the result was known. Otherwise the label is TEMPORAL_STATUS_UNVERIFIED_CAVEAT.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from futodds.science.scoring import (
    expected_calibration_error,
    log_loss,
    mean_log_loss,
    sharpness,
)


def _entropy(p: np.ndarray) -> np.ndarray:
    p = np.clip(p, 1e-15, 1.0)
    p = p / p.sum(axis=1, keepdims=True)
    return -np.sum(p * np.log(p), axis=1)


def _has_1x2_prob(df: pd.DataFrame) -> pd.Series:
    return df["prob_home_win"].notna() & df["prob_draw"].notna() & df["prob_away_win"].notna()


def _has_1x2_odds(df: pd.DataFrame) -> pd.Series:
    return (
        (df["odds_ft_home"] > 1)
        & (df["odds_ft_draw"] > 1)
        & (df["odds_ft_away"] > 1)
        & df["odds_ft_home"].notna()
        & df["odds_ft_draw"].notna()
        & df["odds_ft_away"].notna()
    )


def audit_futodds_probabilities(
    matches: pd.DataFrame,
    *,
    team_profiles: pd.DataFrame | None = None,
) -> dict[str, Any]:
    """Return a structured temporal-legitimacy audit (no API calls)."""
    df = matches
    n = len(df)
    has_p = _has_1x2_prob(df)
    has_score = df["home_goals"].notna() & df["away_goals"].notna()
    is_ft = df["status"] == "FT"
    is_ns = df["status"] == "NS"
    is_post = df["status"].isin(["POSTPONED", "POSTP"])
    is_cancel = df["status"].isin(["CANCELLED", "CANCELED", "CANCL"])

    # Missingness table by status
    by_status = []
    for status, sub in df.groupby("status", dropna=False):
        hp = _has_1x2_prob(sub)
        hs = sub["home_goals"].notna() & sub["away_goals"].notna()
        by_status.append(
            {
                "status": str(status),
                "n": int(len(sub)),
                "prob_1x2_rate": float(hp.mean()) if len(sub) else float("nan"),
                "score_rate": float(hs.mean()) if len(sub) else float("nan"),
                "prob_given_score": float(hp[hs].mean()) if hs.any() else float("nan"),
                "prob_given_no_score": float(hp[~hs].mean()) if (~hs).any() else float("nan"),
            }
        )

    # Sharpness / entropy of Futodds 1X2 on NS (no result) vs FT (result present)
    def _pmat(sub: pd.DataFrame) -> np.ndarray:
        m = sub.loc[_has_1x2_prob(sub), ["prob_home_win", "prob_draw", "prob_away_win"]].to_numpy(dtype=float)
        m = np.clip(m, 0, None)
        s = m.sum(axis=1, keepdims=True)
        s[s <= 0] = 1.0
        return m / s

    p_ns = _pmat(df[is_ns])
    p_ft = _pmat(df[is_ft])
    p_post = _pmat(df[is_post])
    sharpness_ns = float(sharpness(p_ns)) if p_ns.size else float("nan")
    sharpness_ft = float(sharpness(p_ft)) if p_ft.size else float("nan")
    sharpness_post = float(sharpness(p_post)) if p_post.size else float("nan")
    ent_ns = float(_entropy(p_ns).mean()) if p_ns.size else float("nan")
    ent_ft = float(_entropy(p_ft).mean()) if p_ft.size else float("nan")
    ent_post = float(_entropy(p_post).mean()) if p_post.size else float("nan")

    # Mean P(home) similarity
    mean_p_home_ns = float(p_ns[:, 0].mean()) if p_ns.size else float("nan")
    mean_p_home_ft = float(p_ft[:, 0].mean()) if p_ft.size else float("nan")

    # On postponed matches, look at probability concentration (max p)
    post_max = float(p_post.max(axis=1).mean()) if p_post.size else float("nan")
    ft_max = float(p_ft.max(axis=1).mean()) if p_ft.size else float("nan")
    ns_max = float(p_ns.max(axis=1).mean()) if p_ns.size else float("nan")

    # Calibration / log-loss of Futodds vs bookmaker on FT + scores + both sources
    from futodds.science.scoring import devig_shin

    ft_eval = df[is_ft & has_score & has_p].copy()
    y = np.where(ft_eval["home_goals"] > ft_eval["away_goals"], 0, np.where(ft_eval["home_goals"] == ft_eval["away_goals"], 1, 2))
    p_fo = ft_eval[["prob_home_win", "prob_draw", "prob_away_win"]].to_numpy(dtype=float)
    p_fo = np.clip(p_fo, 0, None)
    p_fo = p_fo / p_fo.sum(axis=1, keepdims=True)
    ll_fo = float(mean_log_loss(p_fo, y))
    # ECE on P(home)
    y_home = (y == 0).astype(float)
    ece_fo_home = float(expected_calibration_error(p_fo[:, 0], y_home))

    odds_mask = _has_1x2_odds(ft_eval)
    ll_bk = float("nan")
    ll_delta = float("nan")
    n_common = int(odds_mask.sum())
    if n_common > 0:
        odds = ft_eval.loc[odds_mask, ["odds_ft_home", "odds_ft_draw", "odds_ft_away"]].to_numpy(dtype=float)
        p_bk = np.vstack([devig_shin(row)["probabilities"] for row in odds])
        y2 = y[odds_mask.to_numpy()]
        p_fo2 = p_fo[odds_mask.to_numpy()]
        ll_bk = float(mean_log_loss(p_bk, y2))
        ll_fo2 = float(mean_log_loss(p_fo2, y2))
        ll_delta = ll_fo2 - ll_bk  # negative => Futodds sharper/better

    # Suspicious "near-clairvoyant" log-loss threshold: a well-calibrated
    # football 1X2 market typically sits around 0.95-1.05 nats. Values << 0.7
    # would be extraordinary and suggest leakage.
    clairvoyant_flag = bool(ll_fo < 0.70) if math.isfinite(ll_fo) else False

    # Vendor pre-match averages vs leak-free profiles (optional)
    vendor_section: dict[str, Any] = {
        "note": "vendor_home_gf_avg / vendor_home_games_used live on the same end-of-day CSV row as the result, so they cannot be proven pre-kickoff from file timing alone."
    }
    if team_profiles is not None and "vendor_home_gf_avg" in df.columns:
        # Compare vendor n and gf to our pre-match full_history overall for the home team.
        ev = df[is_ft & has_score & df["is_eval_eligible"]].copy() if "is_eval_eligible" in df.columns else df[is_ft & has_score]
        prof = team_profiles
        if {"row_id", "team_role", "window", "venue_split", "n", "gf_mean"}.issubset(prof.columns):
            hp = prof[(prof["team_role"] == "home") & (prof["window"] == "full_history") & (prof["venue_split"] == "overall")]
            merged = ev.merge(hp[["row_id", "n", "gf_mean"]], on="row_id", how="left", suffixes=("", "_ours"))
            both = merged[merged["vendor_home_games_used"].notna() & merged["n"].notna() & merged["vendor_home_gf_avg"].notna()]
            if len(both):
                n_diff = (both["vendor_home_games_used"] - both["n"]).to_numpy(dtype=float)
                vendor_section.update(
                    {
                        "n_compared": int(len(both)),
                        "mean_vendor_n_minus_our_prematch_n": float(np.nanmean(n_diff)),
                        "median_vendor_n_minus_our_prematch_n": float(np.nanmedian(n_diff)),
                        "share_vendor_n_equals_our_n": float(np.mean(np.isclose(n_diff, 0, atol=0.51))),
                        "share_vendor_n_equals_our_n_plus_1": float(np.mean(np.isclose(n_diff, 1.0, atol=0.51))),
                        "interpretation": (
                            "If vendor_n == our_prematch_n + 1 substantially more often than chance, "
                            "vendor averages likely include the current match (feature leakage). "
                            "This does not by itself prove that prob_* were recalculated."
                        ),
                    }
                )

    # File-timing argument: each row comes from a daily CSV named after the
    # calendar day and already contains final scores for FT matches. We do
    # not have a pre-kickoff snapshot of the same row.
    source_members = df["source_member"].nunique() if "source_member" in df.columns else None

    evidence = {
        "probs_exist_on_unplayed_NS_at_similar_coverage": {
            "ns_prob_rate": float(has_p[is_ns].mean()) if is_ns.any() else float("nan"),
            "ft_prob_rate": float(has_p[is_ft].mean()) if is_ft.any() else float("nan"),
            "mean_p_home_ns": mean_p_home_ns,
            "mean_p_home_ft": mean_p_home_ft,
            "entropy_ns": ent_ns,
            "entropy_ft": ent_ft,
            "sharpness_ns": sharpness_ns,
            "sharpness_ft": sharpness_ft,
            "comment": "Similar coverage and sharpness on NS vs FT is consistent with pre-match probabilities existing independently of scores, but does not prove FT-row probabilities were frozen at kickoff.",
        },
        "postponed_probability_concentration": {
            "n_postponed": int(is_post.sum()),
            "mean_max_prob_postponed": post_max,
            "mean_max_prob_ft": ft_max,
            "mean_max_prob_ns": ns_max,
            "comment": "A sharp jump in concentration on postponed/unplayed rows would be a red flag; we compare mean max-probability.",
        },
        "missingness_by_status": by_status,
        "scoring_vs_bookmaker": {
            "n_ft_with_futodds_probs_and_scores": int(len(ft_eval)),
            "n_common_with_bookmaker": n_common,
            "futodds_log_loss_1x2": ll_fo,
            "bookmaker_shin_log_loss_1x2": ll_bk,
            "futodds_minus_bookmaker_log_loss": ll_delta,
            "futodds_ece_home": ece_fo_home,
            "clairvoyant_log_loss_flag": clairvoyant_flag,
            "comment": "A Futodds log-loss far below a sharp bookmaker (or < 0.70 nats) would suggest possible post-kickoff information. A modest gap is not proof of either leakage or legitimacy.",
        },
        "vendor_averages_vs_leakfree_profiles": vendor_section,
        "file_timing": {
            "distinct_source_members": source_members,
            "comment": "Daily CSVs that already contain FT scores are end-of-day (or later) dumps. A single snapshot per match cannot prove the stored prob_* values were the last pre-kickoff values.",
        },
    }

    # Verdict: we cannot prove pre-kickoff legitimacy from a single end-of-day row.
    verdict = "TEMPORAL_STATUS_UNVERIFIED_CAVEAT"
    reasons = [
        "Each match appears in a single daily CSV that already carries the official result for FT rows; there is no dated pre-kickoff snapshot of the same probability vector.",
        "Probabilities also appear on NS / postponed rows (supporting the existence of a pre-match feed) and NS vs FT sharpness is similar, but this only shows that *some* probabilities are issued without a result, not that the FT-row values were frozen at kickoff.",
        "Therefore Futodds historical probabilities are used as a benchmark with an explicit TEMPORAL_STATUS_UNVERIFIED_CAVEAT and are not labelled TEMPORALLY_VERIFIED.",
    ]

    return {
        "schema": "FUTODDS_TEMPORAL_AUDIT/v1",
        "verdict": verdict,
        "reasons": reasons,
        "n_rows": n,
        "evidence": evidence,
    }


def write_audit(audit: dict[str, Any], path: str | Path) -> None:
    Path(path).write_text(json.dumps(audit, indent=2, default=str), encoding="utf-8")
