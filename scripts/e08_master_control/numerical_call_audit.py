"""Static check candidates; never converts a syntactic match to a numeric failure."""
import argparse
import ast
from collections import Counter, defaultdict
from dataclasses import dataclass
import importlib.util
import json
from pathlib import Path

from dependency_impact import CATALOG, E07, E08, reverse, closure

FUN=(ast.FunctionDef,ast.AsyncFunctionDef)
@dataclass(frozen=True)
class Site:
    caller:str
    callee:str
    line:int

def name(x):
    if isinstance(x,ast.Name): return x.id
    if isinstance(x,ast.Attribute):
        head=name(x.value)
        return head+"."+x.attr if head else None
    return None

def assignments(nodes):
    # Conservative, including binding in nested bodies: ambiguous local names
    # are not promoted to known calls.
    out=set()
    for stmt in nodes:
        for x in ast.walk(stmt):
            if isinstance(x,ast.Name) and isinstance(x.ctx,(ast.Store,ast.Del)):
                out.add(x.id)
            elif isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and x is not stmt:
                out.add(x.name)
            elif isinstance(x,ast.Import):
                out.update(a.asname or a.name.split(".")[0] for a in x.names)
            elif isinstance(x,ast.ImportFrom):
                out.update(a.asname or a.name for a in x.names)
            elif isinstance(x,ast.ExceptHandler) and x.name:
                out.add(x.name)
    return out

def module_symbols(tree,module,is_init):
    entries=defaultdict(set)
    package=module if is_init else module.rpartition(".")[0]
    for node in tree.body:
        if isinstance(node,(*FUN,ast.ClassDef)):
            entries[node.name].add(module+"."+node.name)
        elif isinstance(node,ast.Import):
            for a in node.names:
                key=a.asname or a.name.split(".")[0]
                entries[key].add(a.name if a.asname else key)
        elif isinstance(node,ast.ImportFrom):
            if node.level:
                try: dest=importlib.util.resolve_name("."*node.level+(node.module or ""),package)
                except (ImportError,ValueError): continue
            else:
                dest=node.module or ""
            for a in node.names:
                if a.name!="*":
                    entries[a.asname or a.name].add(dest+"."+a.name)
        else:
            for k in assignments([node]): entries[k].add(None)
    return {k:next(iter(v)) for k,v in entries.items() if len(v)==1 and None not in v}

def body_walk(node):
    stack=list(reversed(node.body))
    while stack:
        x=stack.pop()
        yield x
        if not isinstance(x,(*FUN,ast.ClassDef,ast.Lambda)):
            stack.extend(reversed(list(ast.iter_child_nodes(x))))

def functions(tree,module):
    for x in tree.body:
        if isinstance(x,FUN): yield module+"."+x.name,x
        elif isinstance(x,ast.ClassDef):
            yield module+"."+x.name,None
            for y in x.body:
                if isinstance(y,FUN): yield module+"."+x.name+"."+y.name,y

def local_shadow(node):
    a=node.args
    p={x.arg for x in (*a.posonlyargs,*a.args,*a.kwonlyargs)}
    if a.vararg:p.add(a.vararg.arg)
    if a.kwarg:p.add(a.kwarg.arg)
    return p|assignments(node.body)

def hints(x):
    if not isinstance(x,ast.BinOp):return None
    if isinstance(x.op,ast.Sub):
        if isinstance(x.left,ast.Constant) and type(x.left.value) in (float,int) and x.left.value==1:
            return "UNIT_COMPLEMENT"
        if isinstance(x.left,ast.Call) and isinstance(x.right,ast.Call):
            neighbors=((name(y.func) or "").lower() for y in (x.left,x.right))
            if any(token in l for l in neighbors for token in ("cdf","pmf","sf","probab","survival")):
                return "DISTRIBUTION_SUBTRACTION"
    if isinstance(x.op,ast.Div) and not isinstance(x.right,ast.Constant):
        return "NONCONSTANT_DIVISOR"
    return None

def audit(root):
    cat=json.loads((root/CATALOG).read_bytes())
    reg=json.loads((root/E08).read_bytes())
    e07=json.loads((root/E07).read_bytes())
    indexes={x["id"]:x for x in reg["entries"]}
    recovered={x["slot_id"]:x for x in e07["entries"]}
    slots={}
    for s in cat["slots"]:
        ID=s["slot_id"]
        old=recovered.get(ID,{})
        if ID in slots:raise ValueError("duplicate ID")
        spec=indexes.get(ID,{}).get("symbol")
        if spec:
            p,_,raw=spec.partition("::")
            module=p.removeprefix("src/").removesuffix(".py").replace("/",".")
        else:
            module=old.get("module",s.get("implementation_module"))
            raw=old.get("symbol",s.get("implementation_symbol"))
        slots[ID]=[module+"."+symbol.strip() for symbol in raw.split(",") if symbol.strip()] if module and raw else []
    if len(slots)!=511:raise ValueError("wrong catalog cardinality")
    parsed={}
    for p in (root/"src/futodds").rglob("*.py"):
        if p.is_symlink() or p.resolve()!=p: raise ValueError("ambiguous source path")
        rel=p.relative_to(root/"src").as_posix()
        mod=rel.removesuffix(".py").replace("/",".").removesuffix(".__init__")
        tr=ast.parse(p.read_text(encoding="utf-8"))
        parsed[mod]=(tr,module_symbols(tr,mod,p.name=="__init__.py"))
    defs={key:(mod,fn) for mod,(tree,_) in parsed.items() for key,fn in functions(tree,mod)}
    hits=defaultdict(list)
    calls=defaultdict(set)
    unresolved=0
    for key,(mod,fn) in sorted(defs.items()):
        if fn is None:continue
        binds=parsed[mod][1]
        shadow=local_shadow(fn)
        for node in body_walk(fn):
            if hint:=hints(node):hits[key].append((hint,node.lineno))
            if not isinstance(node,ast.Call):continue
            call=name(node.func)
            if not call: unresolved+=1; continue
            head,dot,trail=call.partition(".")
            dest=binds.get(head)
            if head not in shadow and dest:
                qualified=dest+dot+trail
                if qualified in defs:calls[key].add(qualified)
                else: unresolved+=1
            else:unresolved+=1
    reverse_calls=reverse(calls)
    rows=[]
    for sid, symbols in slots.items():
        found=set(symbols)&defs.keys()
        direct=set().union(*(reverse_calls.get(s,()) for s in found))
        transitive=closure(found,reverse_calls)-found
        downstream=transitive-direct
        rows.append({"id":sid,"source_status":"STATIC_SYMBOL_FOUND" if found else "NO_STATIC_SYMBOL",
                     "symbols":symbols,"detected_direct_callers":sorted(direct),
                     "detected_indirect_callers":sorted(downstream),
                     "numeric_syntax_hints":[{"symbol":s,"kind":h,"line":n} for s in sorted(found) for h,n in hits[s]]})
    return {"scope":"STATIC_IMPORT_BINDING_CANDIDATES_AND_SYNTAX_HINTS_NOT_RUNTIME_PROOF",
            "ids":len(rows),"python_modules":len(parsed),"callable_definitions":len(defs),
            "detected_function_edges":sum(map(len,calls.values())),
            "call_nodes_without_exact_internal_target":unresolved,
            "ids_with_static_symbol":sum(r["source_status"]=="STATIC_SYMBOL_FOUND" for r in rows),
            "ids_with_detected_callers":sum(bool(r["detected_direct_callers"]) for r in rows),
            "ids_with_numeric_syntax_hints":sum(bool(r["numeric_syntax_hints"]) for r in rows),
            "hint_types":dict(Counter(h["kind"] for row in rows for h in row["numeric_syntax_hints"])),
            "rows":rows}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,required=True)
    parser.add_argument("--summary-only",action="store_true")
    args=parser.parse_args()
    result=audit(args.root.resolve())
    if args.summary_only:result.pop("rows")
    print(json.dumps(result,sort_keys=True,indent=2))

if __name__=="__main__":
    main()
