from collections import defaultdict
from decimal import Decimal as D, localcontext
from pathlib import Path
from math import isclose
from time import perf_counter
import json,re,resource,sys
import pyarrow.parquet as pq
import pyarrow as pa_arrow
pa_arrow.set_cpu_count(1)
pa_arrow.set_io_thread_count(1)
from futodds.science.distributions import poisson_pmf, independent_poisson_score_matrix, skellam_pmf
from futodds.science.quant_research import max_entropy_count_distribution

t=perf_counter()
m=Path(sys.argv[1])
d=Path(sys.argv[2])
p=json.loads(m.read_bytes())
assert 0 <= p['logical_rows'] <= 2_000_000
by=defaultdict(list)
kind=p.get("source_kind","LIVE_NORMALIZED_PARQUET")
if kind=="PREMATCH_CSV_DERIVED_PL10":
    rows=score_rows=records_in_slice=0
    last={}; seen=set(); duplicates=set()
    columns=["source_file_date","match_entity_id","entity_confidence","entity_class","status",
             "home_goals","away_goals","country","competition","season"]
    part=p["parts"][0]
    f=d/part["name"]
    assert f.name=="matches_prepared.parquet" and not f.is_symlink() and f.stat().st_size==part["bytes"]
    with f.open("rb") as stream:
        import hashlib
        assert hashlib.file_digest(stream,"sha256").hexdigest()==part["sha256"]
    pf=pq.ParquetFile(f)
    assert pf.metadata.num_rows==part["rows"]
    prefix=p["source_month"]+"-"
    for batch in pf.iter_batches(batch_size=4096,columns=columns):
        for x in batch.to_pylist():
            rows+=1
            day=x["source_file_date"]
            if not isinstance(day,str) or not day.startswith(prefix): continue
            records_in_slice+=1
            mid=x["match_entity_id"]
            if not isinstance(mid,str) or not mid: continue
            if mid in seen: duplicates.add(mid)
            seen.add(mid)
            if x["status"]!="FT" or x["entity_confidence"]!="CERTAIN" or x["entity_class"]!="SINGLETON":
                continue
            cohort=tuple(x[k] for k in ("country","competition","season"))
            h,a=x["home_goals"],x["away_goals"]
            if not all(isinstance(v,str) and v.strip() for v in cohort): continue
            if type(h) is not int or type(a) is not int or not (0<=h<=30 and 0<=a<=30): continue
            score_rows+=1
            last[mid]=(cohort,h,a)
    for mid in duplicates: last.pop(mid,None)
    for cohort,h,a in last.values():
        by[cohort].append((h,a))
    assert rows==p["logical_rows"]
elif kind=="LIVE_NORMALIZED_PARQUET":
    last={}
    rows=score_rows=0
    for part in p['parts']:
        f=d/part['name']
        assert f.parent==d and f.stat().st_size==part['bytes']
        with f.open('rb') as stream:
            import hashlib
            assert hashlib.file_digest(stream,'sha256').hexdigest()==part['sha256']
        pf=pq.ParquetFile(f)
        assert pf.metadata.num_rows==part['rows']
        for batch in pf.iter_batches(batch_size=4096,columns=['event_id','league_id','source_row_index','captured_at','cleanup_reason','score_summary']):
            for x in batch.to_pylist():
                rows+=1
                if x['cleanup_reason']!='game_ended' or not x['event_id'] or not x['league_id'] or x['captured_at'] is None:
                    continue
                q=re.fullmatch(r'([0-9]{1,2})\s*[-:]\s*([0-9]{1,2})',str(x['score_summary']))
                if not q: continue
                h,a=map(int,q.groups()); score_rows+=1
                key=(x['captured_at'],x['source_row_index'])
                if x['event_id'] not in last or key>last[x['event_id']][0]:
                    last[x['event_id']]=(key,x['league_id'],h,a)
    assert rows==p['logical_rows']
    records_in_slice=rows
    for _,league,h,a in last.values():
        by[league].append((h,a))
else:
    raise ValueError("unapproved archive source kind")
checked=defaultdict(int); bad=defaultdict(int); err=defaultdict(float); eligible=defaultdict(int); n_rows=defaultdict(int)
def check(i, a, b, tol=4e-12):
    a=float(a); b=float(b)
    checked[i]+=1
    err[i]=max(err[i],abs(a-b))
    if not isclose(a,b,abs_tol=1e-14,rel_tol=tol):
        bad[i]+=1
def seq(lam, maxk):
    p=[(-lam).exp()]
    for k in range(1,maxk+1):
        p.append(p[-1]*lam/k)
    return p

with localcontext() as c:
    c.prec=65
    for cohort in by.values():
        n=len(cohort)
        if n<3:continue
        lh=sum(h for h,a in cohort)/n;la=sum(a for h,a in cohort)/n
        x,y=map(D.from_float,(lh,la))
        ph,pa=seq(x,120),seq(y,120)
        assert 1-sum(ph)<D('1e-45') and 1-sum(pa)<D('1e-45')
        for i in ('1','2','8'):
            eligible[i]+=1;n_rows[i]+=n
        for h,a in cohort:
            check('1',poisson_pmf(h,lh),ph[h])
            check('1',poisson_pmf(a,la),pa[a])
            k=h-a
            ref=sum(ph[j]*pa[j-k] for j in range(121) if 0<=j-k<=120)
            check('8',skellam_pmf(k,lh,la),ref)
        grid,tail=independent_poisson_score_matrix(lh,la,10,renormalize=False)
        for h in range(11):
            for a in range(11): check('2',grid[h,a],ph[h]*pa[a])
        check('2',tail,1-sum(ph[:11])*sum(pa[:11]))
        total=[h+a for h,a in cohort]; avg=sum(total)/n
        # Observed max is just the chosen support of this descriptive lab, never a forecast assumption.
        top=max(total)
        if not 0<avg<top:continue
        eligible['QR04']+=1;n_rows['QR04']+=n
        target=D.from_float(avg); low,high=D(-10),D(10)
        def weights(theta):return [(-theta*k).exp() for k in range(top+1)]
        assert sum(k*w for k,w in enumerate(weights(low)))>target*sum(weights(low))
        assert sum(k*w for k,w in enumerate(weights(high)))<target*sum(weights(high))
        for _ in range(145):
            mid=(low+high)/2; w=weights(mid)
            if sum(k*v for k,v in enumerate(w))>target*sum(w): low=mid
            else: high=mid
        theta=(low+high)/2; w=weights(theta)
        result=max_entropy_count_distribution(avg,top)
        check('QR04',result['theta'],theta)
        for a,b in zip(result['pmf'],w,strict=True):check('QR04',a,b/sum(w))
payload=dict(source_kind=kind,input_rows_read=rows,records_in_slice=records_in_slice,parseable_score_rows=score_rows,distinct_score_matches=len(last),league_cohorts=len(by),formula_ids=list(checked),cohorts_by_id=eligible,matches_by_id=n_rows,comparisons_by_id=checked,failures_by_id={k:bad[k] for k in checked},abs_error_by_id=err, seconds=perf_counter()-t,peak_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,abs_tol=1e-14,rel_tol=4e-12,manifest_sha256=p["source_manifest_sha256"])
print(json.dumps(payload,sort_keys=True))
