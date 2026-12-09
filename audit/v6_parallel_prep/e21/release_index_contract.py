"""E21 synthetic validator for a generated public component index boundary.

The trusted inputs are an independently reviewed catalog/evidence manifest and
rendered candidate artifact map. This layer is not a DLP or Markdown parser.
"""
import argparse
from collections import Counter
import hashlib
import json
import re


_ID = re.compile(r"[A-Z0-9]{1,12}")
_STATUS = {"NOT_CERTIFIED", "SOFTWARE_TESTED", "SCIENTIFICALLY_VALIDATED"}
_PUBLIC_PATH = re.compile(r"docs/scientific-manual/[A-Za-z0-9_-]+\.md")


def _sha(data):
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def validate(catalog, public_index, artifacts, expected_counts):
    if not isinstance(catalog, list) or not isinstance(public_index, list):
        raise ValueError("catalog and index must be lists")
    if len(catalog) != sum(expected_counts.values()):
        raise ValueError("catalog size mismatch")
    trusted = {}
    counts = Counter()
    for c in catalog:
        if not isinstance(c, dict) or set(c) != {
            "id", "category", "visibility", "target", "card_sha256", "status", "evidence"
        }:
            raise ValueError("invalid authoritative row")
        ident = c["id"]
        if not isinstance(ident, str) or not _ID.fullmatch(ident) or ident in trusted:
            raise ValueError("invalid or duplicate catalog ID")
        if c["category"] not in expected_counts or c["status"] not in _STATUS:
            raise ValueError("unknown category/status")
        if c["visibility"] not in ("PUBLIC_APPROVED", "RESTRICTED"):
            raise ValueError("release visibility not approved")
        trusted[ident] = c
        counts[c["category"]] += 1
    if dict(counts) != expected_counts:
        raise ValueError("category census mismatch")
    seen = set()
    for entry in public_index:
        if not isinstance(entry, dict):
            raise ValueError("invalid index item")
        ident = entry.get("id")
        if not isinstance(ident, str) or ident in seen or ident not in trusted:
            raise ValueError("unexpected or repeated public ID")
        seen.add(ident)
        c = trusted[ident]
        base = {"id": ident, "category": c["category"], "visibility": c["visibility"]}
        if c["visibility"] == "RESTRICTED":
            if entry != base:
                raise ValueError("restricted row exposes non-approved metadata")
            continue
        target = c["target"]
        if not isinstance(target, str) or not _PUBLIC_PATH.fullmatch(target) or target not in artifacts:
            raise ValueError("public target unavailable or outside approved namespace")
        if not isinstance(artifacts[target], str) or _sha(artifacts[target]) != c["card_sha256"]:
            raise ValueError("stale or changed scientific card")
        evidence = c["evidence"]
        if c["status"] == "SCIENTIFICALLY_VALIDATED":
            if (not isinstance(evidence, dict) or set(evidence) != {"kind", "visibility", "card_sha256"}
                    or evidence["kind"] != "INDEPENDENT_REAL_DATA"
                    or evidence["visibility"] != "PUBLIC_APPROVED"
                    or evidence["card_sha256"] != c["card_sha256"]):
                raise ValueError("unsupported public scientific claim")
        want = {**base, "target": target, "status": c["status"]}
        if entry != want:
            raise ValueError("index drift or unapproved public field")
    if seen != set(trusted):
        raise ValueError("public index omits catalog component")
    return {"scope": "SYNTHETIC_OFFLINE_ONLY", "counts": dict(counts),
            "indexed": len(seen), "release_ready": False}


def example():
    target = "docs/scientific-manual/I01.md"
    content = "# Synthetic fixture: I01"
    catalog = [
        {"id": "I01", "category": "indicator", "visibility": "PUBLIC_APPROVED",
         "target": target, "card_sha256": _sha(content), "status": "NOT_CERTIFIED", "evidence": None},
        {"id": "I02", "category": "indicator", "visibility": "RESTRICTED",
         "target": None, "card_sha256": None, "status": "NOT_CERTIFIED", "evidence": None},
    ]
    public_index = [{"id": "I01", "category": "indicator", "visibility": "PUBLIC_APPROVED",
                     "target": target, "status": "NOT_CERTIFIED"},
                    {"id": "I02", "category": "indicator", "visibility": "RESTRICTED"}]
    return catalog, public_index, {target: content}, {"indicator": 2}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", required=True)
    parser.parse_args()
    print(json.dumps(validate(*example()), sort_keys=True))


if __name__ == "__main__":
    main()
