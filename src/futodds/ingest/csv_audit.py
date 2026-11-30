"""Lossless audit of monthly PRE-MATCH CSV ZIP archives.

This pipeline is independent of Codex Parquet MASTER. It never writes
MASTER_LOCK.json, MASTER_CHECKPOINT.json, or any file under Drive MASTER.
"""

from __future__ import annotations

import csv
import hashlib
import io
import zipfile
from collections import Counter
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterable, Iterator


class CsvAuditError(ValueError):
    """Raised when a ZIP/CSV archive cannot be read losslessly."""


@dataclass
class MemberAudit:
    name: str
    crc32: int
    compress_size: int
    file_size: int
    sha256: str
    encoding: str
    delimiter: str
    has_header: bool
    columns: list[str]
    n_rows: int
    n_columns: int
    null_counts: dict[str, int]
    empty_counts: dict[str, int]
    dialect: str
    header_duplicates: list[str]
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ZipAudit:
    path: str
    sha256: str
    size_bytes: int
    n_members: int
    n_csv_members: int
    members: list[MemberAudit]
    schema_fingerprint: str
    errors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        return payload


def sha256_file(path: str | Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as fh:
        while True:
            chunk = fh.read(chunk_size)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _detect_encoding(raw: bytes) -> str:
    if raw.startswith(b"\xef\xbb\xbf"):
        return "utf-8-sig"
    # Prefer utf-8, then latin-1 as a lossless single-byte fallback so every
    # byte is preserved if the file is not valid UTF-8.
    try:
        raw.decode("utf-8")
        return "utf-8"
    except UnicodeDecodeError:
        return "latin-1"


def _decode(raw: bytes, encoding: str) -> str:
    return raw.decode(encoding)



def _choose_delimiter(first_line: str) -> str:
    """Pick the delimiter that yields the most separators on the header line."""
    candidates = [',', ';', '\t', '|']
    counts = {d: first_line.count(d) for d in candidates}
    best = max(counts.values())
    if best <= 0:
        return ","
    for d in candidates:
        if counts[d] == best:
            return d
    return ","


def audit_csv_bytes(raw: bytes, *, name: str = "memory.csv") -> MemberAudit:
    encoding = _detect_encoding(raw)
    text = _decode(raw, encoding)
    sample = text[:8192]
    first_line = text.splitlines()[0] if text.splitlines() else ""
    delimiter = _choose_delimiter(first_line)
    dialect_name = "detected"
    try:
        has_header = csv.Sniffer().has_header(sample) if sample.strip() else False
    except csv.Error:
        has_header = True

    reader = csv.reader(io.StringIO(text), delimiter=delimiter)
    rows = list(reader)
    notes: list[str] = []
    if not rows:
        columns: list[str] = []
        body: list[list[str]] = []
        notes.append("empty file")
        has_header = False
    elif has_header:
        columns = [c.strip() for c in rows[0]]
        body = rows[1:]
    else:
        width = max(len(r) for r in rows)
        columns = [f"col_{i+1}" for i in range(width)]
        body = rows
        notes.append("header not detected; synthetic column names assigned")

    # Pad ragged rows so column statistics stay aligned without dropping cells.
    width = len(columns)
    max_width = max([width] + [len(r) for r in body]) if body else width
    if max_width > width:
        columns = columns + [f"extra_col_{i+1}" for i in range(max_width - width)]
        width = max_width
        notes.append("ragged rows required extra synthetic columns to avoid data loss")
    ragged = 0
    padded: list[list[str]] = []
    for row in body:
        if len(row) != width:
            ragged += 1
        if len(row) < width:
            padded.append(row + [""] * (width - len(row)))
        else:
            padded.append(list(row))
    if ragged:
        notes.append(f"ragged_rows={ragged}")

    null_counts: dict[str, int] = {c: 0 for c in columns}
    empty_counts: dict[str, int] = {c: 0 for c in columns}
    null_tokens = {"", "na", "n/a", "null", "none", "nan", "#n/a"}
    for row in padded:
        for col, cell in zip(columns, row):
            value = "" if cell is None else str(cell).strip()
            if value == "":
                empty_counts[col] += 1
            if value.lower() in null_tokens:
                null_counts[col] += 1

    counts = Counter(columns)
    header_duplicates = sorted([c for c, n in counts.items() if n > 1])
    if header_duplicates:
        notes.append(f"duplicate header names: {header_duplicates}")

    return MemberAudit(
        name=name,
        crc32=0,
        compress_size=len(raw),
        file_size=len(raw),
        sha256=sha256_bytes(raw),
        encoding=encoding,
        delimiter=delimiter,
        has_header=has_header,
        columns=columns,
        n_rows=len(padded),
        n_columns=len(columns),
        null_counts=null_counts,
        empty_counts=empty_counts,
        dialect=dialect_name,
        header_duplicates=header_duplicates,
        notes=notes,
    )


def iter_zip_members(path: str | Path) -> Iterator[tuple[zipfile.ZipInfo, bytes]]:
    archive = Path(path)
    if not zipfile.is_zipfile(archive):
        raise CsvAuditError(f"not a zip file: {archive}")
    with zipfile.ZipFile(archive) as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            with zf.open(info, "r") as fh:
                yield info, fh.read()


def audit_zip(path: str | Path, *, csv_suffixes: tuple[str, ...] = (".csv", ".txt")) -> ZipAudit:
    """Read every member of a monthly ZIP, hashing the archive and each CSV."""
    archive = Path(path)
    if not archive.is_file():
        raise CsvAuditError(f"missing archive: {archive}")
    file_sha = sha256_file(archive)
    members: list[MemberAudit] = []
    errors: list[str] = []
    n_members = 0
    with zipfile.ZipFile(archive) as zf:
        # Test CRC integrity first without dropping unread members later
        bad = zf.testzip()
        if bad is not None:
            errors.append(f"CRC failed for member {bad}")
        for info in zf.infolist():
            if info.is_dir():
                continue
            n_members += 1
            raw = zf.read(info)
            lower = info.filename.lower()
            if lower.endswith(csv_suffixes):
                audit = audit_csv_bytes(raw, name=info.filename)
                audit.crc32 = info.CRC
                audit.compress_size = info.compress_size
                audit.file_size = info.file_size
                if info.file_size != len(raw):
                    audit.notes.append(
                        f"size mismatch: zip header {info.file_size} vs bytes read {len(raw)}"
                    )
                members.append(audit)
            else:
                # Non-CSV members are still hashed so the audit is lossless
                members.append(
                    MemberAudit(
                        name=info.filename,
                        crc32=info.CRC,
                        compress_size=info.compress_size,
                        file_size=info.file_size,
                        sha256=sha256_bytes(raw),
                        encoding="",
                        delimiter="",
                        has_header=False,
                        columns=[],
                        n_rows=0,
                        n_columns=0,
                        null_counts={},
                        empty_counts={},
                        dialect="",
                        header_duplicates=[],
                        notes=["non-csv member hashed only"],
                    )
                )

    csv_members = [m for m in members if m.columns or m.name.lower().endswith(csv_suffixes)]
    # Schema fingerprint: sorted unique header sets
    headers = []
    for m in csv_members:
        if m.columns:
            headers.append("|".join(m.columns))
    fingerprint = hashlib.sha256("\n".join(sorted(set(headers))).encode("utf-8")).hexdigest()
    return ZipAudit(
        path=str(archive),
        sha256=file_sha,
        size_bytes=archive.stat().st_size,
        n_members=n_members,
        n_csv_members=sum(1 for m in members if m.name.lower().endswith(csv_suffixes)),
        members=members,
        schema_fingerprint=fingerprint,
        errors=errors,
    )


def audit_zip_directory(directory: str | Path) -> list[ZipAudit]:
    root = Path(directory)
    archives = sorted(p for p in root.glob("*.zip") if p.is_file())
    return [audit_zip(p) for p in archives]
