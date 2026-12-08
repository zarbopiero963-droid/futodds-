"""Synthetic arithmetic contracts for the offline request-sizing scenario."""
import unittest
from dataclasses import replace
from polling_capacity_scenario import Scenario, plan


class CapacityScenarioTests(unittest.TestCase):
    def setUp(self):
        self.example = Scenario(20, 10, 5400, 60, 1, 1, 1, max_overlapping_ticks=1)

    def test_isolated_example(self):
        r = plan(self.example)
        self.assertEqual((r["poll_ticks"], r["nominal_requests"], r["attempts_one_day_upper"],
                          r["rolling_second_attempts_upper_if_envelopes_hold"]), (90, 180, 360, 4))
        self.assertEqual(r["historical_rate_headroom"], 1)
        self.assertFalse(r["admitted"])

    def test_ceilings_and_extras_independently(self):
        r = plan(Scenario(11, 5, 61, 60, 2, 3, 1, 2, 5, 20, 4))
        self.assertEqual((r["batches_per_tick"], r["poll_ticks"], r["nominal_requests"]), (3, 2, 6))
        self.assertEqual((r["attempts_per_tick_upper"], r["attempts_one_day_upper"],
                          r["rolling_second_attempts_upper_if_envelopes_hold"]), (41, 102, 86))

    def test_peak_can_fail_when_daily_fits(self):
        r = plan(replace(self.example, other_daily_attempts=2, other_peak_second_attempts=2))
        self.assertTrue(r["historical_rate_exceeded"])
        self.assertFalse(r["historical_daily_limit_exceeded"])

    def test_delayed_attempts_from_another_tick_can_break_the_peak(self):
        r = plan(replace(self.example, max_overlapping_ticks=2))
        self.assertEqual(r["rolling_second_attempts_upper_if_envelopes_hold"], 8)
        self.assertEqual(r["attempts_one_day_upper"], 360)
        self.assertTrue(r["historical_rate_exceeded"])
        self.assertFalse(r["overlap_measured_or_enforced_by_planner"])

    def test_daily_bound_independently_of_peak(self):
        r = plan(replace(self.example, other_daily_attempts=99999, other_peak_second_attempts=1))
        self.assertTrue(r["historical_daily_limit_exceeded"])
        self.assertFalse(r["historical_rate_exceeded"])
        self.assertFalse(r["h24_collection_qualified"])

    def test_half_open_short_horizon_still_one_tick(self):
        r = plan(replace(self.example, horizon_seconds=1))
        self.assertEqual(r["poll_ticks"], 1)

    def test_reject_invalid_bounds_or_types(self):
        for inputs in ({"matches": True}, {"batch_size": 0}, {"interval_seconds": 1.5},
                       {"horizon_seconds": 86401}, {"max_pages_per_family": 0},
                       {"max_retries_per_request": -1}, {"other_peak_second_attempts": 1},
                       {"max_overlapping_ticks": None}, {"max_overlapping_ticks": 0},
                       {"max_overlapping_ticks": float("inf")}, {"max_overlapping_ticks": float("nan")}):
            with self.subTest(inputs=inputs), self.assertRaises(ValueError):
                plan(replace(self.example, **inputs))
