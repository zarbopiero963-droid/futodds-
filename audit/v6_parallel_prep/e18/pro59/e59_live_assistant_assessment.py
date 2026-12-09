"""Deterministic, read-only LIVE ASSISTANT over a private replay prefix."""
from bisect import bisect_left
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from hmac import compare_digest
import json
import re

HEX = re.compile(r"[0-9a-f]{64}")
CLOCK = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
                   r"(?:\.[0-9]{1,6})?(?:Z|\+00:00)")
DECIMAL_PROB = re.compile(r"[01](?:\.[0-9]{1,12})?")
CLOCKS = frozenset(("SOURCE_LOCAL_UNATTESTED","INDEPENDENT_CLOCK_ATTESTED"))
MARKETS = {"MATCH_ODDS":{"HOME","DRAW","AWAY"},
           "BOTH_TEAMS_TO_SCORE":{"YES","NO"},
           "OVER_UNDER_25":{"OVER_25","UNDER_25"}}
STATS = frozenset(("attacks","corners","off_target","on_target","possession_rt","xg","yellowcards"))
NUM = re.compile(r"(?:0|[1-9][0-9]{0,5})(?:\.[0-9]{1,6})?")
PROJ_KEYS = {"schema","clock_status","interpolation","source_sha256","snapshot_sha256","odds_sha256","frames"}
FRAME_KEYS = {"ordinal","elapsed_us","capture_as_archived","source_timer_raw",
              "observed_score_periods","observed_stats","levels"}
PROOF_KEYS = {"schema","scope","source_sha256","clock_attestation_sha256","frame_sha256",
              "prefix_sha256","model_sha256","feature_contract_sha256","cutoff_utc",
              "latest_feature_observed_utc","artifact_available_utc","fit_latest_label_utc",
              "independent_validation","fixture_key","market","selection","probability"}


@dataclass(frozen=True)
class Projection:
    clocks: tuple
    # Canonically sealed bytes, not mutable raw dictionaries.
    frames: tuple
    clock_status: str
    source_sha256: str
    snapshot_sha256: str
    odds_sha256: str


@dataclass(frozen=True)
class ApprovedQualification:
    """Trusted server configuration only; never populate from a UI request."""
    qualification_sha256: str
    model_sha256: str
    feature_contract_sha256: str
    clock_attestation_sha256: str
    fixture_key: str


def _bytes(v):
    return json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")


def _hash(v):
    return sha256(v).hexdigest()


def _pin(v):
    return type(v) is str and HEX.fullmatch(v) is not None


def _pairs(xs):
    d={}
    for k,v in xs:
        if k in d:
            raise ValueError("duplicate JSON field")
        d[k]=v
    return d


def _read(raw,expected,limit):
    if (type(raw) is not bytes or not 1<=len(raw)<=limit or not _pin(expected)
            or not compare_digest(_hash(raw),expected)):
        raise ValueError("immutable artifact pin mismatch")
    return json.loads(raw.decode("utf-8"),object_pairs_hook=_pairs)


def _clock(t):
    if type(t) is not int or not 0<=t<=7*86_400_000_000:
        raise ValueError("bounded integer elapsed_us required")
    return t


def _shape(x,keys):
    return type(x) is dict and set(x)==keys


def load_projection(raw,expected_sha256):
    p=_read(raw,expected_sha256,20_000_000)
    if (not _shape(p,PROJ_KEYS) or p["schema"]!="e59.private-archived-frames.v1"
            or p["clock_status"] not in CLOCKS or p["interpolation"] is not False
            or not all(_pin(p[k]) for k in ("source_sha256","snapshot_sha256","odds_sha256"))
            or type(p["frames"]) is not list or not 1<=len(p["frames"])<=2000):
        raise ValueError("unexpected private projection")
    clocks,frames=[],[]
    for i,f in enumerate(p["frames"]):
        if not _shape(f,FRAME_KEYS) or type(f["ordinal"]) is not int or f["ordinal"]!=i:
            raise ValueError("broken or unsolicited archive frame identity")
        t=_clock(f["elapsed_us"])
        if (not clocks and t!=0) or (clocks and t<=clocks[-1]):
            raise ValueError("archive frames not strictly ordered")
        clocks.append(t)
        frames.append(_bytes(f))
    return Projection(tuple(clocks),tuple(frames),p["clock_status"],p["source_sha256"],
                      p["snapshot_sha256"],p["odds_sha256"])


def _measure(f):
    periods={}
    for p in f["observed_score_periods"]:
        if (_shape(p,{"source_period","home","away"}) and p["source_period"] in ("1","2")
                and all(type(p[k]) is int and 0<=p[k]<=999 for k in ("home","away"))):
            if p["source_period"] in periods:
                raise ValueError("ambiguous archived score fields")
            periods[p["source_period"]]=p["home"],p["away"]
    stats=set()
    for s in f["observed_stats"]:
        if (_shape(s,{"name","values_as_archived","side_order_attested"}) and s["name"] in STATS
                and s["side_order_attested"] is False and type(s["values_as_archived"]) is list
                and len(s["values_as_archived"])==2 and all(type(x) is str and NUM.fullmatch(x)
                                                             for x in s["values_as_archived"])):
            if s["name"] in stats:
                raise ValueError("ambiguous archived statistics")
            stats.add(s["name"])
    books=set()
    for q in f["levels"]:
        if (_shape(q,{"market","selection","side","level_ordinal","price","size_raw"})
                and q["market"] in MARKETS and q["selection"] in MARKETS[q["market"]]
                and q["side"] in ("back","lay") and type(q["level_ordinal"]) is int
                and 0<=q["level_ordinal"]<=4096):
            books.add((q["market"],q["selection"],q["side"]))
    return periods,stats,books


def _utc(v):
    if type(v) is not str or CLOCK.fullmatch(v) is None:
        raise ValueError("qualified artifact requires externally attested UTC clocks")
    return datetime.fromisoformat(v.replace("Z","+00:00"))


def _qualified(p,frame_sha,prefix_sha,raw,approved,attested_cursor_utc,trusted_fixture_key):
    if p.clock_status!="INDEPENDENT_CLOCK_ATTESTED":
        return None, "UTC_AND_INPUT_AVAILABILITY_NOT_ATTESTED"
    if raw is None or approved is None or attested_cursor_utc is None or trusted_fixture_key is None:
        return None, "NO_APPROVED_MODEL_ARTIFACT_AT_CURSOR"
    try:
        if type(approved) is not ApprovedQualification or not all(
                _pin(getattr(approved,k)) for k in
                ("qualification_sha256","model_sha256","feature_contract_sha256","clock_attestation_sha256")):
            raise ValueError("invalid server proof policy")
        if (type(trusted_fixture_key) is not str or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}",trusted_fixture_key) is None
                or approved.fixture_key!=trusted_fixture_key):
            raise ValueError("fixture identity policy mismatch")
        obj=_read(raw,approved.qualification_sha256,32_768)
        if (not _shape(obj,PROOF_KEYS) or obj["schema"]!="e59.qualification.v1"
                or obj["scope"]!="REPLAY_ONLY" or obj["independent_validation"]!="PASS"):
            raise ValueError("invalid qualification envelope")
        pairs={"frame_sha256":frame_sha,"prefix_sha256":prefix_sha,"source_sha256":p.source_sha256,
               "model_sha256":approved.model_sha256,
               "feature_contract_sha256":approved.feature_contract_sha256,
               "clock_attestation_sha256":approved.clock_attestation_sha256,"fixture_key":trusted_fixture_key}
        if any(obj[k]!=value for k,value in pairs.items()):
            raise ValueError("immutable evidence mismatch")
        cutoff,observed,available,fit=map(_utc,(obj["cutoff_utc"],obj["latest_feature_observed_utc"],
                                                 obj["artifact_available_utc"],obj["fit_latest_label_utc"]))
        if cutoff!=_utc(attested_cursor_utc) or not (observed<=available<cutoff and fit<observed):
            raise ValueError("PIT clock contract not satisfied")
        market,sel,q=obj["market"],obj["selection"],obj["probability"]
        if (market not in MARKETS or sel not in MARKETS[market] or type(q) is not str
                or DECIMAL_PROB.fullmatch(q) is None or not 0<=Fraction(q)<=1):
            raise ValueError("incompatible market or probability")
    except (ValueError,TypeError,KeyError,OverflowError,UnicodeError,RecursionError):
        return None, "PROOF_OR_COMPATIBILITY_REJECTED"
    return {"market":market,"selection":sel,"value_exact":q,"kind":"ATTESTED_REPLAY_ARTIFACT"},None


DESCRIPTIONS={
  "LONG_ARCHIVE_INTERVAL":"L’intervallo osservato tra due registrazioni supera la soglia diagnostica.",
  "NO_MAPPED_ARCHIVE_QUOTES":"Nel fotogramma non risultano livelli di quota associati ai mercati richiesti.",
  "ARCHIVED_SCORE_FIELD_CHANGED":"È cambiato almeno un campo punteggio d’archivio per un periodo esplicito.",
  "ARCHIVE_MARKET_COVERAGE_CHANGED":"È cambiato l’insieme dei mercati con livelli d’archivio associati.",
}


def assess(projection,cursor_us,*,qualification_raw=None,approved=None,attested_cursor_utc=None,
           diagnostic_gap_us=60_000_000,trusted_fixture_key=None):
    """Inspect only frames strictly earlier than cursor; cannot change session."""
    if type(projection) is not Projection or type(diagnostic_gap_us) is not int or diagnostic_gap_us<=0:
        raise ValueError("projection and diagnostic threshold required")
    end=bisect_left(projection.clocks,_clock(cursor_us))
    ev={"source_sha256":projection.source_sha256,"snapshot_sha256":projection.snapshot_sha256,
        "odds_sha256":projection.odds_sha256,"prefix_sha256":None,"current_frame_sha256":None}
    result={"scope":"LIVE_ASSISTANT_READ_ONLY_REPLAY","clock_status":projection.clock_status,
            "pit_certified":False,"status":"INSUFFICIENT_EVIDENCE","probability":None,
            "evidence":ev,"alerts":[],"observations":None,"blockers":["NO_VISIBLE_FRAME"]}
    if end==0:
        return result

    prev=None
    prefix=_hash(b"e59-assessment-prefix-v1")
    active={}
    for i in range(end):
        elapsed=projection.clocks[i]
        raw=projection.frames[i]
        frame_sha=_hash(raw)
        prefix=_hash(bytes.fromhex(prefix)+bytes.fromhex(frame_sha))
        f=json.loads(raw)
        periods,stats,books=_measure(f)
        now={q[0] for q in books}
        flags={"NO_MAPPED_ARCHIVE_QUOTES":True} if not books else {}
        if prev is not None:
            old_clock,old_periods,old_markets=prev
            if elapsed-old_clock>diagnostic_gap_us:
                flags["LONG_ARCHIVE_INTERVAL"]=True
            if any(periods[k]!=old_periods[k] for k in periods.keys() & old_periods.keys()):
                flags["ARCHIVED_SCORE_FIELD_CHANGED"]=(old_periods,periods)
            if old_markets!=now:
                flags["ARCHIVE_MARKET_COVERAGE_CHANGED"]=(old_markets,now)
        if i==end-1:
            result["alerts"]=[{"kind":k,"elapsed_us":elapsed,"description":DESCRIPTIONS[k],
                               "evidence_sha256":frame_sha} for k in sorted(flags) if flags[k]!=active.get(k)]
        active=flags
        prev=elapsed,periods,now
    ev.update(prefix_sha256=prefix,current_frame_sha256=frame_sha)
    result["observations"]={"elapsed_us":elapsed,
                            "archived_score_periods_present":sorted(periods),
                            "statistics_names_present":sorted(stats),
                            "statistics_side_order_attested":False,
                            "markets_with_archived_quotes":sorted(now)}
    probability,blocker=_qualified(projection,frame_sha,prefix,qualification_raw,approved,attested_cursor_utc,trusted_fixture_key)
    result["blockers"]=[blocker] if blocker else []
    if blocker=="UTC_AND_INPUT_AVAILABILITY_NOT_ATTESTED" and approved is None:
        result["blockers"].append("NO_APPROVED_MODEL_ARTIFACT_AT_CURSOR")
    if probability is not None:
        result.update(status="QUALIFIED_ARTIFACT",probability=probability)
    return result
