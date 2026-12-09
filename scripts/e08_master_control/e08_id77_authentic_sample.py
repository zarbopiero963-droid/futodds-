"""Private source reconciliation; aggregate structural chronology, no labels/adjudication."""
from collections import Counter, defaultdict
from datetime import datetime
import hashlib, json
from pathlib import Path
import re
import sys
import pyarrow.parquet as pq

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def whole_score(raw):
    try:
        g=json.loads(raw)['2']
        h,a=g['home'],g['away']
        if not all(type(v) in (str,int) and re.fullmatch(r'\d{1,3}',str(v)) for v in (h,a)):
            return None
        return (int(h),int(a))
    except (TypeError, KeyError, ValueError):
        return None

def observed_state(v):
    if v is None:
        return 'null'
    if type(v) in (str,int,float) and re.fullmatch(r'\d+(?:\.0+)?',str(v)):
        return 'numeric_zero' if float(v)==0 else 'numeric_positive'
    return 'other_'+type(v).__name__

def archive(root, p, groups):
    day=p.stem
    qa=root/'work'/day/'warehouse'
    manifest=next((qa/'data_quality').glob('reconciliat*'))
    meta=json.loads(manifest.read_text())
    source_sha=sha(p)
    if source_sha!=meta['source_sha256']:
        raise RuntimeError('source is not tied to local reconciliation')
    snapshot=next((qa/'normalized').glob('match_snapshots*'))
    cols=['event_id','captured_at','calculated_at','timer_tm','time_status','cleanup_reason','scores','last_events']
    raw=pq.read_table(p,columns=cols,use_threads=False).to_pylist()
    mirror=pq.read_table(snapshot,columns=cols+['source_row_index'],use_threads=False).to_pylist()
    if len(raw)!=len(mirror) or len(raw)!=meta['rows_scanned']:
        raise RuntimeError('row mismatch')
    found=set()
    for r in mirror:
        idx=r.pop('source_row_index')
        if type(idx) is not int or idx not in range(len(raw)) or idx in found or r!=raw[idx]:
            raise RuntimeError('paired source/mirror mismatch')
        found.add(idx)
    counts=Counter()
    for r in raw:
        ev,cap=r['event_id'],r['captured_at']
        score=whole_score(r['scores'])
        event=json.loads(r['last_events'] or '{}')
        counts['missing_event_id']+=ev is None
        counts['missing_capture_clock']+=cap is None
        counts['missing_calculated_clock']+=r['calculated_at'] is None
        counts['capture_clock_declares_offset']+=isinstance(cap,datetime) and cap.utcoffset() is not None
        counts['missing_recorded_minute']+=r['timer_tm'] is None
        counts['missing_whole_score']+=score is None
        counts['score_zero_zero']+=score==(0,0)
        counts['cleanup_end_hint']+=r['cleanup_reason'] in {'game_ended','orphaned_game_ended'}
        for s in ('home','away'):
            per_side=event.get(s) or {}
            for k in ('last_goal','last_corner'):
                counts[k+'_'+observed_state(per_side.get(k))]+=1
        if ev is not None and cap is not None:
            groups[ev].append((cap,score,r['timer_tm'],r['time_status'],r['cleanup_reason']))
    return {'date':day, 'snapshot_count':len(raw), 'raw_mirror_field_comparisons':len(raw)*len(cols),
            'raw_mirror_fields':cols,'source_sha256':source_sha,'snapshot_sha256':sha(snapshot),
            'manifest_sha256':sha(manifest), 'local_audit_status':meta['audit_status'],
            'counts':dict(counts)}

def timeline(groups):
    counts=Counter()
    for seq in groups.values():
        seq.sort(key=lambda r:r[0])
        readable=[r for r in seq if r[1] is not None]
        if len({r[0] for r in seq})!=len(seq):
            counts['duplicate_source_clock_event_ids']+=1
        if not readable:
            counts['no_readable_score_event_ids']+=1
            continue
        if readable[0][1]!=(0,0):
            counts['first_readable_score_already_nonzero']+=1
            continue
        counts['first_readable_score_zero_zero']+=1
        for prior,r in zip(readable,readable[1:]):
            if r[1] == (0,0):
                continue
            if (prior[0]<r[0] and r[1] in {(0,1),(1,0)}):
                counts['simple_scoring_side_interval_candidate']+=1
            else:
                counts['first_observed_nonzero_not_clean_single_goal']+=1
            break
        else:
            counts['all_readable_scores_zero_zero']+=1
            counts['zero_only_with_cleanup_end_hint']+=any(
                r[4] in {'game_ended','orphaned_game_ended'} for r in seq)
    return dict(counts)

def main(root):
    groups=defaultdict(list)
    days=[archive(root,p,groups) for p in sorted((root/'originals').glob('*.parquet'))]
    print(json.dumps({'days':days,'unique_event_ids':len(groups),'chronology':timeline(groups),
        'scope':'Descriptive archived score observations only; intervals are not authenticated event causes, exact event times, elapsed at-risk exposure, or right-censor labels. End hint is unqualified cleanup metadata. No API.'},sort_keys=True, indent=2))

if __name__=='__main__':
    main(Path(sys.argv[1]))
