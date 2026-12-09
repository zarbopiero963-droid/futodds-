"""Owner-only archived replay gateway. Observed data are not predictions or fills."""
from dataclasses import dataclass
from hashlib import sha256
import json
import math
from pathlib import Path
import re
from secrets import token_urlsafe
from time import monotonic

_HEX = re.compile(r"[0-9a-f]{64}")
_ALLOWED_STATS = ("shots", "shots_on_target", "corners", "possession", "xg", "yellow_cards", "red_cards")
_SCHEMA = "e59.private-archived-frames.v1"


def safe_label(x, limit=120):
    return x if type(x) is str and 0 < len(x) <= limit else None


def number(v, lower=0):
    return v if type(v) in (int,float) and math.isfinite(v) and lower <= v <= 1e15 else None


@dataclass
class Session:
    mode: str
    i: int = 0
    highwater: int = 0
    retrospective: bool = False
    touched: float = 0

    def advance(self, action, position, count):
        """One shared deterministic cursor transition for manual or automatic callers."""
        if action == "next":
            target = min(self.i + 1, count - 1)
        elif action == "prev":
            target = max(self.i - 1, 0)
        elif action == "seek":
            target = position
            if type(target) is not int or target < 0 or target >= count:
                raise ValueError("unavailable archived snapshot")
            if self.mode == "blind" and target > self.highwater:
                raise ValueError("future snapshot not available")
        elif action == "restart":
            target = 0
        else:
            raise ValueError("unsupported replay action")
        if target < self.i:
            self.retrospective = True
        self.i = target
        self.highwater = max(self.highwater, self.i)
        return self.i


def snapshot_frame(r):
    markets = {}
    for entry in r["levels"]:
        key, sel, side = entry["market"], entry["selection"], entry["side"]
        if not safe_label(key) or not safe_label(sel):
            continue
        side = str(side).upper()
        try:
            price = number(float(entry["price"]),1)
        except (ValueError,TypeError):
            price = None
        # Keep only actually recorded top-of-book levels. Absence isn't zero.
        if side not in ("BACK","LAY") or price is None or price <= 1 or entry["level_ordinal"] != 0:
            continue
        label={"MATCH_ODDS":"1X2","OVER_UNDER_25":"Over/Under 2,5","BOTH_TEAMS_TO_SCORE":"Entrambe segnano"}.get(key,key)
        selection={"HOME":"Casa","DRAW":"Pareggio","AWAY":"Trasferta","YES":"Sì","NO":"No","OVER_2_5":"Over 2,5","UNDER_2_5":"Under 2,5"}.get(sel,sel)
        target = markets.setdefault(label,{}).setdefault(sel,{"label":selection,"back":None,"lay":None})
        k=side.lower()
        if target[k] is not None and target[k] != price:
            raise ValueError("conflicting archived best quote")
        target[k]=price
    score=r.get("score")
    if type(score) is not dict or set(score)!={"home","away"} or any(type(v) is not int or not 0<=v<=30 for v in score.values()):
        score=None
    stats=[]
    observed={"corners":"Corner","attacks":"Attacchi","on_target":"Tiri in porta","off_target":"Tiri fuori",
              "possession_rt":"Possesso","yellowcards":"Ammonizioni","xg":"Gol attesi"}
    for record in r.get("observed_stats",[]):
        name=record.get("name")
        vals=record.get("values_as_archived")
        if name in observed and isinstance(vals,list) and len(vals)==2 and all(safe_label(str(v),30) for v in vals):
            stats.append({"label":observed[name]+" · ordine d’archivio","value":" / ".join(map(str,vals))})
    for item in r.get("observed_score_periods",[]):
        code=item.get("source_period")
        h,a=item.get("home"),item.get("away")
        if code in ("1","2") and type(h) is int and type(a) is int and 0<=h<=30 and 0<=a<=30:
            stats.append({"label":f"Punteggio registrato · periodo {code}","value":f"{h} – {a}"})
    return {"position":r["ordinal"],"clock_label":safe_label(r.get("capture_as_archived")),
            "rel_ms":r["elapsed_us"]//1000,"score":score,"stats":stats,
            "markets":[{"label":k,"runners":list(v.values())} for k,v in sorted(markets.items())]}


class ReplayGateway:
    def __init__(self, path, expected, fixture=None):
        path=Path(path)
        if not path.is_file() or path.is_symlink() or path.stat().st_mode & 0o077:
            raise ValueError("replay archive must be private")
        if path.stat().st_size>12*1024*1024 or not _HEX.fullmatch(expected):
            raise ValueError("unqualified replay archive")
        b=path.read_bytes()
        if sha256(b).hexdigest()!=expected:
            raise ValueError("replay archive digest mismatch")
        evidence=json.loads(b)
        if evidence.get("schema")!=_SCHEMA or not 2 <= len(evidence["frames"])<=10000:
            raise ValueError("unqualified frame count")
        last=-1
        self.frames=[]
        for i,row in enumerate(evidence["frames"]):
            if row["ordinal"]!=i or type(row["elapsed_us"]) is not int or row["elapsed_us"]<=last:
                raise ValueError("unqualified archived order")
            if not isinstance(row["levels"],list) or len(row["levels"])>1800 or not safe_label(row.get("capture_as_archived")):
                raise ValueError("invalid snapshot")
            last=row["elapsed_us"]
            self.frames.append(snapshot_frame(row))
        self.fixture={k:safe_label((fixture or {}).get(k)) for k in ("home","away","competition","date")}
        self.sessions={}
        self.raw_projection = b
        self.raw_projection_hash = expected
        self.assessment_projection = None

    def query(self,p):
        if p.get("match")!="historical-qa" or p.get("mode") not in ("blind","full"):
            raise ValueError("unavailable archived replay")
        mode=p["mode"]
        action=p.get("action","start")
        now=monotonic()
        self.sessions={k:v for k,v in self.sessions.items() if now-v.touched < 60*60}
        if action=="start":
            if len(self.sessions)>=64:
                oldest=min(self.sessions,key=lambda k:self.sessions[k].touched)
                del self.sessions[oldest]
            token=token_urlsafe(24)
            s=self.sessions[token]=Session(mode,touched=now)
        else:
            token=p.get("session")
            s=self.sessions.get(token)
            if s is None or s.mode!=mode:
                raise ValueError("replay expired")
            position=p.get("position")
            if position is not None and not re.fullmatch(r"[0-9]{1,5}",position):
                raise ValueError("invalid replay cursor")
            s.advance(action,None if position is None else int(position),len(self.frames))
            s.touched=now
        nav={"can_prev":s.i>0,"can_next":s.i+1<len(self.frames),"max_revealed":s.highwater,"retrospective":s.retrospective}
        if mode=="full":
            nav["max_position"]=len(self.frames)-1
        return {"status":"OK","session":token,"fixture":self.fixture,"frame":self.frames[s.i],"navigation":nav,
                "mode":mode,"observed_only":True,"settlement_available":False,"verified_pit":False}

    def assistant(self,p):
        if p.get("match")!="historical-qa":
            raise ValueError("unavailable archived replay")
        s=self.sessions.get(p.get("session"))
        if s is None or s.mode!=p.get("mode") or monotonic()-s.touched>=3600:
            raise ValueError("replay expired")
        from e59_live_assistant_assessment import load_projection,assess
        if self.assessment_projection is None:
            self.assessment_projection=load_projection(self.raw_projection,self.raw_projection_hash)
        raw=json.loads(self.raw_projection)
        t=raw["frames"][s.i]["elapsed_us"]
        result=assess(self.assessment_projection,t+1)
        result["position"]=s.i
        cur=result["evidence"]["current_frame_sha256"]
        result["alerts"]=[dict(a,position=s.i) for a in result.get("alerts",[]) if a.get("elapsed_us")==t and a.get("evidence_sha256")==cur]
        return result


def automatic_frames(frames):
    """Advance with the same cursor as interactive replay; yield the observed prefix, not future data."""
    cursor=Session("blind")
    for step in range(len(frames)):
        if step:
            cursor.advance("next",None,len(frames))
        yield frames[cursor.i]
