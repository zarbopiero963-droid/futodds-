"""Separate matrix, time-sampling and high-precision references for E07."""
from dataclasses import replace
from decimal import Decimal, localcontext
from fractions import Fraction
from random import Random

import pytest

from futodds.science.spatial_exposure_qa import (
    ControlSpan, Pitch, attacking_third_touch_share, central_zone_control,
    completed_pass_graph, progressive_pass_gain_cm, spatial_possession,
)

PITCH = Pitch(10500, 6800)
STATES = (
    ControlSpan(0, 3, "OWNED", 100, 100),
    ControlSpan(3, 5, "OTHER"),
    ControlSpan(5, 6, "DEAD"),
    ControlSpan(6, 8, "OWNED", 3500, 3000),
    ControlSpan(8, 12, "OWNED", 10300, 3300),
    ControlSpan(12, 13, "OWNED", 10300, 5100),
)
P = frozenset({"A", "B", "C", "D"})


@pytest.mark.hard
def test_pass_counts_against_separate_incidence_matrix():
    rng = Random(42128)
    names = sorted(P)
    for n in range(60):
        passes = tuple((f"p{i}", *rng.sample(names, 2)) for i in range(n))
        expected = {}
        for a in names:
            for b in names:
                hits = sum(1 for _, x, y in passes if (x,y) == (a,b))
                if hits:
                    expected[a,b] = hits
        assert completed_pass_graph(passes, roster=P) == expected
        assert sum(expected.values()) == n


@pytest.mark.parametrize("events", [
    (("a","A","B"),("a","A","B")), (("a","A","A"),), (("a","A","E"),), ((" ","A","B"),),
])
def test_pass_graph_rejects_bad_keys_or_edges(events):
    with pytest.raises(ValueError):
        completed_pass_graph(events, roster=P)


@pytest.mark.hard
def test_possession_oracle_expands_independent_time_grid():
    # For each millisecond, hand-coded third indexes or a non-owned marker.
    bins = [0]*3 + [None]*3 + [1]*2 + [2]*5
    count = sum(x is not None for x in bins)
    assert spatial_possession(PITCH, STATES, start_ms=0, end_ms=13) == tuple(
        Fraction(bins.count(i), count) for i in range(3)
    )
    # Only the four units with 10300,3300 are inside either box below.
    assert central_zone_control(PITCH, STATES, start_ms=0, end_ms=13,
                                depth_cm=500, half_width_cm=300) == Fraction(4,10)
    assert central_zone_control(PITCH, STATES, start_ms=0, end_ms=13,
                                depth_cm=200, half_width_cm=100) == Fraction(4,10)


@pytest.mark.parametrize("bad", [
    STATES[1:], STATES[:-1], (*STATES, STATES[-1]),
    (replace(STATES[0], end_ms=2), *STATES[1:]),
    (STATES[0], replace(STATES[1], start_ms=2), *STATES[2:]),
    (replace(STATES[0], x_cm=10501), *STATES[1:]),
    (replace(STATES[0], x_cm=None), *STATES[1:]),
    (replace(STATES[0], state="UNOBSERVED"), *STATES[1:]),
    (ControlSpan(0,13,"DEAD"),),
])
def test_both_control_metrics_reject_unknown_or_no_owned_time(bad):
    with pytest.raises(ValueError):
        spatial_possession(PITCH, bad, start_ms=0, end_ms=13)
    with pytest.raises(ValueError):
        central_zone_control(PITCH, bad, start_ms=0, end_ms=13, depth_cm=500, half_width_cm=300)


def test_tilt_conserves_both_sides():
    a,b = (0, 6999, 7000, 10100), (1, 7020, 10000, 10050)
    assert attacking_third_touch_share(PITCH,a,b) == Fraction(2,5)
    assert attacking_third_touch_share(PITCH,a,b) + attacking_third_touch_share(PITCH,b,a) == 1
    with pytest.raises(ValueError):
        attacking_third_touch_share(PITCH,(0,),(6999,))


@pytest.mark.parametrize("x0,x1,expected,flag", [
    (1000,4000,3000,True), (1000,3999,2999,False),
    (4500,6000,1500,True), (4500,5999,1499,False),
    (6000,7000,1000,True), (6000,6999,999,False),
    (7000,6000,-1000,False), (9500,10500,1000,True),
])
def test_progressive_pass_exact_thresholds(x0,x1,expected,flag):
    assert progressive_pass_gain_cm(PITCH,(x0,3400),(x1,3400)) == (expected,flag)


@pytest.mark.hard
def test_progression_against_decimal_distance_oracle():
    rng = Random(42134)
    with localcontext() as ctx:
        ctx.prec = 48
        for _ in range(250):
            a,b = [(rng.randint(0,10500),rng.randint(0,6800)) for _ in range(2)]
            d0,d1 = [Decimal((10500-u)**2 + (3400-v)**2).sqrt() for u,v in (a,b)]
            half_map = {(True,True):3000,(True,False):1500,
                        (False,True):1500,(False,False):1000}
            threshold = half_map[a[0]<5250,b[0]<5250]
            actual, qualified = progressive_pass_gain_cm(PITCH,a,b)
            assert qualified == (d0-d1 >= threshold)
            assert actual == pytest.approx(float(d0-d1), abs=1e-10)
