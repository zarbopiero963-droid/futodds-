"""Private MATCHPILOT PRO archive browser; no publishing, prediction or production writes."""
from argparse import ArgumentParser
import calendar
from collections import Counter
from datetime import date, datetime, timedelta, timezone
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import stat
from time import perf_counter
from urllib.parse import parse_qs, urlsplit
from zoneinfo import ZoneInfo

ZONE_NAME = "Europe/Rome"
ZONE = ZoneInfo(ZONE_NAME)
SCOPE = "PL10_PREMATCH_ARCHIVE"
CLOCK = "SCHEDULE_NOT_PUBLICATION"
FIELDS = ("kickoff", "home", "away", "country", "competition", "season",
          "match_entity_id", "entity_confidence", "entity_class")
ARCHIVED = ("status","home_goals","away_goals","odds_ft_home","odds_ft_draw","odds_ft_away")
MARKET_SCOPE = "PL10_ARCHIVED_1X2_NO_CURRENT_PRICE_NO_PIT"
SCORE_SCOPE = "PL10_ARCHIVED_FT_UNAUTHENTICATED"
SHA = re.compile(r"[a-f0-9]{64}")
DAY = re.compile(r"\d{4}-\d{2}-\d{2}")
MONTH = re.compile(r"\d{4}-\d{2}")
ID = re.compile(r"0|[1-9][0-9]{0,6}")
DIGITS = {"s": 0, "ms": 3, "us": 6, "ns": 9}
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
STATIC = {
          "/responsive.html":("responsive.html","text/html; charset=utf-8"),
          "/responsive.css":("responsive.css","text/css; charset=utf-8"),
          "/responsive.mjs":("responsive.mjs","text/javascript; charset=utf-8"),
          "/replay.html":("replay.html","text/html; charset=utf-8"),
          "/replay.mjs":("replay.mjs","text/javascript; charset=utf-8"),
          "/replay_assistant.mjs":("replay_assistant.mjs","text/javascript; charset=utf-8"),
          "/replay.css":("replay.css","text/css; charset=utf-8"),"/":("index.html","text/html; charset=utf-8"),
          "/archive-offline.html":("archive-offline.html","text/html; charset=utf-8"),
          "/index.html":("index.html","text/html; charset=utf-8"),
          "/app.mjs":("app.mjs","text/javascript; charset=utf-8"),
          "/ui.mjs":("ui.mjs","text/javascript; charset=utf-8"),
          "/styles.css":("styles.css","text/css; charset=utf-8")}


def encoded(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def file_stamp(f):
    st = os.fstat(f.fileno())
    if not stat.S_ISREG(st.st_mode) or not 0 < st.st_size <= 256 * 1024 * 1024:
        raise ValueError("unapproved archive")
    return st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns


def as_label(v):
    return v if isinstance(v,str) and 0 < len(v) <= 1024 else None


def sane_odds(v):
    return float(v) if type(v) in (float,int) and math.isfinite(v) and v > 1 else None


def as_clock(tick,digits):
    if tick is None:
        return None,None,None
    epoch,frac = divmod(tick,10**digits)
    now = (EPOCH + timedelta(seconds=epoch)).astimezone(ZONE)
    off = now.strftime("%z")
    clock = now.replace(tzinfo=None).isoformat()
    if digits:
        clock += f".{frac:0{digits}d}"
    return now.date().isoformat(),clock+off[:3]+":"+off[3:],now.hour


def integer(p,k,d,low,high):
    v = p.get(k,str(d))
    if not re.fullmatch(r"[0-9]{1,8}",v) or not low <= int(v) <= high:
        raise ValueError("invalid numeric filter")
    return int(v)


def query_params(query, allowed):
    parsed = parse_qs(query,strict_parsing=True,keep_blank_values=True,max_num_fields=12)
    if set(parsed)-set(allowed) or any(len(v)!=1 or len(v[0])>256 for v in parsed.values()):
        raise ValueError("unsupported filter")
    return {k:v[0] for k,v in parsed.items()}


def civil(s):
    if not DAY.fullmatch(s):
        raise ValueError("invalid civil day")
    return date.fromisoformat(s).isoformat()


class Archive:
    def __init__(self, path, source_sha, outcomes=None, outcome_version=None, quality=None):
        import pyarrow as pa
        import pyarrow.parquet as pq

        if not SHA.fullmatch(source_sha):
            raise ValueError("a pinned source SHA-256 is required")
        self.sha = source_sha
        self.outcomes,self.outcome_version = outcomes,outcome_version
        if bool(outcomes) != bool(outcome_version):
            raise ValueError("outcome ledger and version must be paired")
        if outcome_version:
            private_sqlite(outcomes)
            if not SHA.fullmatch(outcome_version):
                raise ValueError("invalid outcome version")
        self.quality=quality
        if quality:
            private_sqlite(quality / "quality.sqlite")
            from e20_pl10_quality_cards import lookup as quality_lookup
            self.quality_lookup=quality_lookup
        self.db = sqlite3.connect(":memory:")
        self.db.execute("CREATE TABLE matches(id INTEGER PRIMARY KEY,d TEXT,kickoff TEXT,"
                        "tick INTEGER,hour INTEGER,home TEXT,away TEXT,country TEXT,league TEXT,season TEXT,"
                        "entity TEXT,confidence TEXT,class TEXT,search TEXT,"
                        "status TEXT,score_h INTEGER,score_a INTEGER,odds_h REAL,odds_d REAL,odds_a REAL)")
        fd = os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
        with os.fdopen(fd,"rb") as f,self.db:
            stamp = file_stamp(f)
            if hashlib.file_digest(f,"sha256").hexdigest() != source_sha:
                raise ValueError("PL10 bytes do not match pin")
            f.seek(0)
            parquet = pq.ParquetFile(f)
            if not set(FIELDS) <= set(parquet.schema_arrow.names) or parquet.metadata.num_rows > 600000:
                raise ValueError("unapproved PL10 schema or size")
            # Some historical QA products omit these optional fields. Count those gaps
            # as unavailable instead of borrowing odds/results from another source row.
            available = [field for field in ARCHIVED if field in parquet.schema_arrow.names]
            typ = parquet.schema_arrow.field("kickoff").type
            if not pa.types.is_timestamp(typ) or typ.unit not in DIGITS or not typ.tz:
                raise ValueError("aware kickoff type required")
            n = 0
            counts = Counter()
            clocks = {}
            for batch in parquet.iter_batches(columns=[*FIELDS,*available],batch_size=8192,use_threads=False):
                values = [batch.column(0).cast(pa.int64()).to_pylist()]
                values.extend(batch.column(i).to_pylist() for i in range(1,len(FIELDS)+len(available)))
                inserts = []
                for tick,*rest in zip(*values,strict=True):
                    dimensions = len(FIELDS)-1
                    home,away,country,league,season,entity,confidence,kind = map(as_label,rest[:dimensions])
                    extra=dict(zip(available,rest[dimensions:],strict=True))
                    result=as_label(extra.get("status"))
                    hg,ag=extra.get("home_goals"),extra.get("away_goals")
                    if result!="FT" or type(hg) is not int or type(ag) is not int or not (0 <= hg <= 30 and 0 <= ag <= 30):
                        hg=ag=None
                    prices=[sane_odds(extra.get(field)) for field in ARCHIVED[3:]]
                    if tick not in clocks:
                        clocks[tick] = as_clock(tick,DIGITS[typ.unit])
                    day,kick,hour = clocks[tick]
                    search = "\x1f".join(v.casefold() for v in (home,away,country,league,season) if v)
                    inserts.append((n,day,kick,tick,hour,home,away,country,league,season,
                                    entity,confidence,kind,search,result,hg,ag,*prices))
                    if entity:
                        counts[entity] += 1
                    n += 1
                self.db.executemany("INSERT INTO matches VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",inserts)
            if n != parquet.metadata.num_rows or file_stamp(f) != stamp:
                raise ValueError("source changed or projection incomplete")
        self.counts = counts
        self.db.execute("CREATE INDEX on_day ON matches(d,tick,id)")
        self.db.execute("CREATE INDEX on_scope ON matches(country,league,season,tick,id)")
        start,end,any_rows,dated = self.db.execute("SELECT MIN(d),MAX(d),COUNT(*),COUNT(d) FROM matches").fetchone()
        civil_days=self.db.execute("SELECT COUNT(DISTINCT d) FROM matches").fetchone()[0]
        facets={}
        for field in ("status","season"):
            facets[field]=[v for (v,) in self.db.execute(
                f"SELECT DISTINCT {field} FROM matches WHERE {field} IS NOT NULL ORDER BY {field}")]
        facets["statuses"]=facets["status"]
        facets["seasons"]=facets["season"]
        self.meta = {"first_date":start,"last_date":end,"total_rows":any_rows,"scheduled_rows":dated,
                     "unscheduled_rows":any_rows-dated,"civil_days":civil_days,"timezone":ZONE_NAME,"source_scope":SCOPE,
                     "source_sha256":source_sha,"identity":"SOURCE_ROW_NOT_CANONICAL_FIXTURE",
                     "temporal_state":CLOCK,"facets":facets,
                     "archived_odds_scope":MARKET_SCOPE,"archived_score_scope":SCORE_SCOPE,"outcome_ledger_available":bool(outcomes),"quality_ledger_available":bool(quality)}

    def summary(self,result):
        raw,d,kick,home,away,country,league,season,entity,confidence,kind,status,hg,ag,oh,od,oa = result
        state = ("MISSING" if entity is None else "AMBIGUOUS_PROVISIONAL" if self.counts[entity]>1
                 else "PROVISIONAL_CERTAIN_SINGLETON_SOURCE"
                 if confidence=="CERTAIN" and kind=="SINGLETON" else "PROVISIONAL_UNQUALIFIED_SOURCE")
        return {"row_id":str(raw),"date":d,"kickoff_local":kick,"home":home,"away":away,
                "country":country,"league":league,"season":season,"identity_state":state,
                "archived_status":status,"archived_score":[hg,ag] if hg is not None and ag is not None else None,
                "archived_odds_1x2":{"home":oh,"draw":od,"away":oa},
                "archived_odds_scope":MARKET_SCOPE,"archived_score_scope":SCORE_SCOPE}

    SELECT = ("SELECT id,d,kickoff,home,away,country,league,season,entity,confidence,class,"
              "status,score_h,score_a,odds_h,odds_d,odds_a FROM matches")

    def matches(self, p):
        if "date_from" in p or "date_to" in p:
            if "date" in p or set(p).intersection({"date_from","date_to"}) != {"date_from","date_to"}:
                raise ValueError("use a single date or both range endpoints")
            start,end=civil(p["date_from"]),civil(p["date_to"])
            if start>end:
                raise ValueError("inverted civil date range")
        else:
            start=end=civil(p.get("date") or self.meta["first_date"] or "")
        d=start if start==end else None
        page,limit = integer(p,"page",1,1,600000),integer(p,"limit",100,1,200)
        low,high = integer(p,"hour_from",0,0,23),integer(p,"hour_to",23,0,23)
        if high < low:
            raise ValueError("invalid hour range")
        expr = ["d BETWEEN ? AND ?","hour BETWEEN ? AND ?"]
        values = [start,end,low,high]
        for k in ("country","league","season","status"):
            if p.get(k):
                expr.append(k+"=?")
                values.append(p[k])
        if p.get("q","").strip():
            for term in p["q"].strip().casefold().split()[:16]:
                expr.append("instr(search,?) > 0")
                values.append(term)
        where = " WHERE "+" AND ".join(expr)
        groups=list(self.db.execute("SELECT country,league,COUNT(*) FROM matches"+where
                                   +" GROUP BY country,league ORDER BY country,league",values))
        found=self.db.execute(self.SELECT+where+" ORDER BY tick,id LIMIT ? OFFSET ?",
                              [*values,limit,(page-1)*limit])
        return {"date":d,"date_from":start,"date_to":end,"page":page,"limit":limit,"total":sum(g[2] for g in groups),
                "groups":[{"country":g[0],"league":g[1],"total":g[2]} for g in groups],
                "rows":[self.summary(r) for r in found]}

    def month(self,p):
        default=(self.meta["first_date"] or "")[:7]
        m=p.get("month",default)
        if not MONTH.fullmatch(m):
            raise ValueError("invalid month")
        y,n=map(int,m.split("-"))
        start=date(y,n,1).isoformat()
        end=date(y,n,calendar.monthrange(y,n)[1]).isoformat()
        r=self.db.execute("SELECT d,COUNT(*) FROM matches WHERE d BETWEEN ? AND ? GROUP BY d ORDER BY d",
                          (start,end))
        return {"month":m,"timezone":ZONE_NAME,"days":[{"date":d,"total":c} for d,c in r]}

    def detail(self,key,mode=None):
        data=self.db.execute(self.SELECT+" WHERE id=?",(int(key),)).fetchone()
        if data is None:
            return None
        row=self.summary(data)
        if mode:
            return self.history(row,mode)
        archived=self.read_outcome(int(key)) if self.outcomes else None
        quality=self.quality_lookup(self.quality,self.sha,int(key)) if self.quality else None
        return dict(row,source_ordinal=int(key), source_sha256=self.sha,temporal_state=CLOCK,
                    prediction_state="NOT_RUN",quality=quality,
                    outcome=archived or {"state":"NOT_LOADED","archived_score":None,"descriptive":None})

    def history(self,anchor,mode):
        key=anchor["row_id"]
        caption=("Ricerca descrittiva sulle denominazioni esatte nello stesso paese, campionato "
                 "e stagione; non certifica l’identità delle squadre né la disponibilità pre-partita.")
        if (anchor["identity_state"]!="PROVISIONAL_CERTAIN_SINGLETON_SOURCE"
                or not all(anchor[k] for k in ("date","home","away","country","league","season"))
                or anchor["home"]==anchor["away"]):
            return {"row_id":key,"status":"UNAVAILABLE_UNQUALIFIED_ANCHOR","rows":[],"reason":caption}
        h,a=anchor["home"],anchor["away"]
        tick=self.db.execute("SELECT tick FROM matches WHERE id=?",(int(key),)).fetchone()[0]
        condition=(" WHERE country=? AND league=? AND season=? AND tick<?"
                   " AND confidence='CERTAIN' AND class='SINGLETON'")
        values=[anchor[x] for x in ("country","league","season")]+[tick]
        pre=self.SELECT+condition
        if mode=="h2h":
            records=[("both",list(self.db.execute(pre+" AND ((home=? AND away=?) OR (home=? AND away=?))"
                     +" ORDER BY tick DESC,id",[*values,h,a,a,h])))][:10]
            cap=10
        else:
            records=[(side,list(self.db.execute(pre+" AND (home=? OR away=?) ORDER BY tick DESC,id",
                                                [*values,label,label])))
                     for side,label in (("home",h),("away",a))]
            cap=5
        selected={}
        for side,items in records:
            count=0
            for record in items:
                item=self.summary(record)
                if (item["identity_state"]!="PROVISIONAL_CERTAIN_SINGLETON_SOURCE"
                        or not item["home"] or not item["away"] or item["home"]==item["away"]):
                    continue
                rid=item["row_id"]
                if rid not in selected:
                    archived=self.read_outcome(int(rid)) if self.outcomes else None
                    selected[rid]=dict(item,matched_side=side,outcome=archived)
                elif side!=selected[rid]["matched_side"]:
                    selected[rid]["matched_side"]="both"
                count+=1
                if count==cap:
                    break
        # Do not sort local ISO timestamps lexically across the DST fall-back hour.
        if selected:
            ids = [int(i) for i in selected]
            q="SELECT id FROM matches WHERE id IN ("+",".join("?" for _ in ids)+") ORDER BY tick DESC,id"
            ordered=[selected[str(i)] for (i,) in self.db.execute(q,ids)]
        else:
            ordered=[]
        return {"row_id":key,"status":"SCOPED_ARCHIVE_LABEL_MATCH","canonical_identity":False,
                "mode":mode,"rows":ordered,"reason":caption}

    def read_outcome(self,ordinal):
        private_sqlite(self.outcomes)
        with sqlite3.connect(self.outcomes.resolve().as_uri() + "?mode=ro", uri=True) as db:
            found=db.execute("SELECT sha,payload FROM rows WHERE source=? AND ordinal=? AND version=?",
                             (self.sha,ordinal,self.outcome_version)).fetchone()
        if found is None:
            return None
        if hashlib.sha256(found[1].encode()).hexdigest()!=found[0]:
            raise ValueError("outcome receipt SHA mismatch")
        p=json.loads(found[1])
        if (p["source_sha256"],p["row_ordinal"],p["version_sha256"],p["scope"],
            p["provider_authenticated"],p["predictive"]) != (self.sha,ordinal,self.outcome_version,
            "DESCRIPTIVE_PL10_ROW_ONLY_UNAUTHENTICATED_OUTCOME",False,False):
            raise ValueError("unapproved outcome receipt")
        return {"state":p["state"],"archived_score":p.get("archived_score"),
                "descriptive":p.get("descriptive"),"provider_authenticated":False}


def private_sqlite(p):
    for path,t in ((p.parent,stat.S_ISDIR),(p,stat.S_ISREG)):
        mode=path.lstat().st_mode
        if not t(mode) or mode&0o077:
            raise ValueError("owner-only outcome path required")


class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass  # No match names or request paths in logs.

    def output(self,status,body,mime="application/json; charset=utf-8",offline=False):
        self.send_response(status)
        self.send_header("Content-Type",mime)
        self.send_header("Content-Length",str(len(body)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Cross-Origin-Resource-Policy","same-origin")
        self.send_header("Referrer-Policy","no-referrer")
        csp=("default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'none'; img-src data: blob:; frame-ancestors 'none'; base-uri 'none'"
             if offline else "default-src 'self'; frame-ancestors 'self'; base-uri 'none'")
        self.send_header("Content-Security-Policy",csp)
        self.end_headers()
        self.wfile.write(body)

    def json(self,status,body):
        self.output(status,encoded(body))

    def do_GET(self):
        try:
            port=self.server.server_port
            local_hosts = {f"127.0.0.1:{port}",f"localhost:{port}"}
            if getattr(self.server, "managed_preview", False):
                # The managed preview proxy advertises this loopback origin; do not
                # grant arbitrary Host headers or weaken cross-site checks.
                local_hosts.add("127.0.0.1:4173")
            if self.headers.get("Host") not in local_hosts or (
                self.headers.get("Sec-Fetch-Site") not in {None,"same-origin","none"}
            ) or self.headers.get("Origin") not in ({None} | {"http://"+host for host in local_hosts}):
                self.json(403,{"error":"local origin only"})
                return
            url=urlsplit(self.path)
            if url.scheme or url.netloc:
                raise ValueError("invalid target")
            if url.path=="/api/replay/frame" and getattr(self.server,"replay",None) is not None:
                return self.json(200,self.server.replay.query(query_params(url.query,{"match","mode","action","position","session"})))
            if url.path=="/api/replay/assistant" and getattr(self.server,"replay",None) is not None:
                return self.json(200,self.server.replay.assistant(query_params(url.query,{"match","mode","session"})))
            data=self.server.archive
            if url.path=="/api/meta" and not url.query:
                return self.json(200,dict(data.meta,replay_available=getattr(self.server,"replay",None) is not None))
            if url.path=="/api/calendar":
                return self.json(200,data.month(query_params(url.query,{"month"})))
            if url.path=="/api/matches":
                return self.json(200,data.matches(query_params(url.query,
                    {"date","date_from","date_to","page","limit","hour_from","hour_to",
                     "country","league","season","status","q"})))
            bits=url.path.strip("/").split("/")
            if bits[:2]==["api","matches"] and len(bits) in {3,4} and ID.fullmatch(bits[2]) and not url.query:
                mode=bits[3] if len(bits)==4 else None
                if mode in {None,"form","h2h"}:
                    item=data.detail(bits[2],mode)
                    return self.json(200,item) if item else self.json(404,{"error":"not found"})
            static_query_ok=not url.query or (url.path in {"/","/archive-offline.html"} and url.query=="display=1")
            if url.path=="/replay.html" and url.query:
                choices=query_params(url.query,{"match","mode","data","partita"})
                static_query_ok=(choices.get("match")=="historical-qa" and choices.get("mode") in (None,"blind","full"))
            if self.server.static_root and url.path in STATIC and static_query_ok:
                name,mime=STATIC[url.path]
                p=self.server.static_root / name
                if p.is_file() and not p.is_symlink() and p.stat().st_size<=(10 if name=="archive-offline.html" else 2)*1024*1024:
                    return self.output(200,p.read_bytes(),mime,offline=(name=="archive-offline.html"))
            return self.json(404,{"error":"not found"})
        except (ValueError,TypeError,KeyError):
            return self.json(400,{"error":"invalid filters or inconsistent stored receipt"})
        except (OSError, sqlite3.Error):
            return self.json(503,{"error":"private archive unavailable"})


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--pl10",type=Path,required=True)
    parser.add_argument("--sha256",required=True)
    parser.add_argument("--port",type=int,default=8759)
    parser.add_argument("--static-root",type=Path)
    parser.add_argument("--outcomes",type=Path)
    parser.add_argument("--outcome-version")
    parser.add_argument("--quality",type=Path)
    parser.add_argument("--managed-preview",action="store_true")
    parser.add_argument("--replay",type=Path)
    parser.add_argument("--replay-sha")
    parser.add_argument("--fixture",type=Path)
    parser.add_argument("--inventory-only",action="store_true")
    args=parser.parse_args()
    start=perf_counter()
    a=Archive(args.pl10,args.sha256,args.outcomes,args.outcome_version,args.quality)
    if args.inventory_only:
        print(encoded(dict(a.meta,seconds=perf_counter()-start)).decode(),flush=True)
        return
    with HTTPServer(("127.0.0.1",args.port),Handler) as server:
        server.managed_preview=args.managed_preview
        server.static_root=args.static_root
        server.archive=a
        server.replay=None
        if args.replay is not None:
            from replay_gateway import ReplayGateway
            fixture=json.loads(args.fixture.read_bytes()) if args.fixture else {}
            server.replay=ReplayGateway(args.replay,args.replay_sha or "",fixture)
        print(f"MATCHPILOT PRO localhost ready on port {server.server_port}",flush=True)
        server.serve_forever()


if __name__=="__main__":
    main()
