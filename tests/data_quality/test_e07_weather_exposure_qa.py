"""Separate vector, integral and unit-conversion references for E07."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from math import cos, radians, sin
from random import Random

import pytest

from futodds.science.weather_exposure_qa import (
    ForecastRun, RainInterval, accumulated_rain_um, kickoff_temperature_anomaly, kickoff_wind,
)

T0 = datetime(2026, 8, 1, tzinfo=timezone.utc)
H = timedelta(hours=1)
RUN = ForecastRun("venue-1", "run-1", T0, T0 + H)
POINT = dict(valid_at=T0 + 2 * H, kickoff=T0 + 2 * H, cutoff=T0 + H)
WINDOW = dict(start=T0 + H, end=T0 + 4 * H, kickoff=T0 + 2 * H, cutoff=T0 + H)


@pytest.mark.hard
def test_wind_cartesian_oracle():
    rng = Random(42136)
    for _ in range(160):
        speed = rng.uniform(0, 40)
        direction, heading = [rng.uniform(0, 359.999) for _ in range(2)]
        wind_east = speed * cos(radians(270 - direction))
        wind_north = speed * sin(radians(270 - direction))
        forward = cos(radians(90 - heading)), sin(radians(90 - heading))
        right = cos(radians(-heading)), sin(radians(-heading))
        oracle = [wind_east * e + wind_north * n for e, n in (forward, right)]
        assert kickoff_wind(RUN, **POINT, speed_mps=speed, from_deg=direction,
                            pitch_deg=heading) == pytest.approx(oracle, abs=1e-12)


@pytest.mark.parametrize("direction,expected", [(0,(-10,0)),(90,(0,-10)),(180,(10,0)),(270,(0,10)),(360,(-10,0))])
def test_wind_compass(direction, expected):
    assert kickoff_wind(RUN, **POINT, speed_mps=10, from_deg=direction,
                        pitch_deg=0) == pytest.approx(expected, abs=1e-12)


@pytest.mark.parametrize("speed,direction,heading", [(-1,0,0),(1,361,0),(1,0,-1),(True,0,0),(1,float("nan"),0)])
def test_bad_wind(speed, direction, heading):
    with pytest.raises(ValueError):
        kickoff_wind(RUN, **POINT, speed_mps=speed, from_deg=direction, pitch_deg=heading)


@pytest.mark.parametrize("run,valid,cutoff", [
    (replace(RUN, available_at=T0 + H + timedelta(seconds=1)), POINT["valid_at"], POINT["cutoff"]),
    (replace(RUN, issued_at=T0 + 2 * H), POINT["valid_at"], POINT["cutoff"]),
    (RUN, T0 + 3 * H, POINT["cutoff"]),
    (RUN, POINT["valid_at"], POINT["kickoff"]),
    (RUN, POINT["valid_at"], POINT["cutoff"].replace(tzinfo=None)),
])
def test_wind_temporal_guards(run, valid, cutoff):
    with pytest.raises(ValueError):
        kickoff_wind(run, valid_at=valid, kickoff=POINT["kickoff"], cutoff=cutoff,
                     speed_mps=10, from_deg=0, pitch_deg=0)


PARTS = (RainInterval(RUN,T0 + H,T0 + 2*H,500), RainInterval(RUN,T0 + 2*H,T0 + 4*H,800))


@pytest.mark.hard
def test_rain_bucket_oracle():
    # An independently integrated per-minute water depth with nonuniform rate.
    increments = [5] * 30 + [10] * 55 + [5] * 95
    edges = [0,30,85,180]
    parts = tuple(RainInterval(RUN,T0+H+timedelta(minutes=a),T0+H+timedelta(minutes=b),depth)
                  for a,b,depth in zip(edges,edges[1:],(150,550,475)))
    assert accumulated_rain_um(RUN, parts, **WINDOW) == sum(increments) == 1175
    assert accumulated_rain_um(RUN, PARTS, **WINDOW) == 1300


@pytest.mark.parametrize("parts", [
    (), PARTS[:1], PARTS[::-1], (*PARTS, PARTS[-1]),
    (PARTS[0], replace(PARTS[1], start=T0 + 2*H + timedelta(seconds=1))),
    (PARTS[0], replace(PARTS[1], start=T0 + H)),
    (PARTS[0], replace(PARTS[1], run=replace(RUN, venue="other"))),
    (PARTS[0], replace(PARTS[1], depth_um=True)),
    (PARTS[0], replace(PARTS[1], depth_um=-1)),
])
def test_rain_incomplete_or_foreign(parts):
    with pytest.raises(ValueError):
        accumulated_rain_um(RUN, parts, **WINDOW)


@pytest.mark.hard
def test_temperature_kelvin_reference():
    for forecast_k, normal_k, oracle in [(300.15,295.15,5),(273.15,283.15,-10),(270.15,270.15,0)]:
        assert kickoff_temperature_anomaly(RUN, **POINT, forecast_c=forecast_k-273.15,
                normal_c=normal_k-273.15, normal_venue=RUN.venue,
                normal_available_at=T0) == pytest.approx(oracle)


@pytest.mark.parametrize("venue,available,forecast", [
    ("foreign",T0,20),(RUN.venue,T0+2*H,20),(RUN.venue,T0,float("inf")),
])
def test_temperature_invalid_normal_or_sample(venue, available, forecast):
    with pytest.raises(ValueError):
        kickoff_temperature_anomaly(RUN, **POINT, forecast_c=forecast, normal_c=15,
                                    normal_venue=venue, normal_available_at=available)


@pytest.mark.parametrize("patch", [
    {"start":T0 + 3*H}, {"end":T0 + H}, {"cutoff":T0 + 2*H}, {"start":T0-H},
])
def test_rain_window_must_be_point_in_time_and_touch_kickoff(patch):
    with pytest.raises(ValueError):
        accumulated_rain_um(RUN, PARTS, **(WINDOW | patch))
