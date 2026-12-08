"""E13 isolated model checkpoint and holdout replay, no training on restore."""
from fractions import Fraction
from hashlib import sha256
from hmac import compare_digest
import json
import re

from e13_history_model import CONFIG, Match, frozen_fingerprints
from e13_training_receipt import digest, utc

_SCHEMA = "e13.offline.frozen-holdout/1"
_BUCKETS = ("low","middle","high")
_MAX_BYTES = 16_384


def _sha(s):
    return type(s) is str and re.fullmatch(r"[a-f0-9]{64}",s) is not None


def _id(s):
    return type(s) is str and 0 < len(s) <= 128 and bool(s.strip())


def _exact(value, fields):
    if type(value) is not dict or set(value) != set(fields):
        raise ValueError("unexpected checkpoint fields")


def _prob(raw):
    if type(raw) is not str or re.fullmatch(r"[1-9][0-9]{0,20}/[1-9][0-9]{0,20}",raw) is None:
        raise ValueError("invalid bounded rational")
    p = Fraction(raw)
    if not 0 < p < 1 or str(p) != raw:
        raise ValueError("noncanonical or invalid probability")
    return p


def _strict_pairs(pairs):
    values = {}
    for key,value in pairs:
        if key in values:
            raise ValueError("duplicate checkpoint field")
        values[key]=value
    return values


def _stable_input(rows, league):
    if not isinstance(rows,(list,tuple)) or not 1 <= len(rows) <= 1200:
        raise ValueError("invalid bounded replay rows")
    donors, hold = [], []
    ids, identities = set(),set()
    for r in rows:
        if (type(r) is not Match or not all(map(_id,(r.key,r.home,r.away,r.league)))
            or r.home==r.away or r.league!=league or r.key in ids):
            raise ValueError("inconsistent replay identity")
        ids.add(r.key)
        cut,kick = map(utc,(r.cutoff,r.kickoff))
        if not cut < kick or any((kick,team) in identities for team in (r.home,r.away)):
            raise ValueError("invalid replay cutoff or fixture overlap")
        identities.update((kick,team) for team in (r.home,r.away))
        if r.stage=="holdout":
            # Evaluation labels and target publication cannot drive a forecast.
            hold.append((cut,kick,r))
        elif r.stage in ("fit","calibration"):
            available=utc(r.available)
            if (available<=kick or r.availability not in ("ESTIMATED_OFFLINE","CALLER_ATTESTED")
                or any(type(g) is not int or not 0<=g<=100 for g in (r.hg,r.ag))):
                raise ValueError("invalid frozen donor input")
            donors.append((kick,available,r))
        else:
            raise ValueError("unknown replay stage")
    if not donors or not hold or max(available for _,available,_ in donors) >= min(c for c,_,_ in hold):
        raise ValueError("frozen donors must precede every holdout cutoff")
    return sorted(donors,key=lambda x:(x[0],x[2].key)),sorted(hold,key=lambda x:(x[0],x[2].key))


def _envelope(payload):
    return {"scope":"CALLER_ATTESTED_LINEAGE","model_scope":payload["scope"],
            "league":payload["model"]["league"],"model_sha256":payload["model_sha256"],
            "source_sha256":payload["lineage"]["source_sha256"],
            "manifest_sha256":payload["lineage"]["manifest_sha256"],
            "production":False,"promotion":False,"donor_sha256":payload["donor_sha256"],
            "target_sha256":payload["target_sha256"],"forecast_sha256":payload["forecast_sha256"],
            "forecast_count":payload["forecast_count"]}


def _validate(payload, lineage, code_sha):
    _exact(payload,("schema","scope","promotion","code_sha256","lineage","model","model_sha256",
                    "donor_sha256","target_sha256","forecast_sha256","forecast_count","frozen_receipt_sha256"))
    _exact(lineage,("source_sha256","manifest_sha256"))
    if (payload["schema"]!=_SCHEMA or payload["scope"]!="ESTIMATED_OFFLINE"
        or payload["promotion"] is not False or payload["code_sha256"]!=code_sha or
        payload["lineage"]!=lineage or not all(_sha(v) for v in lineage.values()) or
        not all(_sha(payload[key]) for key in ("code_sha256","model_sha256","donor_sha256",
                                            "target_sha256","forecast_sha256","frozen_receipt_sha256"))):
        raise ValueError("checkpoint scope or SHA pins differ")
    model=payload["model"]
    _exact(model,("league","config_sha256","fit_sha256","baseline","buckets","bucket_fit_counts"))
    if (not _id(model["league"]) or model["config_sha256"]!=digest(CONFIG)
         or not _sha(model["fit_sha256"]) or digest(model)!=payload["model_sha256"]):
        raise ValueError("mismatched model manifest")
    _exact(model["buckets"],_BUCKETS)
    _exact(model["bucket_fit_counts"],_BUCKETS)
    counts=list(model["bucket_fit_counts"].values())
    if (any(type(n) is not int or not 0<=n<=1200 for n in counts) or
        sum(counts)>1200 or sum(n>0 for n in counts)<2 or
        type(payload["forecast_count"]) is not int or not 1<=payload["forecast_count"]<=1200):
        raise ValueError("invalid checkpoint support")
    if digest(_envelope(payload))!=payload["frozen_receipt_sha256"]:
        raise ValueError("frozen receipt envelope does not match checkpoint")
    _prob(model["baseline"])
    return {k:_prob(v) for k,v in model["buckets"].items()}


def _replay(donors, hold, probabilities):
    outputs=[]
    for cut,_,target in hold:
        # All donors are frozen from fit/calibration and globally known before
        # the earliest holdout cutoff. Still enforce strict per-row availability.
        eligible=[r for _,available,r in donors if available<cut]
        home=[r.hg if target.home==r.home else r.ag for r in eligible
              if target.home in (r.home,r.away)][-CONFIG["window"]:]
        away=[r.hg if target.away==r.home else r.ag for r in eligible
              if target.away in (r.home,r.away)][-CONFIG["window"]:]
        if min(len(home),len(away))<CONFIG["team_min"] or len(eligible)<CONFIG["league_min"]:
            continue
        score=(Fraction(sum(home),len(home))+Fraction(sum(away),len(away))+
               Fraction(sum(r.hg+r.ag for r in eligible),len(eligible)))/2
        k="low" if score<Fraction(CONFIG["lower"]) else "high" if score>=Fraction(CONFIG["upper"]) else "middle"
        outputs.append((target.key,cut.isoformat(),str(probabilities[k])))
    return len(outputs),digest(outputs)


def freeze(report, rows, *, lineage, code_sha):
    """Package one already-fitted report; never fit in this module."""
    if (report["scope"]!="ESTIMATED_OFFLINE" or report["production"] is not False
        or report["promotion"] is not False):
        raise ValueError("only unpromoted estimated research model allowed")
    model=report["model"]
    _exact(lineage,("source_sha256","manifest_sha256"))
    custody={**lineage,"scope":"CALLER_ATTESTED_LINEAGE",
             "league":model["league"],"model_sha256":report["model_sha256"]}
    if report["lineage"]!=custody or report["lineage_receipt_sha256"]!=digest(custody):
        raise ValueError("foreign or mismatched report custody")
    donors,hold=_stable_input(rows,model["league"])
    pins=frozen_fingerprints(donors,hold)
    payload={"schema":_SCHEMA,"scope":"ESTIMATED_OFFLINE","promotion":False,"code_sha256":code_sha,
             "lineage":dict(lineage),"model":model,"model_sha256":report["model_sha256"],**pins,
             "forecast_sha256":report["holdout"]["prediction_sha256"],"forecast_count":report["holdout"]["rows"],
             "frozen_receipt_sha256":report["frozen_receipt_sha256"]}
    if report["frozen_receipt"]!=_envelope(payload):
        raise ValueError("frozen donor/target or scope receipt differs from fitted run")
    probabilities=_validate(payload,lineage,code_sha)
    if _replay(donors,hold,probabilities)!=(payload["forecast_count"],payload["forecast_sha256"]):
        raise ValueError("initial freeze does not reproduce fit receipt")
    return json.dumps(payload,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")


def restore(raw, rows, *, expected_sha, lineage, code_sha):
    """Validate an external SHA before parsing, never execute a checkpoint."""
    if (type(raw) is not bytes or not 1<=len(raw)<=_MAX_BYTES or not _sha(expected_sha)
        or not compare_digest(sha256(raw).hexdigest(),expected_sha)):
        raise ValueError("checkpoint SHA or byte limit")
    try:
        payload=json.loads(raw,object_pairs_hook=_strict_pairs)
    except (ValueError,RecursionError) as exc:
        raise ValueError("invalid checkpoint JSON") from exc
    probabilities=_validate(payload,lineage,code_sha)
    donors,hold=_stable_input(rows,payload["model"]["league"])
    if frozen_fingerprints(donors,hold)!={k:payload[k] for k in ("donor_sha256","target_sha256")}:
        raise ValueError("frozen donor/target pins differ")
    count, forecast=_replay(donors,hold,probabilities)
    if (count,forecast)!=(payload["forecast_count"],payload["forecast_sha256"]):
        raise ValueError("restored forecasts disagree with receipt")
    return {"scope":"ESTIMATED_OFFLINE","promotion":False,"model_sha256":payload["model_sha256"],
            "forecast_sha256":forecast,"forecast_count":count}
