"""Build an owner-only MATCHPILOT PRO snapshot. Do not publish generated HTML."""
import argparse, base64, collections, gzip, hashlib, json, math, re, sqlite3, struct
from pathlib import Path
import pyarrow.parquet as pq
from zoneinfo import ZoneInfo

PIN='220cacece6a590d0b39e01d222a892aad09b71dba462dcbf7fb9127d1b88ebea'
RECIPE='380e280aece7f97e9a30a774190496a275c0e77797732f76d926a27bbeac3bc0'
RECEIPT_SHA='5f46f944680423a8276a66cb335080601ed4c416a4d1dfbbd370ccc5c75bcabc'
COLS=['kickoff','country','competition','season','home','away','status','match_entity_id','entity_confidence','entity_class','odds_ft_home','odds_ft_draw','odds_ft_away']

def hash_file(path):
    with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def compile_data(source,evidence):
    if hash_file(source)!=PIN or hash_file(evidence)!=RECEIPT_SHA:
        raise ValueError('unapproved input')
    pf=pq.ParquetFile(source)
    raw=[]
    counts=collections.Counter()
    for b in pf.iter_batches(batch_size=8192,columns=COLS,use_threads=False):
        for r in zip(*(x.to_pylist() for x in b.columns),strict=True):
            raw.append(r)
            if r[7] is not None: counts[r[7]]+=1
    dicts=[{} for _ in range(6)]
    rows=[]
    day_dict={}
    rome=ZoneInfo("Europe/Rome")
    code=lambda d,x:d.setdefault(x,len(d)) if x is not None else -1
    with sqlite3.connect(evidence.resolve().as_uri()+'?mode=ro',uri=True) as db:
        cursor=db.execute('SELECT ordinal,sha,payload FROM rows WHERE source=? AND version=? ORDER BY ordinal',(PIN,RECIPE))
        for i,(r,row) in enumerate(zip(raw,cursor,strict=True)):
            pos,h,body=row
            if pos!=i or hashlib.sha256(body.encode()).hexdigest()!=h:raise ValueError('unbound outcome')
            v=json.loads(body)
            if (v['source_sha256'],v['row_ordinal'],v['version_sha256'],v['provider_authenticated'],v['predictive'])!=(PIN,i,RECIPE,False,False):
                raise ValueError('unsupported archival evidence')
            g=r[7] is not None and counts[r[7]]==1 and r[8]=='CERTAIN' and r[9]=='SINGLETON'
            score=v.get('archived_score')
            if score is not None and (v['state']!='ARCHIVED_FT_UNAUTHENTICATED' or len(score)!=2 or not all(type(x) is int and 0<=x<=30 for x in score)):
                raise ValueError('invalid archived score')
            odds=[x if x is not None and math.isfinite(x) and x>1 else None for x in r[10:]]
            t=r[0]
            if t is None or t.tzinfo is None: raise ValueError('missing archive clock')
            local=t.astimezone(rome)
            metrics=v.get("descriptive") or {}
            stored=[metrics.get(k) for k in ("total_goals","home_goal_difference","observed_1x2","observed_btts","observed_over_2_5")]
            rows.append([int(t.timestamp()*1000),code(day_dict,local.date().isoformat()),local.hour*60+local.minute,
                         int(local.utcoffset().total_seconds()//60),*[code(d,s) for d,s in zip(dicts,r[1:7],strict=True)],int(g),
                         *([None,None] if score is None else score),*odds,*stored])
    if len(rows)!=272119 or hash_file(source)!=PIN: raise ValueError('incomplete archive')
    return {"dicts":[list(d) for d in dicts],"days":list(day_dict),"rows":rows}

def js_safe(s):
    if '</script' in s.lower():
        raise ValueError('unapproved inline code')
    return s

def assemble(data,web,adapter,extra=None):
    source=(web/'index.html').read_text()
    source=source.replace('<head>', '''<head><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'none'; img-src data: blob:; base-uri 'none'; form-action 'none'">''',1)
    css=(web/'styles.css').read_text()
    helper=re.sub(r'^export ', '',(web/'ui.mjs').read_text(),flags=re.M)
    app=(web/'app.mjs').read_text()
    app,removed=re.subn(r'^import \{[^\n]+?\} from ["\']\./ui\.mjs["\'];?\s*','',app,count=1,flags=re.M)
    if removed!=1: raise ValueError('front end module signature changed')
    meta=json.dumps({k:data[k] for k in ("dicts","days")},ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
    shape=struct.Struct('<iHHhiiiiiiBbbdddbbbbb')
    assert shape.size==66
    def packed(row):
        return shape.pack(row[0]//1000,*row[1:11],*(v if v is not None else -1 for v in row[11:13]),
            *(v if v is not None else 0 for v in row[13:16]),*(v if v is not None else -128 for v in row[16:18]),
            {"HOME":0,"DRAW":1,"AWAY":2,None:-1}[row[18]],*(int(v) if v is not None else -1 for v in row[19:]))
    raw=struct.pack('<4sII',b'MPR1',len(meta),len(data["rows"]))+meta+b''.join(packed(row) for row in data["rows"])
    payload=base64.b64encode(gzip.compress(raw,mtime=0,compresslevel=6)).decode()
    source,n1=re.subn(r'<link[^>]+href=["\'](?:\./|/)?styles\.css["\'][^>]*>',lambda m:'<style>'+css+'</style>',source,count=1)
    source,n2=re.subn(r'<script[^>]+src=["\'](?:\./|/)?app\.mjs["\'][^>]*>\s*</script>',lambda m:
        '<script id="snapshot" type="application/octet-stream">'+payload+'</script><script type="module">'+
        js_safe(adapter.read_text())+'\n'+js_safe(helper)+'\n'+js_safe(app)+'</script>',source,count=1)
    if n1!=1 or n2!=1: raise ValueError('front end template changed')
    # Only the application UI is shown, without build-state or storage labels.
    # source=source.replace('<body>','<body><p style="margin:0;padding:0.6em 1em;text-align:center;background:#182713;color:#d9efce;font:14px sans-serif">Copia privata offline · archivio salvato · nessun aggiornamento in tempo reale</p>',1)
    if extra:
        code=js_safe(re.sub(r'^export ', '',extra.read_text(),flags=re.M))
        source=source.replace("connect-src 'none'","connect-src 'self'",1)
        source=source.replace('<script type="module">','<script type="module">'+code+'\n',1)
    return source

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    for x in ('source','evidence','web','adapter','output'):a.add_argument('--'+x,type=Path,required=True)
    a.add_argument('--detail-module',type=Path)
    opt=a.parse_args()
    d=compile_data(opt.source,opt.evidence)
    html=assemble(d,opt.web,opt.adapter,opt.detail_module)
    with opt.output.open('x') as out:out.write(html)
    print(json.dumps({"bytes":opt.output.stat().st_size,"sha256":hash_file(opt.output),"rows":len(d["rows"])}))
