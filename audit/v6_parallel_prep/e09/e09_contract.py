"""E09 isolated contract draft; structural/PIT evidence is not science."""
import argparse
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

CATALOG_BLOB = "63dbcb22001848bd31791bb7bdf52e333397810e"
PLAN_BLOB = "9ef8e7294ccb4c352ca528fac86326d11c872047"
PRE = {f"I{i:02}" for i in range(1, 68)}
LAB = {f"I{i:02}" for i in range(68, 98)}
NAMESPACES = {"PRE_MATCH": "futodds.e09.prematch", "LIVE_LAB": "futodds.e09.live_lab"}
KNOWN_MISMATCH = {"I82": "goal_drought_anomaly", "I83": "scoring_rate_deviation"}
NO_CLAIM = "CONTRACT_ONLY_NOT_CERTIFIED"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def pinned(path, sha):
    raw = Path(path).read_bytes()
    actual = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    require(actual == sha, "unexpected upstream blob")
    return raw


def classify(catalog, plan_text):
    phase, suffix = plan_text.split("### V6-E09\n", 1)
    del phase
    e09 = suffix.split("### V6-E10\n", 1)[0]
    line = next(s for s in e09.splitlines() if s.startswith("- **Componenti:**"))
    plan_ids = re.findall(r"`(I[0-9]{2})`", line)
    require(set(plan_ids) == PRE and len(plan_ids) == len(PRE), "unexpected E09 plan")
    slots = [r for r in catalog["slots"] if r["family"] == "INDICATOR"]
    require(len(slots) == 97 and {r["slot_id"] for r in slots} == PRE | LAB,
            "indicator registry coverage/duplicate")
    result = {}
    for row in slots:
        ident = row["slot_id"]
        live = ident in LAB
        scope_matches = ((row.get("batch3_scope") == "LIVE_ONLY") == live
                         and (".live_only." in row["implementation_module"]) == live)
        quarantined = ident in KNOWN_MISMATCH
        require(
            (not scope_matches and row.get("batch3_scope") is None
             and row["implementation_module"] == "futodds.science.indicators_prematch"
             and row["implementation_symbol"] == KNOWN_MISMATCH[ident]) if quarantined else scope_matches,
            "catalog indicator scope drift",
        )
        scope = "LIVE_LAB" if live else "PRE_MATCH"
        result[ident] = {
            "namespace": NAMESPACES[scope], "id": ident, "scope": scope,
            "module": row["implementation_module"], "symbol": row["implementation_symbol"],
            "evidence": NO_CLAIM, "production_enabled": False,
            "scope_quarantined": quarantined,
        }
    return result


def timestamp(raw):
    require(isinstance(raw, str) and "T" in raw, "timestamp must be ISO datetime")
    value = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    require(value.utcoffset() is not None, "timestamp must contain timezone")
    return value


def check_invocation(registry, fixture):
    """Require PRE_MATCH publication strictly before cutoff; LIVE_LAB is inclusive."""
    identity_fields = {"namespace","id","scope","evidence","production_enabled"}
    require(set(fixture) == identity_fields | {"kickoff_at","cutoff_at","inputs"}, "unknown/missing contract field")
    ident = fixture["id"]
    require(isinstance(ident, str) and ident in registry, "unknown indicator")
    row = registry[ident]
    require(not row["scope_quarantined"], "catalog-vs-roadmap scope unresolved")
    require(all(fixture[k] == row[k] for k in identity_fields), "scope/identity or evidence mismatch")
    require(fixture["production_enabled"] is False, "operational use forbidden")
    now, kickoff = map(timestamp, (fixture["cutoff_at"], fixture["kickoff_at"]))
    require((now < kickoff) if row["scope"] == "PRE_MATCH" else (now >= kickoff),
            "cutoff conflicts with scope")
    inputs = fixture["inputs"]
    require(isinstance(inputs, list) and inputs, "input availability absent")
    seen = set()
    for entry in inputs:
        require(isinstance(entry, dict) and set(entry) == {"name","available_at"}, "input availability malformed")
        key = entry["name"]
        require(isinstance(key, str) and key and key not in seen, "invalid/duplicate input")
        seen.add(key)
        available = timestamp(entry["available_at"])
        if row["scope"] == "PRE_MATCH":
            require(available < now, "input must be available before cutoff")
        else:
            require(available <= now, "input unavailable at cutoff")
    return {"contract": "PASS", "id": ident, "evidence": NO_CLAIM, "production_enabled": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog")
    parser.add_argument("plan")
    parser.add_argument("--fixture")
    args = parser.parse_args()
    registry = classify(json.loads(pinned(args.catalog, CATALOG_BLOB)), pinned(args.plan, PLAN_BLOB).decode())
    data = check_invocation(registry, json.loads(Path(args.fixture).read_bytes())) if args.fixture else {
        "rows": [registry[k] for k in sorted(registry)], "evidence": NO_CLAIM, "production_enabled": False,
    }
    print(json.dumps(data, sort_keys=True))


if __name__ == "__main__":
    main()
