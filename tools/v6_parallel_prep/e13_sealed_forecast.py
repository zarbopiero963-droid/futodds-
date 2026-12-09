"""Outcome-free E13 forecast preparation; offline only, never promotion.

This interface checks split pins and the caller's row claims, not whether the
caller acquired data from an independent, authentic source. It neither reads
nor scores holdout outcomes. Keep this output private until a separate scorer
has verified that the forecasts were durably sealed before opening outcomes.
"""
from dataclasses import dataclass
from hmac import compare_digest
import re
from fractions import Fraction

from e13_history_model import (
    CONFIG, Match, _identity, frozen_fingerprints,
)
from e13_training_receipt import digest, evidence_utc


@dataclass(frozen=True, slots=True)
class ForecastTarget:
    key: str
    home: str
    away: str
    league: str
    kickoff: str
    cutoff: str


# Separate from the byte-pinned checkpoint runner. The parity test fails if
# this restricted forecast path drifts from its legacy scored counterpart.
def _design_partition(targets, donors):
    result = []
    donors = sorted(donors,key=lambda x:(x[1],x[3].key))
    for cut, _, _, target in targets:
        eligible = [r for _,__,arrived,r in donors if arrived < cut]
        home = [(r.hg if target.home == r.home else r.ag) for r in eligible
                if target.home in (r.home,r.away)][-CONFIG["window"]:]
        away = [(r.hg if target.away == r.home else r.ag) for r in eligible
                if target.away in (r.home,r.away)][-CONFIG["window"]:]
        if min(len(home),len(away)) < CONFIG["team_min"] or len(eligible) < CONFIG["league_min"]:
            continue
        score = (Fraction(sum(home),len(home))+Fraction(sum(away),len(away))+
                 Fraction(sum(r.hg+r.ag for r in eligible),len(eligible)))/2
        bucket = "low" if score < Fraction(CONFIG["lower"]) else (
            "high" if score >= Fraction(CONFIG["upper"]) else "middle")
        result.append((target.key,cut.isoformat(),bucket))
    return result


def _labelled(partition, parsed):
    outcomes = {r.key: int(r.hg+r.ag>=3) for _,_,_,r in parsed}
    return [(*row, outcomes[row[0]]) for row in partition]


def _fit_partition(fitting, league):
    # A fit must be meaningful; an evaluation split can legitimately have
    # one observed class or no support with sufficient feature history.
    if len(fitting) < 6 or {x[-1] for x in fitting} != {0,1}:
        raise ValueError("insufficient fitting support/label classes")
    prior = Fraction(1+sum(x[-1] for x in fitting),2+len(fitting))
    buckets = {}
    supports = {}
    for key in ("low","middle","high"):
        labels = [r[-1] for r in fitting if r[2] == key]
        weight = CONFIG["bucket_prior_weight"]
        buckets[key] = (sum(labels)+weight*prior)/(len(labels)+weight)
        supports[key] = len(labels)
    if sum(count>0 for count in supports.values()) < 2:
        raise ValueError("feature does not separate fitting support")
    model = {"league":league,"config_sha256":digest(CONFIG),"fit_sha256":digest(fitting),
             "baseline":str(prior),"buckets":{k:str(v) for k,v in buckets.items()},
             "bucket_fit_counts":supports}
    return model, prior, buckets


def forecast_only(donors, targets, *, league, expected_donor_sha256, expected_target_sha256):
    """Fit the existing CPU model and forecast preselected, score-free targets."""
    if (type(donors) not in (tuple, list) or type(targets) not in (tuple, list)
        or not donors or not targets or len(donors)+len(targets) > 1200
        or not _identity(league)):
        raise ValueError("invalid bounded history and league")
    if any(type(pin) is not str or re.fullmatch(r"[a-f0-9]{64}", pin) is None
           for pin in (expected_donor_sha256, expected_target_sha256)):
        raise ValueError("both external split pins required")
    keys, clocks = set(), set()

    def clocks_for(row):
        if (not all(map(_identity, (row.key, row.home, row.away)))
            or row.home == row.away or row.league != league):
            raise ValueError("invalid fixture identity or competition")
        cut, kick = map(evidence_utc, (row.cutoff, row.kickoff))
        if not cut < kick:
            raise ValueError("target or donor cutoff must precede kickoff")
        sides = {(kick, row.home), (kick, row.away)}
        if row.key in keys or clocks.intersection(sides):
            raise ValueError("duplicate or simultaneous same-team fixture")
        keys.add(row.key)
        clocks.update(sides)
        return cut, kick

    parsed = {"fit": [], "calibration": [], "holdout": []}
    for donor in donors:
        if type(donor) is not Match or donor.stage not in ("fit", "calibration"):
            raise ValueError("only fitting and calibration Match donors accepted")
        cut, kick = clocks_for(donor)
        arrived = evidence_utc(donor.available)
        if (donor.availability != "CALLER_ATTESTED" or not kick < arrived
            or any(type(g) is not int or not 0 <= g <= 100 for g in (donor.hg, donor.ag))):
            raise ValueError("invalid donor score or claimed availability")
        parsed[donor.stage].append((cut, kick, arrived, donor))
    for target in targets:
        if type(target) is not ForecastTarget:
            raise ValueError("score-free ForecastTarget required")
        cut, kick = clocks_for(target)
        parsed["holdout"].append((cut, kick, None, target))
    for stage in parsed:
        if not parsed[stage]:
            raise ValueError("all chronological stages required")
        parsed[stage].sort(key=lambda row: (row[0], row[3].key))
    for previous, following in (("fit", "calibration"), ("calibration", "holdout")):
        if max(x[2] for x in parsed[previous]) >= parsed[following][0][0]:
            raise ValueError("publication crosses chronological split")

    history = parsed["fit"] + parsed["calibration"]
    split = frozen_fingerprints(
        [(k, a, r) for _, k, a, r in history],
        [(c, k, r) for c, k, _, r in parsed["holdout"]],
    )
    if not (compare_digest(split["donor_sha256"], expected_donor_sha256)
            and compare_digest(split["target_sha256"], expected_target_sha256)):
        raise ValueError("external split pin mismatch")

    fitting = _labelled(_design_partition(parsed["fit"], parsed["fit"]), parsed["fit"])
    model, _, buckets = _fit_partition(fitting, league)
    forecasts = tuple((key, cut, str(buckets[bucket]))
                      for key, cut, bucket in _design_partition(parsed["holdout"], history))
    return {"scope": "CALLER_ATTESTED_FORECAST_ONLY", "promotion": False,
            "model_sha256": digest(model), **split,
            "forecast_sha256": digest(forecasts), "forecasts": forecasts,
            "excluded_insufficient_history": len(targets)-len(forecasts)}
