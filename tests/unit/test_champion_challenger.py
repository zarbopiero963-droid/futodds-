"""Known synthetic forecasts exercise the gate; never a model promotion."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from futodds.engines.champion_challenger import (PairedForecast, Protocol, coherent_bundle,
                                                 evaluate, projection)

START = datetime(2026, 12, 7, tzinfo=timezone.utc)
FIT = "2026-11-30T00:00:00+00:00"
EVAL = "2027-03-16T00:00:00+00:00"
PLAN = Protocol("fixture-league", "1x2_ft", "1"*64, "2"*64, "3"*64,
                "2026-12-05T00:00:00+00:00", FIT, "2026-11-26T23:59:59+00:00",
                START.isoformat(), (START+timedelta(days=84)).isoformat(), ("1","X","2"))
CH = ((1,0,.50),(0,0,.25),(0,1,.25))
CA = ((1,0,.75),(0,0,.15),(0,1,.10))


def sample(weeks=12):
    rows = []
    for week in range(weeks):
        for i in range(10):
            t = START+timedelta(days=7*week+i%5,hours=i)
            rows.append(PairedForecast(str(week*10+i), PLAN.league,PLAN.market,
                (t+timedelta(hours=2)).isoformat(),t.isoformat(),
                (t+timedelta(hours=4)).isoformat(),0,
                (.50,.25,.25),(.75,.15,.10),"1"*64,"2"*64,FIT,FIT,CH,CA))
    return rows


def run(rows, plan=PLAN, *, expected=None, now=EVAL):
    return evaluate(plan,expected_protocol_sha256=plan.digest(),
                    expected_match_refs=expected if expected is not None else [x.match_ref for x in rows],
                    rows=rows,evaluated_utc=now)


def test_constant_known_loss_and_no_automatic_promotion():
    r = run(sample())
    assert r["decision"] == "REVIEW_CHALLENGER"
    assert not r["deployment_authorized"]
    assert r["n"] == 120 and r["utc_week_blocks"] == 12
    assert r["delta"]["log_loss"] == pytest.approx(-0.4054651081081644)
    assert r["upper_bounds"]["log_loss"] == pytest.approx(r["delta"]["log_loss"])
    assert r["delta"]["brier"] == pytest.approx(.095-.375)
    assert r["challenger"]["ece"] == pytest.approx(1/6)
    assert r["challenger"]["accuracy"] == 1
    assert r == run(list(reversed(sample())))


def test_refuse_mutated_protocol_or_inspected_cutoff():
    with pytest.raises(ValueError,match="protocol mismatch"):
        evaluate(replace(PLAN,seed=1),expected_protocol_sha256=PLAN.digest(),rows=[],
                 expected_match_refs=[],evaluated_utc=EVAL)
    with pytest.raises(ValueError,match="uninspected"):
        run([],replace(PLAN,latest_inspected_cutoff="2026-12-08T00:00:00+00:00"))
    assert run([],now=START.isoformat())["reason"] == "CONFIRMATION_WINDOW_NOT_CLOSED"


def test_reject_leakage_wrong_artifact_or_unrelated_market():
    row=sample()[0]
    for altered in (replace(row,actual=3),
                    replace(row,champion_fit_max_available_utc=row.kickoff_utc),
                    replace(row,challenger_artifact_sha256="4"*64),
                    replace(row,result_available_utc=row.cutoff_utc),
                    replace(row,market="btts_ft")):
        with pytest.raises(ValueError,match="point-in-time"):
            run([altered])
    with pytest.raises(ValueError,match="point-in-time"):
        run([row,row], expected=[row.match_ref])


def test_insufficient_or_incomplete_cannot_promote():
    assert run(sample(2))["reason"] == "INSUFFICIENT_MATCHES_OR_TEMPORAL_BLOCKS"
    assert run(sample(2),expected=[x.match_ref for x in sample()])["reason"] == "INCOMPLETE_MATCHED_COHORT"
    assert run([replace(sample()[0],champion_joint=None)])["reason"] == "MISSING_JOINT_COHERENCE_EVIDENCE"


def test_joint_projection_support_and_related_markets():
    j = ((1,0,.4),(1,1,.3),(0,3,.2),(0,0,.1))
    quotes = {"1x2_ft":(("1","X","2"),(.4,.4,.2)),
              "over_under_2_5_ft":(("OVER","UNDER"),(.2,.8)),
              "btts_ft":(("YES","NO"),(.3,.7)),
              "correct_score_ft":(("1-0","OTHER"),(.4,.6))}
    assert coherent_bundle(j,quotes)
    assert not coherent_bundle(j,{**quotes,"btts_ft":(("YES","NO"),(.4,.6))})
    assert not coherent_bundle(j,{"1x2_ft":quotes["1x2_ft"]})
    with pytest.raises(ValueError,match="Malformed"):
        projection(((1,0,.9),),"1x2_ft",("1","X","2"))
    with pytest.raises(ValueError,match="joint support"):
        projection(((1,0,.4),(1,0,.6)),"1x2_ft",("1","X","2"))
    bad = replace(sample()[0],challenger=(.6,.2,.2))
    with pytest.raises(ValueError,match="disagrees"):
        run([bad])


def test_no_improvement_keeps_champion_and_secondary_guard_can_disagree():
    x=[replace(r,actual=2) for r in sample()]
    assert run(x)["decision"] == "KEEP_CHAMPION"
    y=sample()
    y[-40:] = [replace(r,actual=1) for r in y[-40:]]
    d=run(y)
    assert d["delta"]["log_loss"] < 0 and d["window_log_loss_delta"][2] > 0
    assert d["decision"] == "INCONCLUSIVE"
