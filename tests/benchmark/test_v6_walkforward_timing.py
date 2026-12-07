"""Offline synthetic contract for strict pre-kickoff base-model provenance."""
import pandas as pd
import pytest

from futodds.benchmark.walkforward_v2 import prepare_walkforward_frame, run_walkforward_v2
from futodds.reconcile.certified_sample import prepare_certified_frame

pytestmark = pytest.mark.hard


def _sample():
    rows = []
    for i, (date, away) in enumerate((
        ("2025-10-04T15:00:00Z", "First"),
        ("2025-10-04T18:00:00Z", "Second"),
        ("2025-10-05T00:00:30Z", "Third"),
    ), start=1):
        rows.append({"kickoff": date, "home": "Home", "away": away, "country": "Testland",
                     "competition": "Fixture", "season": "2025", "status": "FT",
                     "home_goals": 1, "away_goals": 0, "ht_home_goals": 0, "ht_away_goals": 0,
                     "is_tbc": False, "source_member": "synthetic.csv", "source_row_num": i})
    rows[0]["verified_result_available_at_utc"] = "2025-10-04T17:59:00Z"
    result, _ = prepare_certified_frame(pd.DataFrame(rows))
    return result


def test_strict_lead_keeps_original_kickoff_and_includes_exact_availability_tie():
    default = prepare_walkforward_frame(_sample())
    assert "fixture_kickoff_utc" not in default
    strict = prepare_walkforward_frame(_sample(), decision_lead_seconds=60)
    p = run_walkforward_v2(strict, models=("poisson",), emit_timing_provenance=True)["records"]
    assert len(p) == 3
    assert p[0]["timing_provenance"]["base_state_max_result_availability_utc"] is None
    pro = p[1]["timing_provenance"]
    assert pro["fixture_kickoff_utc"] == "2025-10-04T18:00:00+00:00"
    assert p[1]["prediction_cutoff_utc"] == "2025-10-04T17:59:00+00:00"
    assert pro["base_state_max_result_availability_utc"] == p[1]["prediction_cutoff_utc"]
    assert pro["base_state_result_events"] == 1
    assert pro["base_state_estimated_result_events"] == 0
    assert pro["target_availability_is_verified"] is False
    assert p[2]["prediction_cutoff_utc"] == "2025-10-04T23:59:30+00:00"
    assert p[2]["timing_provenance"]["base_state_estimated_result_events"] == 1


@pytest.mark.parametrize("lead", [True, -1, 0.1, 86401])
def test_invalid_lead_does_not_run(lead):
    with pytest.raises(ValueError, match="Decision lead"):
        prepare_walkforward_frame(_sample(), decision_lead_seconds=lead)


def test_timing_provenance_fails_closed_for_ordinary_or_inconsistent_frames():
    frame = prepare_walkforward_frame(_sample())
    with pytest.raises(ValueError, match="strict pre-kickoff frame"):
        run_walkforward_v2(frame, emit_timing_provenance=True)
    strict = prepare_walkforward_frame(_sample(), decision_lead_seconds=60)
    strict["result_available_at_utc"] = strict["fixture_kickoff_utc"]
    with pytest.raises(ValueError, match="Invalid fixture timing"):
        run_walkforward_v2(strict, emit_timing_provenance=True)
