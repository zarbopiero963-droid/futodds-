"""Audit catalog edges and compute conservative, PR-scoped regression selection.

The declared graph is not exhaustive runtime provenance. Registered call-chain
contracts and conservative module-import edges are stronger/different evidence;
they are never inferred from merely sharing an implementation module.
"""
import argparse
import ast
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

E08="docs/v6-prematch-evidence/FORMULA_REGISTRY.json"
CATALOG="src/futodds/science/data/catalog_511.json"
E07="docs/v6-prematch-evidence/E07_CATALOG_JOIN.json"
# Reviewed interfaces exercised by the paired-period integration suite.
# Edges are downstream consumer -> upstream ID, not production wiring claims.
INTEGRATION={
    "27":{"34"},"29":{"34"},"30":{"34"},"32":{"34"},
}
INTEGRATION_TEST="tests/scientific/test_e08_id34_paired_periods.py"
ID=re.compile(r"[A-Z]*[0-9]+")
PYTEST_METHOD=re.compile(r"test_[A-Za-z0-9_]+")

def unique(rows,key):
    result={}
    for row in rows:
        k=row[key]
        if not isinstance(k,str) or not ID.fullmatch(k) or k in result:
            raise ValueError(f"duplicate or unsupported ID: {k!r}")
        result[k]=row
    return result

def closure(seeds, graph):
    seen=set(seeds)
    stack=list(sorted(seen))
    while stack:
        for node in graph.get(stack.pop(),()):
            if node not in seen:
                seen.add(node)
                stack.append(node)
    return seen

def cyclic_groups(graph):
    pending=set(graph)
    result=[]
    rg=reverse(graph)
    while pending:
        node=min(pending)
        group=closure({node},graph)&closure({node},rg)
        pending-=group
        if len(group)>1:
            result.append(sorted(group))
    return result

def reverse(graph):
    out=defaultdict(set)
    for consumer,deps in graph.items():
        for dep in deps:
            out[dep].add(consumer)
    return out

def selector(entry):
    symbol=entry["symbol"]
    path,_,_=symbol.partition("::")
    if not re.fullmatch(r"src/futodds/(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+\.py",path):
        raise ValueError("unapproved implementation source mapping")
    oracle=entry["oracle"]
    if not re.fullmatch(r"tests/(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+\.py",oracle):
        raise ValueError("unapproved pytest file")
    methods=entry["case_counts"]
    if not methods or any(not PYTEST_METHOD.fullmatch(k) or type(v) is not int or v<1 for k,v in methods.items()):
        raise ValueError("invalid test mapping")
    return path,tuple(f"{oracle}::{m}" for m in sorted(methods))

def module_path(module):
    if not module or not re.fullmatch(r"futodds(?:\.[A-Za-z0-9_]+)+",module):
        return None
    return "src/"+module.replace(".","/")+".py"

def imports(root):
    """Conservative static module imports only, including relative imports."""
    base=root/"src/futodds"
    paths={}
    scan={}
    for p in sorted(base.rglob("*.py")):
        path=p.relative_to(root).as_posix()
        if p.is_symlink() or p.resolve()!=p:
            raise ValueError("symlink in science inputs")
        m=path.removeprefix("src/").removesuffix(".py").replace("/",".")
        paths[m.removesuffix(".__init__")]=path
        scan[path]=(m,ast.parse(p.read_bytes(),filename=path))
    graph={p:set() for p in scan}
    dynamic=set()
    for path,(module,tree) in scan.items():
        package=module.split(".")[:-1]
        for n in ast.walk(tree):
            candidates=[]
            if isinstance(n,ast.Import):
                candidates=[a.name for a in n.names]
            elif isinstance(n,ast.ImportFrom):
                if n.level:
                    if n.level>len(package): continue
                    prefix=".".join(package[:len(package)-n.level+1])
                    module_name=".".join(filter(None,(prefix,n.module)))
                else:
                    module_name=n.module or ""
                candidates=[module_name,*[module_name+"."+a.name for a in n.names]]
            elif isinstance(n,ast.Call) and (
                isinstance(n.func,ast.Name) and n.func.id=="__import__"
                or isinstance(n.func,ast.Attribute) and n.func.attr=="import_module"
            ):
                dynamic.add(path)
            graph[path].update(paths[x] for x in candidates if x in paths and paths[x]!=path)
    return graph,dynamic

def build(catalog,registry,e07,*,integration=None,expected=511):
    c=unique(catalog["slots"],"slot_id")
    r=unique(registry["entries"],"id")
    q=unique(e07["entries"],"slot_id")
    if len(c)!=expected or not (r.keys()|q.keys())<=c.keys():raise ValueError("catalog cardinality or registry mismatch")
    sources={}
    nodes={}
    layers={name: defaultdict(set) for name in ("catalog","registered_math","registered_integration")}
    for sid,one in c.items():
        cpath=module_path(one.get("implementation_module"))
        epath=module_path(q.get(sid,{}).get("module"))
        rpath, tests=selector(r[sid]) if sid in r else (None,())
        sources[sid]={x for x in (cpath,epath,rpath) if x}
        nodes[sid]=tests
        cl=one["dependencies"]
        rl=r.get(sid,{}).get("dependencies",[])
        for name,edge in (("catalog",cl),("registered_math",rl)):
            if (not isinstance(edge,list)
                    or any(not isinstance(d,str) for d in edge)
                    or len(edge)!=len(set(edge))):
                raise ValueError("missing or duplicate dependency declaration")
            layers[name][sid].update(edge)
    for sid,ds in (integration if integration is not None else INTEGRATION).items():
        if sid not in c: raise ValueError("unknown integration consumer")
        layers["registered_integration"][sid].update(ds)
    combined={}
    for sid in c:
        both=set().union(*(layer.get(sid,()) for layer in layers.values()))
        if not both<=c.keys(): raise ValueError(f"unknown dependency for {sid}")
        if sid in both: raise ValueError(f"self dependency for {sid}")
        combined[sid]=both
    return c,r,q,combined,layers,sources,nodes

def plan(root,changed):
    data=[(root/p).read_bytes() for p in (CATALOG,E08,E07)]
    c,r,q,g,layers,s,nodes=build(*map(json.loads,data))
    imports_g,dynamic=imports(root)
    if any(not isinstance(p,str) or p.startswith("/") or ".." in p.split("/") for p in changed):
        raise ValueError("changed paths must be repository-relative")
    changed_files=set(changed)
    # When any registry/policy or environment lock changes, no selective selection is safe.
    global_change=(changed_files & {CATALOG,E08,E07,"pyproject.toml","requirements.lock"}) or {
        p for p in changed_files if p.startswith(".github/workflows/")}
    changed_code=changed_files & imports_g.keys()
    consumers=closure(changed_code,reverse(imports_g))
    missing_sources={sid:sorted(x for x in paths if x not in imports_g) for sid,paths in s.items() if not paths<=imports_g.keys()}
    directly_affected={sid for sid,paths in s.items() if paths & consumers}
    doc_changes={sid for sid,entry in r.items() if entry["formula"] in changed_files or entry["oracle"] in changed_files}
    affected=set(c) if global_change else closure(directly_affected|doc_changes,reverse(g))
    hits=affected&r.keys()
    exact=sorted({n for sid in hits for n in nodes[sid]})
    if affected & (set(INTEGRATION)|{"34"}) and (root/INTEGRATION_TEST).is_file():
        exact.append(INTEGRATION_TEST)
    unmapped_paths=changed_files-changed_code-{r[sid]["formula"] for sid in hits}-{r[sid]["oracle"] for sid in hits}
    cycles=cyclic_groups(g)
    unresolved=sorted(i for i,paths in s.items() if not paths)
    return {"schema":"futodds-dependency-impact-v1","catalog_ids":len(c),"math_registry_ids":len(r),
            "candidate_qa_overlays":len(q),"module_inventory":len(imports_g),
            "input_sha256":dict(zip((CATALOG,E08,E07),(hashlib.sha256(x).hexdigest() for x in data),strict=True)),
            "declared_edge_counts":{name:sum(map(len,layer.values())) for name,layer in layers.items()},
            "unique_component_edges":sum(map(len,g.values())),
            "declared_dependency_cycles":cycles,
            "known_cycle_members":sorted({i for group in cycles for i in group}),
            "cycles_by_layer":{name:cyclic_groups(layer) for name,layer in layers.items()},
            "symbol_source_mapping_missing":unresolved,
            "source_paths_missing":missing_sources,"dynamic_import_module_count":len(dynamic),
            "changed_files":sorted(changed_files),"unmapped_changed_paths":sorted(unmapped_paths),
            "recommend_full_ci":bool(global_change or unmapped_paths or cycles or (dynamic&consumers)),
            "impacted_module_count":len(consumers),"directly_affected_ids":sorted(directly_affected),
            "impacted_e08_ids":sorted(hits),"other_impacted_ids_report_only":sorted(affected-r.keys()),
            "e08_only_pytest_selection":exact,
            "edge_provenance":{i:{kind:sorted(layer.get(i,())) for kind,layer in layers.items() if layer.get(i)} for i in sorted(c)},
            "evidence_limit":"DECLARED_EDGES_PLUS_CONSERVATIVE_STATIC_MODULE_IMPORTS_NOT_RUNTIME_CERTIFICATION"}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,required=True)
    parser.add_argument("--changed",action="append",default=[])
    parser.add_argument("--run-e08",action="store_true",help="Run just registered E08 tests; not a release gate")
    parser.add_argument("--junit",type=Path,help="Optional JUnit destination when executing tests")
    args=parser.parse_args()
    root=args.root.resolve()
    result=plan(root,args.changed)
    if args.run_e08:
        selected=result["e08_only_pytest_selection"]
        if not selected:
            result["selective_result"]={"status":"NO_TESTS_SELECTED"}
        else:
            for node in selected:
                file=root/node.split("::",1)[0]
                if not file.is_file() or file.resolve()!=file:
                    raise ValueError("unapproved test file")
            junit=["--junitxml="+str(args.junit.resolve())] if args.junit else []
            proc=subprocess.run([sys.executable,"-m","pytest","-q",*junit,*selected],cwd=root,
                                stdout=sys.stderr,timeout=300)
            result["selective_result"]={"status":"PASS" if proc.returncode==0 else "FAIL",
                                        "returncode":proc.returncode,"target_count":len(selected),
                                        "full_ci_replaced":False}
    print(json.dumps(result,sort_keys=True,indent=2))
    if result.get("selective_result",{}).get("status")=="FAIL":
        return 1
    return 2 if result["known_cycle_members"] or result["symbol_source_mapping_missing"] or result["source_paths_missing"] else 0

if __name__=="__main__":
    raise SystemExit(main())
