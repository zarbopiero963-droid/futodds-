"""Offline gate for one preregistered league/market pair; never deploys a model."""
from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from math import fsum, isfinite, log
from random import Random
import json
import re


VALID_MARKETS = frozenset({"1x2_ft", "over_under_2_5_ft", "btts_ft", "correct_score_ft"})
SHA = re.compile(r"[0-9a-f]{64}")
EPS = 1e-15


@dataclass(frozen=True)
class Protocol:
    league: str
    market: str
    champion_sha256: str
    challenger_sha256: str
    eligibility_rule_sha256: str
    frozen_at: str
    selection_cutoff: str
    latest_inspected_cutoff: str
    confirm_start: str
    confirm_end: str  # exclusive
    labels: tuple[str, ...]
    family_size: int = 1  # preregistered comparison family, not a result-derived count
    min_matches: int = 100
    min_weeks: int = 10
    min_window_matches: int = 30
    log_loss_margin: float = 0.001
    brier_allowance: float = 0.005
    ece_allowance: float = 0.02
    bootstrap_draws: int = 4000
    seed: int = 20261205

    def digest(self):
        return sha256(json.dumps(asdict(self), sort_keys=True, allow_nan=False,
                                 separators=(",", ":"), ensure_ascii=True).encode()).hexdigest()


@dataclass(frozen=True)
class PairedForecast:
    match_ref: str
    league: str
    market: str
    kickoff_utc: str
    cutoff_utc: str  # shared decision cutoff for the paired vectors
    result_available_utc: str
    actual: int
    champion: tuple[float, ...]
    challenger: tuple[float, ...]
    champion_artifact_sha256: str
    challenger_artifact_sha256: str
    champion_fit_max_available_utc: str
    challenger_fit_max_available_utc: str
    # Complete, explicit joint score PMFs; None means no coherence proof.
    champion_joint: tuple[tuple[int, int, float], ...] | None = None
    challenger_joint: tuple[tuple[int, int, float], ...] | None = None


def _utc(value):
    v = datetime.fromisoformat(value)
    if v.tzinfo is None or v.utcoffset() != timedelta():
        raise ValueError("UTC timestamps required")
    return v.astimezone(timezone.utc)


def probabilities(v, classes):
    if (type(v) is not tuple or len(v) != classes or
            any(type(x) not in (int, float) or not isfinite(x) or not 0 <= x <= 1 for x in v)
            or abs(fsum(v) - 1) > 1e-9):
        raise ValueError("Malformed probability distribution")


def projection(joint, market, labels):
    """Project a complete 90-minute score PMF. Missing tail mass is not normalized."""
    if type(joint) is not tuple or not 1 <= len(joint) <= 2500:
        raise ValueError("Joint distribution missing or exceeds guard")
    seen, groups = set(), {v: [] for v in labels}
    expected = {"1x2_ft": {"1","X","2"}, "over_under_2_5_ft":{"OVER","UNDER"},
                "btts_ft":{"YES","NO"}}
    if market in expected and set(labels) != expected[market]:
        raise ValueError("Unexpected market class labels")
    if market == "correct_score_ft" and (
        "OTHER" not in labels or any(label != "OTHER" and not re.fullmatch(r"[0-9]{1,2}-[0-9]{1,2}",label) for label in labels)
    ):
        raise ValueError("Correct Score requires explicit score labels and OTHER")
    for h, a, p in joint:
        if (type(h) is not int or type(a) is not int or not (0 <= h <= 99 and 0 <= a <= 99)
                or (h,a) in seen or type(p) not in (float,int) or not isfinite(p) or not 0 <= p <= 1):
            raise ValueError("Invalid joint support")
        seen.add((h,a))
        if market == "1x2_ft":
            k = "1" if h > a else "2" if h < a else "X"
        elif market == "over_under_2_5_ft":
            k = "OVER" if h + a > 2.5 else "UNDER"
        elif market == "btts_ft":
            k = "YES" if h and a else "NO"
        elif market == "correct_score_ft":
            score = f"{h}-{a}"
            k = score if score in groups else "OTHER"
        else:
            raise ValueError("Unsupported projection")
        groups[k].append(p)
    out = tuple(fsum(groups[x]) for x in labels)
    probabilities(out,len(labels))
    return out


def _metrics(pairs):
    """Log Loss, multiclass Brier, macro classwise fixed ten-bin ECE, accuracy."""
    count = len(pairs)
    classes = len(pairs[0][0])
    logs, briers, hits = [], [], 0
    bins = defaultdict(lambda: [0,0.0,0])
    for p,y in pairs:
        logs.append(-log(max(EPS,p[y])))
        briers.append(fsum((q - int(i == y))**2 for i,q in enumerate(p)))
        hits += max(range(classes), key=p.__getitem__) == y
        for i,q in enumerate(p):
            cell = bins[i,min(9,int(q*10))]
            cell[0] += 1
            cell[1] += q
            cell[2] += i == y
    return {"log_loss":fsum(logs)/count,"brier":fsum(briers)/count,
            "ece":fsum(abs(n-p) for _,p,n in bins.values())/(count*classes),
            "accuracy":hits/count}


def _quantile(v, q):
    v = sorted(v)
    i = (len(v)-1)*q
    a = int(i)
    return v[a] + (v[min(a+1,len(v)-1)]-v[a])*(i-a)


def _upper_bounds(by_week, draws, seed, alpha):
    weeks = [by_week[k] for k in sorted(by_week)]
    rng = Random(seed)
    dist = defaultdict(list)
    for _ in range(draws):
        sample = [x for i in rng.choices(range(len(weeks)), k=len(weeks)) for x in weeks[i]]
        ch = _metrics([(x.champion,x.actual) for x in sample])
        ca = _metrics([(x.challenger,x.actual) for x in sample])
        for k in ("log_loss","brier","ece"):
            dist[k].append(ca[k]-ch[k])
    return {k:_quantile(v,1-alpha) for k,v in dist.items()}


def evaluate(plan, *, expected_protocol_sha256, expected_match_refs, rows, evaluated_utc):
    """Evaluate one fixed holdout against independently committed protocol and cohort.

    Callers must establish provenance of the expected digest, eligibility rule,
    cohort and all availability timestamps outside this pure function.
    """
    if not SHA.fullmatch(expected_protocol_sha256) or expected_protocol_sha256 != plan.digest():
        raise ValueError("Frozen protocol mismatch")
    if (not plan.league.strip() or plan.market not in VALID_MARKETS or len(plan.labels) < 2
            or len(set(plan.labels)) != len(plan.labels)
            or not all(SHA.fullmatch(x) for x in (plan.champion_sha256, plan.challenger_sha256,
                                                 plan.eligibility_rule_sha256))
            or plan.champion_sha256 == plan.challenger_sha256
            or not 1 <= plan.family_size <= 10 or not 100 <= plan.min_matches
            or not 10 <= plan.min_weeks or not 30 <= plan.min_window_matches
            or not 4000 <= plan.bootstrap_draws <= 20000
            or not isfinite(plan.log_loss_margin) or not 0 < plan.log_loss_margin <= 1
            or not 0 <= plan.brier_allowance <= 0.005 or not 0 <= plan.ece_allowance <= 0.02):
        raise ValueError("Invalid frozen protocol")
    selection, freeze, inspected = map(_utc,(plan.selection_cutoff,plan.frozen_at,plan.latest_inspected_cutoff))
    start,end,now = map(_utc,(plan.confirm_start,plan.confirm_end,evaluated_utc))
    if not (selection <= freeze and inspected <= freeze < start < end):
        raise ValueError("Confirmation window is not strictly uninspected and later than the freeze")
    out = {"protocol_sha256":expected_protocol_sha256,"deployment_authorized":False,
           "league":plan.league,"market":plan.market,
           "decision":"INCONCLUSIVE","n":0,"reason":"CONFIRMATION_WINDOW_NOT_CLOSED"}
    if now < end:
        return out
    cohort = tuple(expected_match_refs)
    if not all(type(k) is str and k for k in cohort) or len(cohort) != len(set(cohort)):
        raise ValueError("Expected matched cohort is not unique")
    cohort = set(cohort)
    seen, by_week, windows, ordered = set(), defaultdict(list), defaultdict(list), []
    for r in rows:
        cutoff,kickoff,observed,ch_fit,ca_fit = map(_utc,(
            r.cutoff_utc,r.kickoff_utc,r.result_available_utc,r.champion_fit_max_available_utc,
            r.challenger_fit_max_available_utc))
        if (r.match_ref not in cohort or r.match_ref in seen or (r.league,r.market) != (plan.league,plan.market)
                or not (start <= cutoff < end and max(ch_fit,ca_fit) <= cutoff < kickoff < observed <= now)
                or (r.champion_artifact_sha256,r.challenger_artifact_sha256) != (plan.champion_sha256,plan.challenger_sha256)
                or type(r.actual) is not int or not 0 <= r.actual < len(plan.labels)):
            raise ValueError("Cohort, provenance or point-in-time contract failed")
        probabilities(r.champion,len(plan.labels))
        probabilities(r.challenger,len(plan.labels))
        for vector,joint in ((r.champion,r.champion_joint),(r.challenger,r.challenger_joint)):
            if joint is None:
                out["reason"] = "MISSING_JOINT_COHERENCE_EVIDENCE"
                return out
            if any(abs(a-b)>1e-9 for a,b in zip(vector,projection(joint,plan.market,plan.labels))):
                raise ValueError("Forecast disagrees with its joint market projection")
        seen.add(r.match_ref)
        ordered.append((cutoff,r))
    if seen != cohort:
        out["n"] = len(seen)
        out["reason"] = "INCOMPLETE_MATCHED_COHORT"
        return out
    for cutoff,r in sorted(ordered,key=lambda x:(x[0],x[1].match_ref)):
        d = cutoff.date()
        by_week[d - timedelta(days=d.weekday())].append(r)
        windows[min(2,int(3*(cutoff-start)/(end-start)))].append(r)
    out.update(n=len(seen),utc_week_blocks=len(by_week),
               windows=[len(windows[i]) for i in range(3)])
    if len(seen) < plan.min_matches or len(by_week) < plan.min_weeks or min(out["windows"]) < plan.min_window_matches:
        out["reason"] = "INSUFFICIENT_MATCHES_OR_TEMPORAL_BLOCKS"
        return out

    def pair_metrics(group):
        return (_metrics([(r.champion,r.actual) for r in group]),
                _metrics([(r.challenger,r.actual) for r in group]))

    ch,ca = pair_metrics([r for _,r in ordered])
    out.update(champion=ch,challenger=ca,delta={k:ca[k]-ch[k] for k in ch})
    # Conservative adjustment for three preregistered metrics in each paired comparison.
    alpha = 0.05/(3*plan.family_size)
    bounds = _upper_bounds(by_week,plan.bootstrap_draws,plan.seed,alpha)
    window_deltas = []
    for i in range(3):
        x,y = pair_metrics(windows[i])
        window_deltas.append(y["log_loss"]-x["log_loss"])
    out.update(bootstrap="PAIRED_UTC_CALENDAR_WEEK_CLUSTERS",upper_bounds=bounds,
               one_sided_alpha=alpha,window_log_loss_delta=window_deltas)
    if (bounds["log_loss"] < -plan.log_loss_margin and bounds["brier"] <= plan.brier_allowance
            and bounds["ece"] <= plan.ece_allowance and all(d <= 0 for d in window_deltas)):
        out.update(decision="REVIEW_CHALLENGER",reason="FROZEN_OFFLINE_GATES_MET_NO_AUTOMATIC_PROMOTION")
    elif out["delta"]["log_loss"] >= 0:
        out.update(decision="KEEP_CHAMPION",reason="NO_OBSERVED_LOG_LOSS_IMPROVEMENT")
    else:
        out["reason"] = "UNCERTAIN_OR_SECONDARY_GUARD_FAILED"
    return out


def coherent_bundle(joint, quotes):
    """Check all four markets from one score PMF before any promotion review.

    Accepts a mapping market -> (ordered labels, probability tuple).
    Independently fitted markets may not be combined until they pass this check.
    """
    if set(quotes) != VALID_MARKETS:
        return False
    for market,(labels,values) in quotes.items():
        if type(labels) is not tuple or len(set(labels)) != len(labels):
            return False
        probabilities(values,len(labels))
        if any(abs(a-b)>1e-9 for a,b in zip(projection(joint,market,labels),values)):
            return False
    return True
