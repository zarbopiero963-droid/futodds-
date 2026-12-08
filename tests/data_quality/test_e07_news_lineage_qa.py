"""Independent lineage and arbitrary-precision half-life QA for E07."""
from dataclasses import replace
from decimal import Decimal as D, localcontext
from random import Random

import pytest

from futodds.science.news_lineage_qa import (
    ClaimCoverage, ClaimReport, TeamSentimentItem, claim_origin_coverage,
    sentiment_decay_weight, team_sentiment_score,
)


REPORTS = (
    ClaimReport("a", "claim", "wire", "SUPPORT", 2, 4),
    ClaimReport("b", "claim", "wire", "SUPPORT", 3, 5),
    ClaimReport("c", "claim", "independent-label", "CONTRADICT", 2, 3),
    ClaimReport("d", "claim", "mixed", "SUPPORT", 5, 5),
    ClaimReport("e", "claim", "mixed", "CONTRADICT", 5, 5),
    ClaimReport("f", "claim", None, "SUPPORT", 1, 4),
)


def test_claim_origin_groups_are_not_report_totals():
    assert claim_origin_coverage(REPORTS, claim_id="claim", cutoff_ms=5) == ClaimCoverage(1, 1, 1, 1)


def test_claim_bits_against_independent_set_algebra():
    rng = Random(148)
    for _ in range(90):
        rows = [ClaimReport(str(i), "claim", rng.choice((None, "o1", "o2", "o3")),
                            rng.choice(("SUPPORT", "CONTRADICT")), 2, 5) for i in range(40)]
        pro = {r.origin for r in rows if r.stance == "SUPPORT" and r.origin is not None}
        con = {r.origin for r in rows if r.stance == "CONTRADICT" and r.origin is not None}
        expected = ClaimCoverage(len(pro - con), len(con - pro), len(pro & con),
                                 sum(r.origin is None for r in rows))
        assert claim_origin_coverage(tuple(reversed(rows)), claim_id="claim", cutoff_ms=5) == expected


@pytest.mark.parametrize("row", [
    REPORTS[0], replace(REPORTS[0], report_id="g", claim_id="other"),
    replace(REPORTS[0], report_id="g", available_ms=6),
    replace(REPORTS[0], report_id="g", available_ms=1),
    replace(REPORTS[0], report_id="g", origin=""),
    replace(REPORTS[0], report_id="g", stance="CERTAIN"),
])
def test_bad_provenance(row):
    with pytest.raises(ValueError):
        claim_origin_coverage(REPORTS + (row,), claim_id="claim", cutoff_ms=5)


def test_decay_half_life_and_large_underflow():
    for k in range(0, 64):
        w = sentiment_decay_weight(published_ms=0, available_ms=0, cutoff_ms=10*k, half_life_ms=10)
        assert w == 1 / 2**k
    assert sentiment_decay_weight(published_ms=0, available_ms=0, cutoff_ms=2000, half_life_ms=1) == 0


@pytest.mark.parametrize("opts", [
    {"half_life_ms": 0}, {"half_life_ms": True}, {"published_ms": 11},
    {"available_ms": 11}, {"available_ms": 0},
])
def test_bad_decay_inputs(opts):
    args = dict(published_ms=1, available_ms=2, cutoff_ms=10, half_life_ms=2)
    with pytest.raises(ValueError):
        sentiment_decay_weight(**(args | opts))


ARGS = dict(team_id="team", cutoff_ms=1000, half_life_ms=10, max_age_ms=30)
ITEM = TeamSentimentItem("id", "team", "origin", 500_000, 990, 999)


def test_team_aggregation_against_decimal_log_domain():
    rng = Random(150)
    with localcontext() as ctx:
        ctx.prec = 48
        for _ in range(130):
            rows = (ITEM,) + tuple(
                TeamSentimentItem(str(i), "team", f"story{i}", rng.randrange(-10**6, 10**6+1),
                                  rng.randrange(955, 1001), 1000)
                for i in range(15)
            )
            pairs = [(r.score_ppm, (-(D(1000 - r.published_ms) / 10) * D(2).ln()).exp())
                     for r in rows if r.published_ms >= 970]
            total = sum(w for _, w in pairs)
            expected = sum(D(s) * w for s, w in pairs) / total / 10**6
            out = team_sentiment_score(tuple(reversed(rows)), **ARGS)
            assert out.score == pytest.approx(float(expected), abs=2e-15)
            assert out.weight_total == pytest.approx(float(total), rel=5e-15)
            assert out.eligible_stories == len(pairs)
            assert out.excluded_old == len(rows) - len(pairs)


@pytest.mark.parametrize("item", [
    ITEM, replace(ITEM, document_id="new"), replace(ITEM, original_story_id="new"),
    replace(ITEM, document_id="new", original_story_id="new", team_id="wrong"),
    replace(ITEM, document_id="new", original_story_id="new", score_ppm=1_000_001),
    replace(ITEM, document_id="new", original_story_id="new", available_ms=1001),
])
def test_bad_team_items(item):
    with pytest.raises(ValueError):
        team_sentiment_score((ITEM, item), **ARGS)


def test_missing_is_not_neutral():
    with pytest.raises(ValueError, match="no eligible"):
        team_sentiment_score((replace(ITEM, published_ms=969),), **ARGS)
    assert team_sentiment_score((replace(ITEM, score_ppm=0),), **ARGS).score == 0
