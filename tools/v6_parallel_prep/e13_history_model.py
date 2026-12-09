"""E13 isolated CPU score-history model; offline research, never promotion."""
from contextlib import nullcontext
from dataclasses import asdict, dataclass
from datetime import datetime
from fractions import Fraction
from math import log, log1p
import re

from e13_training_receipt import digest, utc

STAGES = ("fit", "calibration", "holdout")
CONFIG = {"market": "over_2_5_regulation", "window": 5, "team_min": 3,
          "league_min": 10, "lower": "23/10", "upper": "14/5",
          "bucket_prior_weight": 8, "baseline_prior": [1, 1],
          "calibration": "diagnostics_only", "holdout_history": "freeze_fit_calibration"}


@dataclass(frozen=True)
class Match:
    key: str
    home: str
    away: str
    stage: str
    kickoff: str
    cutoff: str
    available: str
    availability: str
    hg: int
    ag: int
    league: str


def _identity(x):
    return isinstance(x, str) and bool(x.strip())


def frozen_fingerprints(donors, hold):
    """The two fingerprints include identities only inside the private digest.

    Donors: canonical score, stage, scope and availability for both fit and
    calibration; targets: kickoff/cutoff and identity, never outcome/publication.
    Canonical instants and stable within-stage ordering bind the true bounds.
    """
    donors = sorted(donors, key=lambda x: (x[0],x[2].key))
    hold = sorted(hold, key=lambda x: (x[0],x[2].key))
    return {
        "donor_sha256": digest([dict(asdict(r),kickoff=k.isoformat(),available=a.isoformat(),
                                     cutoff=utc(r.cutoff).isoformat()) for k,a,r in donors]),
        "target_sha256": digest([(c.isoformat(),k.isoformat(),r.key,r.league,r.home,r.away,"holdout")
                                 for c,k,r in hold]),
    }


def train(matches, *, league, lineage, research_estimated=False):
    return _train(matches, league=league, lineage=lineage,
                  research_estimated=research_estimated)


def _train(matches, *, league, lineage, research_estimated=False, phase=lambda _: nullcontext()):
    with phase("input_validation"):
        if not isinstance(matches, (list, tuple)) or not 1 <= len(matches) <= 1200:
            raise ValueError("invalid bounded history")
        if not _identity(league) or type(research_estimated) is not bool:
            raise ValueError("stable league identity and explicit provenance mode required")
        if (type(lineage) is not dict or set(lineage) != {"source_sha256", "manifest_sha256"}
            or any(type(v) is not str or re.fullmatch(r"[a-f0-9]{64}",v) is None for v in lineage.values())):
            raise ValueError("stable source+manifest SHA-256 lineage pins required")
        parsed = {stage: [] for stage in STAGES}
        keys, identities, clocks = set(), set(), set()
        for r in matches:
            if type(r) is not Match or not all(map(_identity, (r.key,r.home,r.away))) or r.home == r.away:
                raise ValueError("invalid stable fixture/team identity")
            if not _identity(r.league) or r.league != league:
                raise ValueError("mixed or missing competition identity")
            if r.key in keys or r.stage not in STAGES:
                raise ValueError("duplicate match or invalid stage")
            keys.add(r.key)
            if r.availability not in ("CALLER_ATTESTED", "ESTIMATED_OFFLINE"):
                raise ValueError("missing or unsupported availability provenance")
            if r.availability == "ESTIMATED_OFFLINE" and not research_estimated:
                raise ValueError("estimated input requires offline research opt-in")
            cut, kick, arrived = map(utc,(r.cutoff,r.kickoff,r.available))
            if not cut < kick < arrived or any(type(g) is not int or not 0 <= g <= 100 for g in (r.hg,r.ag)):
                raise ValueError("invalid kickoff/publication or regulation goals")
            identity = kick, r.home, r.away
            if identity in identities or any((kick,team) in clocks for team in (r.home,r.away)):
                raise ValueError("duplicate or simultaneous same-team fixture")
            identities.add(identity)
            clocks.update((kick,team) for team in (r.home,r.away))
            parsed[r.stage].append((cut,kick,arrived,r))
        for stage in STAGES:
            parsed[stage].sort(key=lambda row: (row[0], row[3].key))
            if not parsed[stage]:
                raise ValueError("all chronological stages required")
        for previous, following in zip(STAGES, STAGES[1:]):
            if max(x[2] for x in parsed[previous]) >= parsed[following][0][0]:
                raise ValueError("publication crosses chronological split")

    def design(targets, donors):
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
            result.append((target.key,cut.isoformat(),bucket,int(target.hg+target.ag>=3)))
        return result

    # Calibration is a diagnostic split, not a threshold/model selection set.
    with phase("feature_preparation"):
        fitting = design(parsed["fit"], parsed["fit"])
        calibration = design(parsed["calibration"], parsed["fit"])
        holdout = design(parsed["holdout"], parsed["fit"]+parsed["calibration"])
    with phase("training"):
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
    def assess(split):
        p = [buckets[k] for _,__,k,y in split]
        y = [y for _,__,k,y in split]
        def metrics(ps):
            if not y:
                return None
            return {"brier":float(sum((v-t)**2 for v,t in zip(ps,y))/len(y)),
                    "log_loss":-sum(log(float(v)) if t else log1p(-float(v)) for v,t in zip(ps,y))/len(y)}
        cohort = [r[:2] for r in split]
        return {"rows":len(split),"baseline":metrics([prior]*len(y)),"scores":metrics(p),
                "label_support": ("BOTH_CLASSES" if len(set(y)) == 2 else "SINGLE_CLASS" if y else "NO_SCORABLE_SUPPORT"),
                "cohort_sha256":digest(cohort),
                "prediction_sha256":digest([(i,c,str(v)) for (i,c),v in zip(cohort,p)])}
    model_sha = digest(model)
    custody = {"scope": "CALLER_ATTESTED_LINEAGE", "league": league,
               "source_sha256": lineage["source_sha256"], "manifest_sha256": lineage["manifest_sha256"],
               "model_sha256": model_sha}
    scope = "ESTIMATED_OFFLINE" if research_estimated else "CALLER_ATTESTED_OFFLINE"
    with phase("backtest"):
        holdout_eval=assess(holdout)
    with phase("calibration_diagnostic"):
        calibration_eval=assess(calibration)
    frozen=frozen_fingerprints([(k,a,r) for _,k,a,r in parsed["fit"]+parsed["calibration"]],
                                [(c,k,r) for c,k,_,r in parsed["holdout"]])
    receipt={**custody,"model_scope":scope,"production":False,"promotion":False,**frozen,
             "forecast_sha256":holdout_eval["prediction_sha256"],"forecast_count":holdout_eval["rows"]}
    return {"scope":scope,
            "production":False,"promotion":False,"model":model,"model_sha256":model_sha,
            "lineage":custody, "lineage_receipt_sha256":digest(custody),
            "frozen_receipt":receipt,"frozen_receipt_sha256":digest(receipt),
            "fit_rows":len(fitting),"calibration":calibration_eval,"holdout":holdout_eval,
            "excluded_insufficient_history":{k:len(parsed[k])-len(rows) for k,rows in
            (("fit",fitting),("calibration",calibration),("holdout",holdout))}}
