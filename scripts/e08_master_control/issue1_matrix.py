"""Generate the #1 inventory; named test/real arithmetic evidence is not certification."""
import argparse, ast, base64, csv, hashlib, io, json, re, subprocess
from collections import Counter
from functools import lru_cache
from pathlib import Path

IDS={str(i) for i in range(1,328)}
UNK='NOT_ATTESTED'
CAT='docs/science/MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv'
TRACE='docs/SCIENTIFIC_TRACEABILITY.csv'
E='docs/v6-prematch-evidence/'
JOIN=E+'E07_CATALOG_JOIN.json'
SPEC=E+'E07_ORIGINAL_SPEC_INVENTORY.md'
GATES=('FAST','HARD','REGRESSION','REAL_DATA','PROPERTY','MUTATION','STRESS','INTEGRATION','INDEPENDENT_GATE_REVIEW','TOLERANCE_DOMAIN_AND_APPLICABILITY_REVIEW')

def need(ok,why):
    if not ok: raise ValueError(why)

def idx(rows,key):
    d={r[key]:r for r in rows}
    need(len(d)==len(rows),'duplicate '+key)
    return d

def issue_labels(issue,comments):
    need((issue.get('number') or issue.get('issue_number'))==1,'wrong issue')
    need(issue['comments']==len(comments),'incomplete comments')
    idx(comments,'id')
    items=[dict(id=m[1],label=m[2]) for line in issue['body'].splitlines()
           if (m:=re.match(r'^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|',line))]
    names=idx(items,'id')
    need(len(names)==283 and names.keys()<=IDS,'naming baseline changed; review')
    return names

def locate(tree,symbol):
    for name in symbol.split('.'):
        hits=[n for n in getattr(tree,'body',[]) if isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name]
        if len(hits)!=1: return None
        tree=hits[0]
    return tree

def build(repo,source,main,issue,comments,owner,ledger,real=None,snapshot=None):
    names=issue_labels(issue,comments)
    require_sha=lambda v: isinstance(v,str) and bool(re.fullmatch(r'[a-f0-9]{40}',v))
    need(require_sha(source) and require_sha(main),'expected full source/main commit')
    def git(*args):
        return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.DEVNULL).decode()
    def read(rev,path): return git('show',rev+':'+path)
    need(git('rev-parse',source+'^{commit}').strip()==source,'missing scientific Git object')
    if snapshot:
        need(snapshot['commit']==main,'main snapshot pin differs')
    else:
        need(git('rev-parse',main+'^{commit}').strip()==main,'missing main Git object')
    def select(data):
        return idx([r for r in csv.DictReader(io.StringIO(data)) if r['slot_id'] in IDS],'slot_id')
    cat,trace,owner=select(read(source,CAT)),select(read(source,TRACE)),select(owner)
    e07=idx(json.loads(read(source,JOIN))['entries'],'slot_id')
    need(cat.keys()==trace.keys()==owner.keys()==IDS,'incomplete joins')
    need(e07.keys()==IDS-names.keys(),'E07 ID reconciliation failed')
    need(Counter(r['resolution'] for r in e07.values())=={'REPLACEMENT_APPROVED':42,'ORIGINAL_RECOVERED':2},'E07 cohort changed')
    need(ledger['scope']=='PINNED_NAMED_EVIDENCE_ONLY' and ledger['per_id_closures']==0,'unsupported ledger')
    exact=idx(ledger['rows'],'id')
    need(len(exact)==135 and (exact.keys() & IDS)=={k for k in IDS if owner[k]['primary_pr']=='43'},'CI/ownership mismatch')
    real=real or {}
    need(real.keys()<=IDS,'unexpected real evidence ID')
    @lru_cache(maxsize=None)
    def get(rev,path):
        try: return git('rev-parse',rev+':'+path).strip(), ast.parse(read(rev,path))
        except subprocess.CalledProcessError: return None,None
    rows=[]
    for i in range(1,328):
        sid=str(i)
        c,t,e,o,ev,rr=cat[sid],trace[sid],e07.get(sid,{}),owner[sid],exact.get(sid,{}),real.get(sid,{})
        need(o['source_issue']=='1','wrong issue ownership: '+sid)
        module=e.get('module',c['implementation_module'])
        symbol=e.get('symbol',c['implementation_symbol'])
        path='src/'+module.replace('.','/')+'.py'
        catalog_ref=path+'::'+symbol
        if ev.get('symbol'): path,symbol=ev['symbol'].split('::',1)
        need(path.startswith('src/futodds/') and '..' not in path.split('/'),'unsafe source path')
        syms=[s.strip() for s in symbol.split(',')]
        sb,sa=get(source,path)
        nodes=[locate(sa,s) if sa else None for s in syms]
        sn=nodes[0] if all(nodes) else None
        if snapshot:
            mb=snapshot['files'][path]
            need(require_sha(mb),'invalid blob pin')
            if mb==sb: ma=sa
            else:
                raw=base64.b64decode("".join(snapshot['bodies'][path].split()),validate=True)
                preamble=f"blob {len(raw)}\0".encode()
                need(hashlib.sha1(preamble+raw).hexdigest()==mb,'main blob content does not match pin')
                ma=ast.parse(raw.decode())
        else: mb,ma=get(main,path)
        def main_line(s):
            n=locate(ma,s) if ma else None
            return n.lineno if n else None
        ml=[main_line(s) for s in syms]
        formula,inputs=c['equation_latex_or_spec'],c['required_data_inputs']
        if e and isinstance(sn,(ast.FunctionDef,ast.AsyncFunctionDef)):
            formula=f'{path}:{sn.lineno} + {SPEC}'
            inputs='Python signature (provider mapping not attested): '+ast.unparse(sn.args)
        if rr:
            need(rr.get('status')=='SCOPED_ARITHMETIC_ONLY' and rr.get('source_candidate_sha')==source and rr.get('source') and re.fullmatch(r'[a-f0-9]{64}',rr.get('artifact_sha256','')),'unreviewed or unpinned real evidence: '+sid)
            for k in ('rows','matches','snapshots','discrepancies','comparisons'):
                x=rr.get(k)
                need(x is None or (type(x) is int and x>=0),'invalid real counter: '+sid)
        r=dict(id=sid, original_name=names.get(sid,{}).get('label',e.get('original_label')),
            nomination_source=e.get('label_source',issue.get('html_url') or issue.get('url')),
            original_issue_explicit='NO' if e else 'YES', category=t['category'],
            replacement=e.get('resolution','NO_E07_SUBSTITUTION'), replacement_rationale_source=SPEC if e else '',
            implementation_symbol=symbol, source_file=path,catalog_reference=catalog_ref,
            source_line=';'.join(str(n.lineno) for n in nodes) if sn else '',source_blob=sb or '',
            main_line=';'.join(map(str,ml)) if all(ml) else '',main_blob=mb or '',
            code_location=('MAIN_IDENTICAL_FILE' if all(ml) and mb==sb else 'MAIN_DISTINCT_FILE_WITH_SYMBOL' if all(ml) else 'SOURCE_SYMBOL_MAIN_UNCHECKED_OR_MISSING' if sn else 'UNRESOLVED_SYMBOL'),
            formula_or_spec=formula, inputs=inputs, applicability=UNK if e else c['live_scope'],
            oracle=e.get('oracle',ev.get('reference',{}).get('module','')),
            reference=ev.get('reference',{}).get('status',UNK), candidate_sha=ledger['candidate_sha'] if ev else '',
            independent_method=UNK if e else c['independent_reference_method'],
            historical_math_label=c['math_equivalence_state'],historical_fast_or_unit=t['unit_tested'],
            historical_hard=c['hard_test_state'],historical_real=c['real_data_test_state'],
            e07_authentic_label=e.get('authentic_evidence',''),
            real_receipt_scope=rr.get('status',UNK),real_receipt_source=rr.get('source',''),
            real_receipt_sha256=rr.get('artifact_sha256',''),real_rows=rr.get('rows'),
            real_unique_matches=rr.get('matches'),real_snapshots=rr.get('snapshots'),
            real_discrepancies=rr.get('discrepancies'),real_comparisons=rr.get('comparisons'),
            training_historical=t['training_status'],calibration_historical=t['calibration_status'],
            oos_historical=t['validation_status'],integration_historical=t['integration_tested'],
            certification='NOT_ATTESTED_IN_THIS_MATRIX',responsible_pr=o['primary_pr'],assignment_basis=o['assignment_basis'])
        r.update({g.lower():ev.get('gates',{}).get(g,{}).get('status',UNK) for g in GATES})
        rows.append(r)
    summary=dict(source_commit=source,main_commit=main,ci_candidate=ledger['candidate_sha'],
        issue_comments_reviewed=len(comments),issue_comment_urls=[c.get('html_url') or c.get('url') for c in comments],
        total=327,original_named=len(names),location_counts=dict(Counter(r['code_location'] for r in rows)),
        replacement_counts=dict(Counter(r['replacement'] for r in rows)),owners=dict(Counter(r['responsible_pr'] for r in rows)),
        exact_reference_ids=sum(r['reference']!=UNK for r in rows),
        exact_named_gate_ids={g:sum(r[g.lower()]=='OPEN_NAMED_CASES_OBSERVED' for r in rows) for g in GATES},
        authenticated_scoped_real_ids=len(real),individual_certifications_added=0)
    return rows,summary

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('repo','issue','comments','owners','ledger','output'): p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--real-evidence',type=Path)
    p.add_argument('--main-snapshot',type=Path)
    p.add_argument('--source',required=True); p.add_argument('--main',required=True)
    a=p.parse_args()
    def load(f): return json.loads(f.read_text(encoding='utf-8')) if f else None
    comments=load(a.comments)
    if comments and isinstance(comments[0],list): comments=[c for page in comments for c in page]
    rows,summary=build(a.repo,a.source,a.main,load(a.issue),comments,a.owners.read_text(encoding='utf-8'),load(a.ledger),load(a.real_evidence),load(a.main_snapshot))
    with a.output.open('x',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n'); w.writeheader(); w.writerows(rows)
    print(json.dumps({**summary,'matrix_sha256':hashlib.sha256(a.output.read_bytes()).hexdigest()},sort_keys=True))

if __name__=='__main__': main()
