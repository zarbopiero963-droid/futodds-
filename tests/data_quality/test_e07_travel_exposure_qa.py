"""Independent references for candidate itinerary and geodesy math."""
from datetime import datetime, timedelta, timezone
from math import acos, cos, pi, radians, sin
from random import Random
from zoneinfo import ZoneInfo

import pytest

from futodds.science.travel_exposure_qa import (
    destination_clock_shift, itinerary_exposure, spherical_distance_km, standard_pressure_ratio,
)


@pytest.mark.hard
def test_elapsed_exposure_independent_of_local_dst():
    ny = ZoneInfo("America/New_York")
    d = datetime(2026, 3, 8, 1, 25, tzinfo=ny)
    a = datetime(2026, 3, 8, 4, 10, tzinfo=ny)
    k = datetime(2026, 3, 8, 15, 5, tzinfo=timezone.utc)
    assert itinerary_exposure(d, a, k, known_at=d, cutoff=a) == (
        timedelta(minutes=105), timedelta(minutes=415),
    )


@pytest.mark.parametrize("bad", ["as_of", "kickoff", "order", "naive"])
def test_unqualified_itineraries_rejected(bad):
    d = datetime(2026, 1, 1, tzinfo=timezone.utc)
    a = d + timedelta(hours=2)
    k = d + timedelta(hours=10)
    with pytest.raises(ValueError):
        itinerary_exposure(
            d.replace(tzinfo=None) if bad == "naive" else d,
            d if bad == "order" else a,
            k, known_at=k if bad == "as_of" else d, cutoff=k if bad == "kickoff" else a,
        )


@pytest.mark.parametrize("origin,venue,month,minutes", [
    ("Europe/Rome", "America/New_York", 1, -360),
    ("Europe/Rome", "America/New_York", 3, -300),
    ("Pacific/Honolulu", "Pacific/Kiritimati", 1, 0),
    ("UTC", "Asia/Kathmandu", 1, 345),
    ("Pacific/Honolulu", "Pacific/Auckland", 1, -60),
])
def test_clock_shift_fixtures(origin, venue, month, minutes):
    when = datetime(2026, month, 20, tzinfo=timezone.utc)
    assert destination_clock_shift(origin, venue, when) == timedelta(minutes=minutes)


def test_ambiguous_half_day():
    with pytest.raises(ValueError, match="ambiguous"):
        destination_clock_shift("UTC", "Etc/GMT-12", datetime(2026, 1, 1, tzinfo=timezone.utc))


def test_pressure_published_boundary_and_reciprocity():
    assert standard_pressure_ratio(0, 11000) == pytest.approx(22632.06 / 101325, rel=3e-7)
    assert standard_pressure_ratio(1500, 1500) == 1
    assert standard_pressure_ratio(1500, 3100) * standard_pressure_ratio(3100, 1500) == pytest.approx(1)


@pytest.mark.hard
def test_pressure_independent_hydrostatic_integral():
    # Integrate d(log P)/dz using midpoint quadrature, no power-law primitive.
    from math import exp, fsum
    for a, b in [(0, 1), (100, 4100), (2100, 1400), (10000, 11000)]:
        dz = (b - a) / 4096
        oracle = exp(fsum(-9.80665 * dz / ((8314.32 / 28.9644) * (288.15 - .0065 * (a + (j + .5) * dz)))
                          for j in range(4096)))
        assert standard_pressure_ratio(a, b) == pytest.approx(oracle, rel=2e-9)


@pytest.mark.parametrize("bad", [-1, 11001, float("nan"), float("inf"), True])
def test_pressure_domain(bad):
    with pytest.raises(ValueError):
        standard_pressure_ratio(bad, 0)


def test_distance_reference_geometry():
    r = 6371.0088
    for points, value in [
        ((0, 0, 0, 180), r * pi), ((0, 0, 90, 0), r * pi / 2),
        ((0, 179, 0, -179), r * pi / 90), ((90, 10, 90, 170), 0.0),
        ((0, 0, 0, 1e-14), r * radians(1e-14)), ((0, 180, 0, -180), 0.0),
    ]:
        assert spherical_distance_km(*points) == pytest.approx(value, rel=1e-12, abs=1e-20)


@pytest.mark.hard
def test_distance_random_independent_cosine_law():
    rng = Random(42112)
    for _ in range(180):
        a,b,c,d = [rng.uniform(-x,x) for x in (90,180,90,180)]
        p,q,dx = radians(a), radians(c), radians(d-b)
        expected = 6371.0088 * acos(sin(p)*sin(q) + cos(p)*cos(q)*cos(dx))
        actual = spherical_distance_km(a,b,c,d)
        assert actual == pytest.approx(expected, abs=1e-8)
        assert actual == pytest.approx(spherical_distance_km(c,d,a,b), abs=1e-8)


@pytest.mark.parametrize("lat,lon", [(91,0), (0,-181), (float("nan"),0), (0,False)])
def test_distance_domain(lat,lon):
    with pytest.raises(ValueError):
        spherical_distance_km(lat,lon,0,0)


def test_dst_gap_is_not_a_valid_itinerary_timestamp():
    ny = ZoneInfo("America/New_York")
    d = datetime(2026, 3, 8, 2, 15, tzinfo=ny)
    a = datetime(2026, 3, 8, 4, 10, tzinfo=ny)
    with pytest.raises(ValueError, match="nonexistent"):
        itinerary_exposure(d, a, a + timedelta(hours=5), known_at=a, cutoff=a)
