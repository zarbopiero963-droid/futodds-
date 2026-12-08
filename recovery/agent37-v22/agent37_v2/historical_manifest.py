"""Resolve historical products absent from the legacy SQLite artifact index.

Only known shapes are accepted. A Drive checksum alone never substitutes for
a missing historical checksum. This module has no Drive write capability.
"""
import hashlib
import json
from pathlib import Path
import re

from .state import Stop, fingerprint, require

_SHA = re.compile(r"[a-f0-9]{64}")
_ID = re.compile(r"[A-Za-z0-9_-]{1,256}")
_LIMIT = 4_000_000


def _sha(s):
    return type(s) is str and _SHA.fullmatch(s)


def _ident(s):
    return type(s) is str and _ID.fullmatch(s)


def _name(s):
    return (type(s) is str and 0 < len(s) <= 200 and s not in (".", "..")
            and not any(c in s for c in "/\\:") and all(32 <= ord(c) < 127 for c in s))


def _digest(raw):
    return hashlib.sha256(raw).hexdigest()


def _mapping(raw):
    def pairs(xs):
        result = {}
        for k, v in xs:
            require(k not in result, "HISTORY_DUPLICATE_KEY")
            result[k] = v
        return result

    try:
        p = json.loads(raw, object_pairs_hook=pairs)
    except (ValueError, UnicodeError):
        raise Stop("HISTORY_INVALID_JSON") from None
    require(type(p) is dict, "HISTORY_INVALID_JSON")
    return p


def _metadata(v, fields):
    require(type(v) is dict and _ident(v.get("drive_id")) and _sha(v.get("sha256"))
            and type(v.get(fields)) is int and v[fields] > 0, "HISTORY_PRODUCT_NOT_PINNED")
    return {"drive_id":v["drive_id"], "sha256":v["sha256"], "size":v[fields]}


def select_historical(raw, *, manifest_sha, day, selector, bounded_siblings=()):
    """Select one pinned product without guessing IDs or synthesizing hashes.

    For the master-1 layout the caller must list the trusted checksums-sidecar
    parent using the independently verified sidecar ID in this manifest. Match
    exactly one file by the historical hash plus size. The other layouts
    bind direct IDs. An unnamed partition is addressed by ID, not path or
    list position.
    """
    require(type(raw) is bytes and 0 < len(raw) <= _LIMIT and _sha(manifest_sha)
            and _digest(raw) == manifest_sha, "HISTORY_MANIFEST_PIN")
    require(type(day) is str and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\.parquet",day)
            and _name(selector), "HISTORY_SELECTOR")
    p = _mapping(raw)
    if p.get("schema_version") == "master-1":
        require(p.get("source_file") == day, "HISTORY_SOURCE_MISMATCH")
        contents = p.get("verified_products")
        require(type(contents) is dict and selector in
                ("match_snapshots","nested_fields","residual_payloads"), "HISTORY_SELECTOR")
        expected = contents.get(selector)
        require(type(expected) is dict and _sha(expected.get("sha256"))
                and type(expected.get("bytes")) is int and expected["bytes"] > 0, "HISTORY_PRODUCT_NOT_PINNED")
        sidecar = contents.get("checksums")
        require(type(sidecar) is dict and _ident(sidecar.get("drive_id")), "HISTORY_SIDECAR")
        # This is scoped to the sidecar's verified parent, not a global lookup.
        require(type(bounded_siblings) in (tuple,list) and len(bounded_siblings) <= 1000,
                "HISTORY_SIBLING_LIMIT")
        hits = [v for v in bounded_siblings
                if type(v) is dict and v.get("sidecar_id") == sidecar["drive_id"]
                and v.get("sha256") == expected["sha256"] and v.get("size") == expected["bytes"]
                and _name(v.get("name"))]
        require(len(hits) == 1, "HISTORY_SIBLING_NOT_UNIQUE")
        return _metadata(hits[0], "size")
    version = p.get("manifest_version")
    require(version in ("MASTER_AUTONOMOUS_V1","MASTER_UNIFIED_V2"), "HISTORY_SCHEMA")
    require(type(p.get("source")) is dict and p["source"].get("name") == day, "HISTORY_SOURCE_MISMATCH")
    sections = ("products", "partitions" if version == "MASTER_AUTONOMOUS_V1" else "master_partitions")
    hits = []
    for group in sections:
        entries = p.get(group)
        require(type(entries) is list and len(entries) <= 1000
                and all(type(e) is dict for e in entries), "HISTORY_SCHEMA")
        hits.extend((group,e) for e in entries if e.get("name") == selector or
                    (e.get("name") is None and _ident(selector) and e.get("drive_id") == selector))
    require(len(hits) == 1 or (version == "MASTER_AUTONOMOUS_V1" and len(hits) == 2
                              and {group for group,_ in hits} == set(sections)),
            "HISTORY_PRODUCT_NOT_UNIQUE")
    pins = [_metadata(e, "bytes") for _,e in hits]
    require(all(pin == pins[0] for pin in pins), "HISTORY_PRODUCT_NOT_UNIQUE")
    require(all(e.get("remote_readback_verified") is True for _,e in hits),
            "HISTORY_READBACK_UNATTESTED")
    return pins[0]


def restore_historical_selection(remote, anchor, workdir, *, max_bytes):
    """Match current metadata to historical pin, then rehash the full object."""
    p = _metadata(anchor, "size")
    require(type(max_bytes) is int and 0 < p["size"] <= max_bytes, "HISTORY_SIZE_LIMIT")
    d = remote.describe(p["drive_id"])
    require(type(d) is dict and all(d.get(k)==v for k,v in p.items()), "HISTORY_PROVIDER_MISMATCH")
    root = Path(workdir)
    require(not root.exists() and not root.is_symlink() and root.parent.is_dir(), "HISTORY_NEW_WORKSPACE_REQUIRED")
    root.mkdir(mode=0o700)
    f = root / "verified-product"
    remote.download(p["drive_id"], f, p["size"])
    actual = fingerprint(f)
    require(actual.get("size")==p["size"] and actual.get("sha256")==p["sha256"],
            "HISTORY_READBACK_MISMATCH")
    return f
