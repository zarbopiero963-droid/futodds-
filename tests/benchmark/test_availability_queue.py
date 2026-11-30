"""HARD tests: overlapping matches, AET, delays, postponements, late updates, perturbation (GATE 1)."""

from __future__ import annotations

from datetime import datetime, timezone

import numpy as np
import pandas as pd
import pytest

from futodds.benchmark.availability import (
    AVAILABILITY_TAG_ESTIMATED,
    DEFAULT_FT_LAG_MINUTES,
    attach_availability,
    next_day_utc_available,
    result_available_at_utc,
)
from futodds.benchmark.walkforward_v2 import (
    prepare_walkforward_frame,
    predictions_fingerprint,
    run_walkforward_v2,
)
from futodds.identity.canonical_entities import attach_canonical_ids
from futodds.reconcile.certified_sample import prepare_certified_frame

pytestmark = pytest.mark.hard


def _kick(h: int, m: int = 0, day: int = 4) -> str:
    return f"2025-10-{day:02d}T{h:02d}:{m:02d}:00Z"


def _match(
    kick: str,
    home: str,
    away: str,
    hg: int,
    ag: int,
    *,
    status: str = "FT",
    country: str = "Testland",
    competition: str = "Test League",
    ht_h: int = 0,
    ht_a: int = 0,
    **extra,
) -> dict:
    row = {
        "kickoff": kick,
        "home": home,
        "away": away,
        "country": country,
        "competition": competition,
        "season": "2025",
        "status": status,
        "home_goals": hg,
        "away_goals": ag,
        "ht_home_goals": ht_h,
        "ht_away_goals": ht_a,
        "is_tbc": False,
        "source_member": "syn.csv",
        "source_row_num": extra.pop("source_row_num", 1),
        "year_month": kick[0:7],
        "odds_ft_home": 2.0,
        "odds_ft_draw": 3.4,
        "odds_ft_away": 3.6,
        "odds_over_25": 1.9,
        "odds_under_25": 1.9,
        "odds_btts_yes": 1.9,
        "odds_btts_no": 1.9,
        "odds_over_05_ht": 1.5,
        "odds_under_05_ht": 2.5,
        "prob_home_win": 0.45,
        "prob_draw": 0.28,
        "prob_away_win": 0.27,
        "prob_over_25": 0.5,
        "prob_under_25": 0.5,
        "prob_btts_yes": 0.5,
        "prob_btts_no": 0.5,
        "prob_over_05_ht": 0.7,
    }
    row.update(extra)
    return row


def _frame(rows: list[dict], lag: int = DEFAULT_FT_LAG_MINUTES, policy: str = "lag") -> pd.DataFrame:
    df = pd.DataFrame(rows)
    certified, _ = prepare_certified_frame(df)
    return prepare_walkforward_frame(certified, baseline_minutes=lag, policy=policy)


def test_default_150_minute_estimate_is_tagged_conservative_not_verified():
    ts, tag = result_available_at_utc("2025-10-04T15:00:00Z", status="FT")
    assert tag == AVAILABILITY_TAG_ESTIMATED
    assert ts == pd.Timestamp("2025-10-04T17:30:00Z")
    nxt = next_day_utc_available("2025-10-04T15:00:00Z")
    assert nxt == pd.Timestamp("2025-10-05T00:00:00Z")


def test_1500_result_is_not_visible_to_1530_prediction():
    """The blocking GATE 1 example: 15:00 cannot inform 15:30."""
    # Long burn-in so Elo / rates are defined, then the overlapping pair.
    rows = []
    n = 1
    # 40 earlier finished matches for team Alpha, kickoffs well before 15:00
    for i in range(40):
        hour = 12
        day = 1 + (i // 8)
        rows.append(
            _match(
                _kick(hour, i % 6, day=min(day, 3)),
                "Alpha" if i % 2 == 0 else "ClubX",
                "ClubY" if i % 2 == 0 else "Alpha",
                2 if i % 3 else 0,
                1 if i % 3 else 0,
                source_row_num=n,
            )
        )
        n += 1
    # Overlapping Saturday
    early = _match(_kick(15, 0, 4), "Alpha", "Beta", 5, 0, source_row_num=n)  # 15:00, huge win
    n += 1
    late = _match(_kick(15, 30, 4), "Alpha", "Gamma", 1, 1, source_row_num=n)  # 15:30
    rows.extend([early, late])
    framed = _frame(rows, lag=150)
    # Sanity: 15:00 available at 17:30
    e = framed[(framed["home"] == "Alpha") & (framed["away"] == "Beta")].iloc[0]
    assert pd.Timestamp(e["result_available_at_utc"]) == pd.Timestamp("2025-10-04T17:30:00Z")
    assert pd.Timestamp(e["prediction_cutoff_utc"]) == pd.Timestamp("2025-10-04T15:00:00Z")

    raw_a = run_walkforward_v2(framed, models=("dynamic_elo", "poisson"))
    # Mutate the 15:00 score only (available 17:30 > 15:30 cutoff)
    framed_b = framed.copy()
    recs = framed_b.to_dict("records")
    for r in recs:
        if r["home"] == "Alpha" and r["away"] == "Beta" and str(r["kickoff"])[:16].endswith("15:00"):
            r["home_goals"] = 0
            r["away_goals"] = 5
    framed_b = pd.DataFrame.from_records(recs)
    raw_b = run_walkforward_v2(framed_b, models=("dynamic_elo", "poisson"))

    def _pred_at(records, home, away):
        # records don't store names; use row_id from framed
        target = framed[(framed["home"] == home) & (framed["away"] == away)]
        rid = int(target.iloc[0]["row_id"]) if "row_id" in target.columns else None
        for rec in records:
            if int(rec["row_id"]) == int(target.iloc[0]["row_id"]):
                return rec
        raise AssertionError("prediction not found")

    # The 15:30 prediction must be bit-identical regardless of the 15:00 score
    # because that result is not yet available.
    late_id = int(framed[(framed["home"] == "Alpha") & (framed["away"] == "Gamma")].iloc[0]["row_id"])
    pa = next(r for r in raw_a["records"] if int(r["row_id"]) == late_id)
    pb = next(r for r in raw_b["records"] if int(r["row_id"]) == late_id)
    for model in ("dynamic_elo", "poisson"):
        for market in ("one_x_two", "o25", "ht05"):
            a = np.asarray(pa["preds"][model][market], dtype=float)
            b = np.asarray(pb["preds"][model][market], dtype=float)
            assert a.shape == b.shape
            assert np.allclose(a, b, rtol=0, atol=0), f"{model}.{market} leaked the 15:00 result into 15:30"


def test_extra_time_uses_longer_estimated_lag():
    ts, tag = result_available_at_utc("2025-10-04T20:00:00Z", status="AET")
    assert tag == AVAILABILITY_TAG_ESTIMATED
    assert ts == pd.Timestamp("2025-10-04T23:30:00Z")  # 150+60
    # A 22:00 kickoff must not see the AET result (available 23:30)
    rows = [
        _match(_kick(12, 0, 1), "A", "B", 1, 0, source_row_num=1),
        _match(_kick(20, 0, 4), "A", "C", 2, 1, status="AET", source_row_num=2),
        _match(_kick(22, 0, 4), "A", "D", 0, 0, source_row_num=3),
    ]
    # AET is excluded from history in the certified sample (V1/V2 90-minute rule).
    # Force-ingest path: give it FT status but an AET availability override via verified stamp? 
    # The status-extra lag is what we assert above. For the queue, build a custom
    # row with status FT (so it is history-eligible) and a verified late available_at
    # of 23:30, simulating a delayed official confirmation / extra-time publication.
    rows[1]["status"] = "FT"
    rows[1]["verified_result_available_at_utc"] = "2025-10-04T23:30:00Z"
    framed = _frame(rows)
    late_avail = framed[(framed["home"] == "A") & (framed["away"] == "C")].iloc[0]
    assert pd.Timestamp(late_avail["result_available_at_utc"]) == pd.Timestamp("2025-10-04T23:30:00Z")
    raw1 = run_walkforward_v2(framed, models=("poisson",))
    recs = framed.to_dict("records")
    for r in recs:
        if r["home"] == "A" and r["away"] == "C":
            r["home_goals"] = 0
            r["away_goals"] = 4
    raw2 = run_walkforward_v2(pd.DataFrame.from_records(recs), models=("poisson",))
    rid = int(framed[(framed["home"] == "A") & (framed["away"] == "D")].iloc[0]["row_id"])
    p1 = next(r for r in raw1["records"] if int(r["row_id"]) == rid)
    p2 = next(r for r in raw2["records"] if int(r["row_id"]) == rid)
    assert np.array_equal(
        np.asarray(p1["preds"]["poisson"]["one_x_two"]),
        np.asarray(p2["preds"]["poisson"]["one_x_two"]),
    )


def test_delay_postponement_and_late_update():
    # Postponed row with a leftover score must not be ingested.
    rows = [
        _match(_kick(10, 0, 1), "H", "A", 1, 0, source_row_num=1),
        _match(_kick(14, 0, 2), "H", "B", 9, 0, status="POSTPONED", source_row_num=2),
        _match(_kick(16, 0, 2), "H", "C", 1, 1, source_row_num=3),
        # Delayed fixture: conservative extra lag; we also set a late verified stamp.
        _match(
            _kick(12, 0, 3),
            "H",
            "D",
            4,
            0,
            status="FT",
            source_row_num=4,
            verified_result_available_at_utc="2025-10-04T18:00:00Z",
        ),
        _match(_kick(15, 0, 3), "H", "E", 0, 0, source_row_num=5),
    ]
    framed = _frame(rows)
    post = framed[framed["status"] == "POSTPONED"].iloc[0]
    # postponed is not history eligible
    assert bool(post["is_history_eligible"]) is False
    late = framed[(framed["home"] == "H") & (framed["away"] == "D")].iloc[0]
    assert pd.Timestamp(late["result_available_at_utc"]) == pd.Timestamp("2025-10-04T18:00:00Z")
    raw1 = run_walkforward_v2(framed, models=("poisson",))
    recs = framed.to_dict("records")
    for r in recs:
        if r["home"] == "H" and r["away"] == "B":
            r["home_goals"] = 0
            r["away_goals"] = 9
        if r["home"] == "H" and r["away"] == "D":
            r["home_goals"] = 0
            r["away_goals"] = 7
    raw2 = run_walkforward_v2(pd.DataFrame.from_records(recs), models=("poisson",))
    # 16:00 on day 2 (after postponed 14:00) and 15:00 on day 3 (before 18:00 late update)
    for home, away in (("H", "C"), ("H", "E")):
        rid = int(framed[(framed["home"] == home) & (framed["away"] == away)].iloc[0]["row_id"])
        p1 = next(r for r in raw1["records"] if int(r["row_id"]) == rid)
        p2 = next(r for r in raw2["records"] if int(r["row_id"]) == rid)
        assert np.array_equal(
            np.asarray(p1["preds"]["poisson"]["one_x_two"]),
            np.asarray(p2["preds"]["poisson"]["one_x_two"]),
        ), f"{home} vs {away} should be invariant to not-yet-available or non-ingested results"


def test_unavailable_result_perturbation_bit_identical():
    rows = []
    n = 1
    for i in range(24):
        rows.append(_match(_kick(12, i % 50, day=1 + i // 10), "P", "Q", i % 3, (i + 1) % 2, source_row_num=n))
        n += 1
    # A batch of overlapping afternoon matches
    rows.append(_match(_kick(15, 0, 4), "P", "R", 3, 0, source_row_num=n)); n += 1
    rows.append(_match(_kick(15, 30, 4), "P", "S", 1, 0, source_row_num=n)); n += 1
    rows.append(_match(_kick(16, 0, 4), "S", "R", 2, 2, source_row_num=n)); n += 1
    framed = _frame(rows, lag=150)
    cutoff = pd.Timestamp("2025-10-04T16:00:00Z")
    raw = run_walkforward_v2(framed, models=("poisson", "dynamic_elo"), stop_after_cutoff=cutoff)
    mutated = run_walkforward_v2(
        framed,
        models=("poisson", "dynamic_elo"),
        stop_after_cutoff=cutoff,
        mutate_goals_after=cutoff,
    )
    fp_a = {t[0]: t[2] for t in predictions_fingerprint(raw["records"])}
    fp_b = {t[0]: t[2] for t in predictions_fingerprint(mutated["records"])}
    assert fp_a and fp_a == fp_b
