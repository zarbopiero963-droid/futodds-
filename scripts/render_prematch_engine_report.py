#!/usr/bin/env python3
"""Render docs/engines/PREMATCH_ENGINE_RESULTS.md from the JSON/CSV written by
scripts/train_prematch_engines.py (no recomputation)."""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "docs" / "engines"
TOP5 = ["England / Premier League", "Spain / La Liga", "Italy / Serie A", "Germany / Bundesliga", "France / Ligue 1"]
KEY_MODELS = ["ENGINE_stack", "ENGINE_per_league", "dixon_coles+raw", "dynamic_elo+raw", "bookmaker_shin",
              "market_proportional", "futodds_original"]
LABEL = {"ENGINE_stack": "**ENGINE_stack** (per-league log-linear pool)", "ENGINE_per_league": "**ENGINE_per_league** (league calibration + selection)",
         "bookmaker_shin": "Benchmark V2 bookmaker_shin", "market_proportional": "de-vigged market (proportional)",
         "futodds_original": "Futodds vendor"}


def f4(x: float) -> str:
    return f"{x:.4f}"


def main() -> None:
    s = json.loads((OUT / "prematch_engine_results.json").read_text())
    rows = list(csv.DictReader((OUT / "prematch_engine_league_market_model.csv").open()))
    meta = s["meta"]
    L: list[str] = []
    a = L.append
    a("# PRE-MATCH engines: per-league walk-forward training, calibration and comparison")
    a("")
    a(f"Generated: **{meta['generated']}**. Status: **PRELIMINARY ENGINEERING RESULTS**. No scientific certification, "
      "no claim of superiority, no real-money use.")
    a("")
    a("## Design")
    a("")
    a("- **Inputs (pre-kickoff only).**")
    a("  - Engines use the six Benchmark V2 lab models (`empirical_baseline`, `poisson`, `dixon_coles`, `dynamic_elo`, "
      "`gamma_poisson`, `hierarchical_eb`).")
    a("  - These models are built only from results that became available before each prediction cut-off: "
      "kick-off + 150 min, conservative and not verified.")
    a("  - The base predictions come from the read-only, sha256-pinned PL-16 V2 records "
      f"(`{meta['v2_records_sha256'][:16]}…`).")
    a("- **Features that are not used.**")
    a("  - No goals, HT scores, corners or status of the predicted match.")
    a("  - No vendor (Futodds) probabilities or vendor averages, whose temporal status is unverified.")
    a("  - No bookmaker odds. The CSV odds carry **no pre-kickoff timestamp**, so they are **comparators only** "
      f"(`odds_used_as_features={meta['odds_used_as_features']}`).")
    a("- **Chronological walk-forward OOS.**")
    a("  - Refits happen monthly. For month *m* with first cut-off *t0*, every fit and every model choice reads "
      "only outcomes with `result_available_at < t0`.")
    a(f"  - Warm-up: {meta['warmup']}. Scored window: {meta['eval_window']}.")
    a("- **Calibrators.** These are fitted per league when the league has at least 300 past rows; otherwise they are "
      "pooled across leagues on past rows.")
    a("  - Platt: one-vs-rest for 1X2.")
    a("  - Isotonic: weighted PAV.")
    a("  - Temperature.")
    a("  - Correct score: raw and temperature only.")
    a("- **Engines.**")
    a("  - `ENGINE_per_league`: per league, pick the (model, calibrator) with the lowest past OOS log-loss; "
      "the pooled choice applies when the league has fewer than 200 past rows.")
    a("  - `ENGINE_stack`: per-league log-linear pool of the six lab models, with non-negative weights and class "
      "biases fitted by L-BFGS-B. It is pooled across leagues when a league has fewer than 1000 past rows. "
      "The thresholds were fixed before scoring.")
    a("  - Base predictions exist only from 2025-06, so league histories are short. Most ENGINE_stack fits are "
      "therefore pooled; the per-league count is reported under each market. ENGINE_per_league calibrates per league "
      "far more often.")
    a("- **Same matched sample.** Within each market, every model and comparator is scored on the **identical rows**: "
      "every row where the engines, all 24 model×calibrator variants, Benchmark V2 Shin, the proportional de-vig and "
      "Futodds all have a probability.")
    a("  - Correct score has no market or vendor comparator, so only lab models are compared there.")
    a("- **Metrics.**")
    a("  - Log-loss, and Brier summed over classes.")
    a("  - ECE (10 uniform bins): positive class for binary markets, mean one-vs-rest for 1X2, top-label for correct score.")
    a("  - Δ log-loss uses a calendar-day block bootstrap 95% CI.")
    a("- **Leakage tests.** `tests/leakage/test_engine_leakage.py` covers:")
    a("  - outcome and forecast perturbation after *t*, which leaves every earlier prediction bit-identical;")
    a("  - an input whitelist enforced by AST;")
    a("  - comparators that cannot change any engine output;")
    a("  - availability strictly after cut-off;")
    a("  - a training script that feeds only lab models.")
    a("")
    a("## Results, all leagues (same matched sample per market)")
    for mk, v in s["markets"].items():
        g = v["groups"]["ALL"]
        a("")
        a(f"### {mk}: matched n = {v['n_matched']} (eligible scored rows {v['data_gaps']['eligible_eval_rows']})")
        a("")
        a("| Model | n | Log-loss | Brier | ECE |")
        a("|---|---:|---:|---:|---:|")
        for name in sorted(g, key=lambda x: g[x]["log_loss"]):
            if name in KEY_MODELS or name.endswith("+platt") or name.endswith("+isotonic") or name.endswith("+temperature") or name.endswith("+raw"):
                m = g[name]
                a(f"| {LABEL.get(name, name)} | {m['n']} | {f4(m['log_loss'])} | {f4(m['brier'])} | {f4(m['ece'])} |")
        a("")
        a("Δ log-loss (engine − reference; negative = engine better), day-block bootstrap 95% CI:")
        a("")
        for k, d in v["deltas_ALL"].items():
            a(f"- `{k}`: {d['delta']:+.4f} [{d['low']:+.4f}, {d['high']:+.4f}] ({d['n_days']} days)")
        top = list(v["engine_choices"].items())[:3]
        a(f"- ENGINE_per_league most frequent choices: {', '.join(f'`{c}` ({n})' for c, n in top)}.")
        if v.get("stack_pooled_weights_last_month"):
            w = ", ".join(f"{k}={x}" for k, x in v["stack_pooled_weights_last_month"].items())
            a(f"- ENGINE_stack pooled weights, last month: {w}. League-specific stack fits, total over all months: "
              f"{v['stack_league_fits_total']}.")
    a("")
    a("## Top-5 leagues (same matched sample within each league × market)")
    by = defaultdict(dict)
    for r in rows:
        by[(r["market"], r["league"])][r["model"]] = r
    for mk in s["markets"]:
        a("")
        a(f"### {mk}")
        a("")
        a("| League | n | " + " | ".join(KEY_MODELS) + " |")
        a("|---|---:|" + "---:|" * len(KEY_MODELS))
        for lg in TOP5:
            d = by.get((mk, lg))
            if not d:
                a(f"| {lg} | below reporting threshold (<300 matched rows) |" + " |" * (len(KEY_MODELS) - 1))
                continue
            n = next(iter(d.values()))["n"]
            a(f"| {lg} | {n} | " + " | ".join(f4(float(d[m]['log_loss'])) if m in d else "n/a" for m in KEY_MODELS) + " |")
    a("")
    a("Values are log-loss. Brier and ECE for every league × market × model are in "
      "`prematch_engine_league_market_model.csv`.")
    a("")
    a("## League scoreboard (leagues reported separately, ≥300 matched rows)")
    a("")
    a("| Market | Leagues | ENGINE_stack < Futodds | ENGINE_stack < Shin | ENGINE_stack < de-vig | ENGINE_stack < best raw V2 lab model |")
    a("|---|---:|---:|---:|---:|---:|")
    for mk, v in s["markets"].items():
        lg = [k for k in v["groups"] if k != "ALL" and not k.startswith("OTHER")]
        def wins(ref: str) -> str:
            if not lg or ref not in v["groups"][lg[0]]:
                return "n/a"
            return str(sum(v["groups"][x]["ENGINE_stack"]["log_loss"] < v["groups"][x][ref]["log_loss"] for x in lg))
        best_raw = sum(v["groups"][x]["ENGINE_stack"]["log_loss"] < min(m["log_loss"] for k2, m in v["groups"][x].items()
                                                                     if k2.endswith("+raw")) for x in lg)
        a(f"| {mk} | {len(lg)} | {wins('futodds_original')} | {wins('bookmaker_shin')} | {wins('market_proportional')} | {best_raw} |")
    a("")
    a("## Data gaps and sample sizes")
    a("")
    for mk, v in s["markets"].items():
        g = v["data_gaps"]
        miss = {k.replace("missing_", ""): n for k, n in g.items() if k.startswith("missing_") and n}
        a(f"- **{mk}**: {g['eligible_eval_rows']} scored rows, {g['matched_rows']} matched. "
          f"Rows missing each comparator (counts overlap): {miss if miss else 'none'}.")
    a("- **Corners.** The CSVs hold corner counts, but no corner odds, no vendor corner probabilities and no V2 lab "
      "corner model, so corners are not evaluated.")
    a("- **Cards and Asian handicap.** Not present in the CSVs; not evaluated.")
    a("- **Odds timestamps.** No pre-kickoff timestamp exists, so odds are excluded from features "
      "(owner rule t462u) and used only as comparators. Shin and the proportional de-vig may embed "
      "closing-line information that the engines never see.")
    a(f"- **Futodds.** {meta['futodds_temporal_status']}.")
    a("- **Result availability.** Estimated as kick-off + 150 min (conservative, not verified).")
    a("")
    a("## Reading (generated from the CIs above; preliminary, historical CSV data only)")
    a("")
    for mk, v in s["markets"].items():
        parts = []
        for k, d in v["deltas_ALL"].items():
            if not k.startswith("ENGINE_stack_minus_"):
                continue
            ref = k.replace("ENGINE_stack_minus_", "")
            verdict = "better" if d["high"] < 0 else ("worse" if d["low"] > 0 else "not distinguishable")
            parts.append(f"{verdict} than `{ref}` ({d['delta']:+.4f})")
        a(f"- **{mk}**: ENGINE_stack is " + "; ".join(parts) + ".")
    a("- The engines use history-only pre-kickoff information. Any remaining gap to the market reflects information "
      "the CSVs cannot certify as pre-kickoff, such as timestamped odds or line-ups. That is a data question, "
      "not a formula question.")
    a("")
    a("Reproduce: `python scripts/train_prematch_engines.py && python scripts/render_prematch_engine_report.py` "
      f"(runtime ≈ {meta['runtime_s']:.0f}s after the cache is built).")
    (OUT / "PREMATCH_ENGINE_RESULTS.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
