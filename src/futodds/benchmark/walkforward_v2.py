"""Benchmark V2 walk-forward with a temporal availability queue (GATE 1, 3, 5).

Differences versus V1 (``futodds.benchmark.walkforward``):

- Results are ingested only when ``result_available_at_utc <= prediction_cutoff_utc``.
- A min-heap queue processes RESULT events before PREDICT events at a
  tied timestamp (inclusive availability rule).
- League and team state is keyed by canonical ``league_id`` /
  ``team_id_*`` (never by the raw competition name alone).
- Certified history/eval excludes unresolved and conflicting collisions
  (GATE 4); all original rows remain on the frame.
- Availability timestamps are tagged ``AVAILABILITY_ESTIMATED_CONSERVATIVE``
  unless a verified publication time is supplied. They are not claimed
  as verified.
- Monthly refits of rho / overdispersion / Elo draw calibration use only
  results already ingested at the refit instant, stamped with the cutoff
  time (not ``Timestamp.now()``).

The laboratory models themselves (Poisson, Dixon-Coles, Elo, …) use the
same formulas as V1. Score matrices are expanded in a vectorized NumPy
batch after the causal loop (bit-identical within 1e-12 to ``predict_all``),
so that V1 vs V2 isolates the scientific corrections rather than a model rewrite.

Superiority over Futodds is never declared. Futodds historical
probabilities remain ``TEMPORAL_STATUS_UNVERIFIED_CAVEAT``.
"""

from __future__ import annotations

from datetime import date
from typing import Any, Callable

import pandas as pd

from futodds.benchmark.availability import (
    AVAILABILITY_DOCUMENTATION,
    DEFAULT_FT_LAG_MINUTES,
    attach_availability,
    is_ingestible_status,
)
from futodds.benchmark.temporal_queue import TemporalUpdateQueue, build_queue
from futodds.benchmark.walkforward import (
    BURN_IN_END,
    HEADLINE_MODELS,
    MODELS,
    OOS_END,
    OOS_START,
    LabState,
    _fit_alpha,
    _fit_rho,
    _outcome_bundle,
    update_state,
)
from futodds.benchmark.vectorized_expand import collect_predict_components, expand_components


# Independent temporal holdout: last three complete months of the V1 OOS
# window, reserved for evaluating V1-selected models without selection bias.
HOLDOUT_START = date(2026, 9, 1)
HOLDOUT_END = OOS_END  # 2026-11-26
SELECTION_OOS_END = date(2026, 8, 31)


def _utc(ts: Any) -> pd.Timestamp:
    t = pd.Timestamp(ts)
    if t.tzinfo is None:
        t = t.tz_localize("UTC")
    else:
        t = t.tz_convert("UTC")
    return t


def _utc_date(ts: Any) -> date:
    return _utc(ts).date()


def _period_label(d: date) -> str:
    if d < OOS_START:
        return "burn_in"
    if d > OOS_END:
        return "after_oos"
    if HOLDOUT_START <= d <= HOLDOUT_END:
        return "independent_holdout"
    return "oos_pre_holdout"


def _with_canonical_lab_keys(row: dict[str, Any]) -> dict[str, Any]:
    """Point LabState at canonical league_id / team_id (already on home_key)."""
    out = dict(row)
    out["competition"] = str(row.get("league_id") or row.get("competition") or "")
    out["home_key"] = str(row.get("team_id_home") or row.get("home_key") or "")
    out["away_key"] = str(row.get("team_id_away") or row.get("away_key") or "")
    return out


def prepare_walkforward_frame(
    certified: pd.DataFrame,
    *,
    baseline_minutes: int = DEFAULT_FT_LAG_MINUTES,
    policy: str = "lag",
    decision_lead_seconds: int = 0,
) -> pd.DataFrame:
    """Attach availability; a positive lead moves only the decision timestamp."""
    if type(decision_lead_seconds) is not int or not 0 <= decision_lead_seconds <= 86400:
        raise ValueError("Decision lead must be an integer in [0, 86400] seconds")
    recs = [attach_availability(r, baseline_minutes=baseline_minutes, policy=policy) for r in certified.to_dict("records")]
    out = pd.DataFrame.from_records(recs)
    out["prediction_cutoff_utc"] = pd.to_datetime(out["prediction_cutoff_utc"], utc=True)
    if decision_lead_seconds:
        out["fixture_kickoff_utc"] = out["prediction_cutoff_utc"].copy()
        out["prediction_cutoff_utc"] -= pd.Timedelta(seconds=decision_lead_seconds)
    out["result_available_at_utc"] = pd.to_datetime(out["result_available_at_utc"], utc=True)
    out["feature_available_at_utc"] = pd.to_datetime(out["feature_available_at_utc"], utc=True)
    out["kickoff_utc_date"] = out["prediction_cutoff_utc"].dt.strftime("%Y-%m-%d")
    out["iso_week"] = out["prediction_cutoff_utc"].dt.strftime("%G-W%V")
    return out


def run_walkforward_v2(
    prepared: pd.DataFrame,
    *,
    models: tuple[str, ...] = MODELS,
    store_all_models: bool = True,
    progress: Callable[[str], None] | None = None,
    stop_after_cutoff: pd.Timestamp | None = None,
    mutate_goals_after: pd.Timestamp | None = None,
    mutation_fn: Callable[[dict[str, Any]], None] | None = None,
    materialize_preds: bool = True,
    emit_timing_provenance: bool = False,
) -> dict[str, Any]:
    """Single availability-aware chronological pass.

    ``stop_after_cutoff``: if set, skip PREDICT events after this instant
    (RESULT events up to the same instant are still ingested). Used for
    cheaper perturbation reruns.

    ``mutate_goals_after`` + ``mutation_fn``: apply ``mutation_fn`` to
    rows whose ``result_available_at_utc`` is strictly after the mutation
    threshold, *before* they are ingested. Predictions at cutoffs ``<=``
    the threshold must be bit-identical to an unmutated run.

    ``emit_timing_provenance`` requires an explicit positive decision lead.
    It records an upper bound on the result availability in the base
    model state, not vendor-published timestamps, calibrator provenance,
    a separately trained artifact digest or a deployment attestation.
    """
    state = LabState()
    recs = prepared.to_dict("records")
    n = len(recs)
    stored: list[dict[str, Any]] = []
    n_pred = 0
    n_ingest = 0
    n_unverified_ingested = 0
    last_ingested_availability = None
    if emit_timing_provenance:
        if "fixture_kickoff_utc" not in prepared:
            raise ValueError("Timing provenance requires a strict pre-kickoff frame")
        for r in recs:
            cutoff, kickoff, available = map(_utc, (
                r["prediction_cutoff_utc"], r["fixture_kickoff_utc"], r["result_available_at_utc"]))
            if not (cutoff < kickoff < available):
                raise ValueError("Invalid fixture timing: expected cutoff < kickoff < result")
    n_skipped_future_result_at_predict = 0
    pending_lams: dict[int, tuple[float, float] | None] = {}
    current_month = ""

    def include_result(row: dict[str, Any]) -> bool:
        return bool(row.get("is_history_eligible")) and is_ingestible_status(row.get("status"))

    def include_predict(row: dict[str, Any]) -> bool:
        return True

    queue = build_queue(recs, include_result=include_result, include_predict=include_predict)
    if progress:
        progress(f"queue built: {len(queue)} events from {n} rows")

    stop = _utc(stop_after_cutoff) if stop_after_cutoff is not None else None
    mut_after = _utc(mutate_goals_after) if mutate_goals_after is not None else None

    processed = 0
    for ev in queue.drain():
        processed += 1
        if stop is not None and ev.kind == "PREDICT" and ev.when > stop:
            continue
        if stop is not None and ev.kind == "RESULT" and ev.when > stop:
            continue
        row = recs[ev.index]
        if ev.kind == "RESULT":
            if mut_after is not None and _utc(row["result_available_at_utc"]) > mut_after:
                if mutation_fn is not None:
                    mutation_fn(row)
                else:
                    # Default deterministic mutation of unfinished-at-T results.
                    hg = int(row.get("home_goals") or 0)
                    ag = int(row.get("away_goals") or 0)
                    row["home_goals"] = (hg + 3) % 8
                    row["away_goals"] = (ag + 5) % 8
            lab = _with_canonical_lab_keys(row)
            t_obs = _utc(row.get("kickoff") or row["prediction_cutoff_utc"])
            update_state(state, lab, t_obs, pending_lams.pop(ev.index, None))
            n_ingest += 1
            if emit_timing_provenance:
                last_ingested_availability = ev.when
                n_unverified_ingested += not bool(row.get("availability_is_verified", False))
            continue

        # PREDICT
        t = _utc(row["prediction_cutoff_utc"])
        ym = t.strftime("%Y-%m")
        if ym != current_month:
            if current_month != "":
                maybe_refit_v2(state, current_month, t)
            current_month = ym
        lab = _with_canonical_lab_keys(row)
        d = _utc_date(t)
        need_full = bool(row.get("is_certified_eval") or row.get("is_eval_eligible")) and (OOS_START <= d <= OOS_END)
        if need_full:
            # Causal pass only: lambdas / Elo / empirical / odds. Score
            # matrices are expanded in a vectorized batch after the loop.
            comp = collect_predict_components(state, lab, t)
            pred_lams = (float(comp["lam_h"]), float(comp["lam_a"]))
            yb = _outcome_bundle(lab)
            stored.append(
                {
                    "row_id": int(row.get("row_id") if row.get("row_id") is not None else ev.index),
                    "year_month": ym,
                    "competition": str(row.get("competition") or ""),
                    "country": str(row.get("country") or ""),
                    "league_id": str(row.get("league_id") or ""),
                    "team_id_home": str(row.get("team_id_home") or ""),
                    "team_id_away": str(row.get("team_id_away") or ""),
                    "kickoff_utc_date": str(row.get("kickoff_utc_date") or t.strftime("%Y-%m-%d")),
                    "iso_week": str(row.get("iso_week") or t.strftime("%G-W%V")),
                    "block_id": str(row.get("kickoff_utc_date") or t.strftime("%Y-%m-%d")),
                    "period": _period_label(d),
                    "prediction_cutoff_utc": str(t.isoformat()),
                    "result_available_at_utc": str(_utc(row["result_available_at_utc"]).isoformat()),
                    "availability_tag": str(row.get("availability_tag") or ""),
                    "availability_is_verified": bool(row.get("availability_is_verified", False)),
                    "duplicate_class": str(row.get("duplicate_class") or ""),
                    "y": yb,
                    "_comp": comp,
                }
            )
            if emit_timing_provenance:
                if last_ingested_availability is not None and last_ingested_availability > t:
                    raise RuntimeError("Result availability exceeded decision cutoff")
                stored[-1]["timing_provenance"] = {
                    "fixture_kickoff_utc": _utc(row["fixture_kickoff_utc"]).isoformat(),
                    "base_state_max_result_availability_utc": (
                        last_ingested_availability.isoformat() if last_ingested_availability is not None else None),
                    "base_state_result_events": n_ingest,
                    "base_state_estimated_result_events": n_unverified_ingested,
                    "target_availability_is_verified": bool(row.get("availability_is_verified", False)),
                }
            n_pred += 1
        else:
            lh, la, _, _ = state.predict_lambdas(
                lab["home_key"], lab["away_key"], lab["competition"], t
            )
            pred_lams = (lh, la)
        # Store lambdas so the later RESULT event can feed DC / NB refits
        # with the pre-match prediction that was actually issued.
        if include_result(row):
            pending_lams[ev.index] = pred_lams
        if progress and processed % 50000 == 0:
            progress(f"processed {processed} events, n_pred={n_pred}, n_ingest={n_ingest}")

    # Silence unused (kept as a documented counter hook).
    _ = n_skipped_future_result_at_predict
    if stored and materialize_preds:
        if progress:
            progress(f"vectorized expand of {len(stored)} predictions")
        model_list = list(MODELS if store_all_models else models)
        expanded = expand_components([r["_comp"] for r in stored], models=model_list)
        for rec, preds in zip(stored, expanded):
            rec["preds"] = {m: preds[m] for m in models if m in preds}
            rec.pop("_comp", None)
    return {
        "schema": "FUTODDS_WALKFORWARD_BENCHMARK/v2",
        "records": stored,
        "n_oos_eval": n_pred,
        "n_ingested_results": n_ingest,
        "final_rho": state.rho,
        "final_alpha_nb": state.alpha_nb,
        "final_eb_k": state.eb_k,
        "final_elo_draw_base": state.elo_draw_base,
        "final_elo_mu_log_total": state.elo_mu_log_total,
        "n_teams_elo": len(state.elo),
        "half_life_days": 365.0,
        "burn_in_end": str(BURN_IN_END),
        "oos_start": str(OOS_START),
        "oos_end": str(OOS_END),
        "holdout_start": str(HOLDOUT_START),
        "holdout_end": str(HOLDOUT_END),
        "selection_oos_end": str(SELECTION_OOS_END),
        "availability": AVAILABILITY_DOCUMENTATION,
        "models": list(models),
        "headline_models": list(HEADLINE_MODELS),
        "superiority_over_futodds_claimed": False,
        "futodds_probabilities_temporal_status": "TEMPORAL_STATUS_UNVERIFIED_CAVEAT",
    }


def maybe_refit_v2(state: LabState, year_month: str, t: pd.Timestamp) -> None:
    """V1 maybe_refit, but never call DecayedRate.mean(Timestamp.now()).

    V1's maybe_refit uses ``pd.Timestamp.now()`` to read global goal means.
    ``DecayedRate._roll`` mutates ``.t`` forward and ignores backward rolls,
    so a wall-clock readout irreversibly stamps global rates at "now" and
    makes two otherwise identical runs fail a bit-identity perturbation test.
    V2 always uses the current ``prediction_cutoff_utc``.
    """
    import math

    if year_month == state.last_fit_month:
        return
    if len(state.dc_samples) >= 300:
        state.rho = _fit_rho(state.dc_samples)
    if len(state.resid) >= 300:
        state.alpha_nb = _fit_alpha(state.resid)
    gh = state.global_home_gf.mean(t, float("nan"))
    ga = state.global_away_gf.mean(t, float("nan"))
    if math.isfinite(gh) and math.isfinite(ga) and (gh + ga) > 0.5:
        state.elo_mu_log_total = math.log(gh + ga)
    if state.global_1x2.n >= 200:
        p = state.global_1x2.probs(alpha=1.0)
        state.elo_draw_base = float(min(max(p[1], 0.15), 0.40))
    state.last_fit_month = year_month


def predictions_fingerprint(records: list[dict[str, Any]]) -> list[tuple[Any, str, tuple[float, ...]]]:
    """Stable comparable fingerprint of stored lab predictions (Poisson 1X2 + O25 + HT)."""
    out = []
    for r in records:
        pois = r["preds"].get("poisson") or {}
        def _flat(name: str) -> tuple[float, ...]:
            v = pois.get(name)
            if v is None:
                return ()
            return tuple(float(x) for x in list(v))
        out.append((r.get("row_id"), r.get("prediction_cutoff_utc"), _flat("one_x_two") + _flat("o25") + _flat("ht05")))
    out.sort()
    return out
