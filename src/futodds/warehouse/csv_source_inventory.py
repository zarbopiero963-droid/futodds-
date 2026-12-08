"""Reconcile purchased CSV ZIPs against the retained source manifests."""

from __future__ import annotations

from collections import Counter
import csv
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile

from futodds.warehouse.gaps import catalog_gaps

_MANIFEST = re.compile(r"manifest_(\d{4}-\d{2})\.json")
_MEMBER = re.compile(r"futodds_games_(\d{4}-\d{2}-\d{2})\.csv")
_SHA = re.compile(r"[0-9a-f]{64}")


def verify_csv_inventory(zip_root: Path, manifest_root: Path, *, inspect_headers: bool = False) -> dict:
    """Verify exact ZIP bytes and daily member coverage; never infer recovered data."""
    zip_root, manifest_root = Path(zip_root), Path(manifest_root)
    manifests = sorted(manifest_root.glob("manifest_*.json"))
    if not manifests:
        raise ValueError("CSV source manifests are missing.")
    expected: set[str] = set()
    observed: set[str] = set()
    receipt = []
    headers: Counter[tuple[int, str]] = Counter()
    for path in manifests:
        match = _MANIFEST.fullmatch(path.name)
        if not match:
            raise ValueError("Unexpected CSV source manifest name.")
        month = match.group(1)
        name = f"futodds_games_{month}.zip"
        expected.add(name)
        doc = json.loads(path.read_bytes())
        if (doc.get("schema") != "CSV_MASTER_ZIP_MANIFEST/v1"
                or doc.get("status") != "MASTER_PASS"
                or doc.get("month") != month):
            raise ValueError("Unqualified CSV source manifest.")
        signed = doc.get("source_zip_sha256")
        size = doc.get("source_zip_bytes")
        if not isinstance(signed, str) or _SHA.fullmatch(signed) is None or type(size) is not int or size <= 0:
            raise ValueError("CSV source manifest lacks a valid SHA-256 or size.")
        archive = zip_root / name
        with archive.open("rb") as stream:
            if archive.stat().st_size != size or hashlib.file_digest(stream, "sha256").hexdigest() != signed:
                raise ValueError("CSV source ZIP size or SHA-256 mismatch.")
            stream.seek(0)
            with ZipFile(stream) as snapshot:
                entries = [e.filename for e in snapshot.infolist() if not e.is_dir()]
                if len(set(entries)) != len(entries):
                    raise ValueError("Duplicate daily member in CSV source ZIP.")
                if inspect_headers:
                    for member in entries:
                        with snapshot.open(member) as csv_member:
                            line = csv_member.readline(256 * 1024 + 1)
                        if not line.endswith(b"\n") or len(line) > 256 * 1024:
                            raise ValueError("Missing or oversized CSV header.")
                        fields = next(csv.reader([line.decode("utf-8-sig")], strict=True))
                        if not fields or any(not f.strip() for f in fields) or len(set(fields)) != len(fields):
                            raise ValueError("Blank or duplicate CSV header field.")
                        signature = hashlib.sha256(
                            json.dumps(fields, ensure_ascii=True, separators=(",", ":")).encode("ascii")
                        ).hexdigest()
                        headers[len(fields), signature] += 1
        dates = set()
        for filename in entries:
            parsed = _MEMBER.fullmatch(filename)
            if not parsed or not parsed.group(1).startswith(month + "-"):
                raise ValueError("Unexpected member in CSV source ZIP.")
            day = parsed.group(1)
            if day in dates or day in observed:
                raise ValueError("Duplicate daily member in CSV source ZIP.")
            dates.add(day)
        recorded = doc.get("dates", {}).get("filename_dates")
        if (not isinstance(recorded, list) or not dates or sorted(recorded) != sorted(dates)
                or len(dates) != doc.get("csv_members_ok")):
            raise ValueError("CSV member dates do not match the retained manifest.")
        observed.update(dates)
        receipt.append({"archive": name, "bytes": size, "sha256": signed, "days": len(dates)})
    if {p.name for p in zip_root.glob("*.zip")} != expected:
        raise ValueError("CSV archive directory and manifests do not match.")
    document = catalog_gaps(observed)
    document.update({
        "source_zip_count": len(receipt),
        "source_zip_bytes": sum(item["bytes"] for item in receipt),
        "source_zip_manifest_sha256": hashlib.sha256(
            json.dumps(receipt, sort_keys=True, separators=(",", ":")).encode("ascii")
        ).hexdigest(),
    })
    if inspect_headers:
        document["source_header_variants"] = [
            {"n_columns": width, "sha256": digest, "n_days": count}
            for (width, digest), count in sorted(headers.items())
        ]
    return document
