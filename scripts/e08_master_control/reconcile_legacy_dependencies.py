"""Preserve, type and audit legacy cycle edges without rewriting the catalog."""
import argparse
import hashlib
import json
from pathlib import Path

from dependency_impact import CATALOG,E08,E07,build,cyclic_groups

# Consumer -> prerequisite. Only directly demonstrated delegations become
# ordering edges. Others remain provenance or scope information.
REVIEW={
    **{(a,b):("CO_ESTIMATED","ratings.fit_attack_defence: returns sibling estimates from one fit")
       for a,b in (("11","12"),("11","17"),("12","11"),("17","11"))},
    **{(a,b):("SHARED_OUTPUT_BUNDLE","ratings.home_away_split_strengths: produces sibling views")
       for a,b in (("13","14"),("13","15"),("13","16"),("14","13"),("15","13"),("16","13"))},
    ("18","19"):("OUTPUT_CONTRACT","distributions.score_matrix_from_lambdas returns matrix and tail without calling the class"),
    ("19","18"):("ORDER_IF_FACTORY","markets.ScoreMatrix.from_lambdas explicitly calls score_matrix_from_lambdas"),
    ("196","323"):("VALIDATED_BY","pricing method over_under does not call the validation method"),
    ("323","196"):("ORDER_IF_CHECKER","markets.ScoreMatrix.over_under_monotonicity calls self.over_under"),
    ("207","22"):("ALIAS_OF","both catalog IDs route to ScoreMatrix.correct_score (canonical ID22)"),
    ("22","207"):("ALIAS_BACKLINK","same function; no second implementation or dependency"),
    ("326","219"):("ALIAS_OF","both catalog IDs route to scoring.fair_odds (canonical ID219)"),
    ("219","326"):("ALIAS_BACKLINK","same function; no second implementation or dependency"),
    ("5","68"):("MODEL_EQUIVALENCE","negative_binomial_pmf does not call gamma_poisson_pmf"),
    ("68","5"):("ORDER_IF_WRAPPER","gamma_poisson_pmf delegates to negative_binomial_pmf"),
    ("50","51"):("SHARED_CANONICAL_40","both are documented views of ratings.time_decay_weighted_mean, canonical ID40"),
    ("51","50"):("SHARED_CANONICAL_40","both are documented views of ratings.time_decay_weighted_mean, canonical ID40"),
}
CATALOG_PIN="aa328b808421b351deb8bf7cb7f275b9576aa0977d6853224b060be0777acadd"

def reconcile(graph,layers,review=REVIEW):
    groups=cyclic_groups(layers["catalog"])
    want={(a,b) for group in groups for a in group for b in layers["catalog"][a] if b in group}
    if set(review)!=want:
        raise ValueError("review coverage changed or contains unverified edges")
    ordered={k:set(v) for k,v in graph.items()}
    for (a,b),(kind,why) in review.items():
        if not kind or not why:
            raise ValueError("review requires a disposition and rationale")
        # Never erase a registered mathematical or registered integration
        # edge merely because a legacy copy is conceptual.
        if (not kind.startswith("ORDER_IF_") and b not in layers["registered_math"].get(a,())
                and b not in layers["registered_integration"].get(a,())):
            ordered[a].remove(b)
    return groups,ordered

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,required=True)
    a=parser.parse_args()
    raws=[(a.root/f).read_bytes() for f in (CATALOG,E08,E07)]
    if hashlib.sha256(raws[0]).hexdigest()!=CATALOG_PIN:
        raise ValueError("catalog changed: reconcile edge types again")
    _,_,_,g,layers,_,_=build(*map(json.loads,raws))
    groups,ordered=reconcile(g,layers)
    refs={}
    for name in ("ratings.py","distributions.py","markets.py","scoring.py"):
        p=a.root/"src/futodds/science"/name
        refs[name]=hashlib.sha256(p.read_bytes()).hexdigest()
    result={"scope":"TYPED_LEGACY_EDGE_RECONCILIATION_NOT_RUNTIME_ATTESTATION",
            "legacy_catalog_unchanged":True,"legacy_groups":groups,"reviewed_edges":len(REVIEW),
            "conditional_runtime_order_edges":sum(k.startswith("ORDER_IF_") for k,_ in REVIEW.values()),
            "remaining_mixed_graph_cycles":cyclic_groups(ordered),
            "reviewed_input_catalog_sha256":CATALOG_PIN,"implementation_module_hashes":refs,
            "dispositions":[{"consumer":a,"prerequisite":b,"type":k,"basis":v}
                            for (a,b),(k,v) in sorted(REVIEW.items())]}
    print(json.dumps(result,sort_keys=True,indent=2))
    return 2 if result["remaining_mixed_graph_cycles"] else 0

if __name__=="__main__":
    raise SystemExit(main())
