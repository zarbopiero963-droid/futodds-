"""Read-only, bounded ZIP selection across verified remote binary segments."""
from bisect import bisect_right
from collections import OrderedDict
from hashlib import file_digest
import io
import os
from pathlib import Path
import tempfile
import zipfile

from .archive import _copy_verified, _member_map, safe_name, validate_entry
from .state import atomic_file, guard, require


class _VerifiedZipView(io.RawIOBase):
    def __init__(self, remote, description, temp, *, max_media, cache_bytes, read_limit):
        super().__init__()
        self.remote, self.temp = remote, Path(temp)
        validate_entry(description)
        self.length = description["size"]
        self.parts = description["segments"]
        self.offset = 0
        self.downloaded = 0
        self.verified_indices = set()
        self.cached = OrderedDict()
        self.cache_size = 0
        for limit in (max_media, cache_bytes, read_limit):
            require(type(limit) is int and limit > 0, "QUERY_BAD_LIMIT")
        self.max_media, self.cache_bytes, self.read_limit = max_media, cache_bytes, read_limit
        require(isinstance(self.parts, list) and 1 <= len(self.parts) <= 4096,
                "QUERY_BAD_SEGMENT_COUNT")
        starts, at, ids = [], 0, set()
        for i, part in enumerate(self.parts):
            validate_entry(part)
            remote_id = part.get("drive_id")
            require(type(remote_id) is str and remote_id and remote_id not in ids
                    and type(part.get("index")) is int and part["index"] == i
                    and type(part.get("offset")) is int and part["offset"] == at,
                    "QUERY_BAD_SEGMENT_CHAIN")
            require(part["size"] <= cache_bytes, "QUERY_SEGMENT_EXCEEDS_CACHE")
            ids.add(remote_id)
            starts.append(at)
            at += part["size"]
        require(at == self.length, "QUERY_SEGMENT_TOTAL_MISMATCH")
        self.starts = starts

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.offset

    def seek(self, offset, whence=os.SEEK_SET):
        if whence == os.SEEK_CUR:
            offset += self.offset
        elif whence == os.SEEK_END:
            offset += self.length
        elif whence != os.SEEK_SET:
            raise OSError("unsupported seek mode")
        if offset < 0:
            raise OSError("negative archive position")
        self.offset = offset
        return offset

    def _segment(self, idx):
        if idx in self.cached:
            self.cached.move_to_end(idx)
            return self.cached[idx][0]
        part = self.parts[idx]
        size = part["size"]
        require(self.downloaded + size <= self.max_media, "QUERY_MEDIA_BUDGET")
        while self.cached and self.cache_size + size > self.cache_bytes:
            _, (file, path, old_size) = self.cached.popitem(last=False)
            file.close()
            path.unlink()
            self.cache_size -= old_size
        guard(self.temp, size)
        path = self.temp / f"part-{idx:04d}.bin"
        self.downloaded += size
        self.remote.download(part["drive_id"], path, size)
        require(not path.is_symlink() and path.is_file(), "QUERY_BAD_LOCAL_SEGMENT")
        file = path.open("rb")
        try:
            require(os.fstat(file.fileno()).st_size == size and
                    file_digest(file, "sha256").hexdigest() == part["sha256"],
                    "QUERY_SEGMENT_SHA_MISMATCH")
            file.seek(0)
        except BaseException:
            file.close()
            raise
        self.cached[idx] = (file, path, size)
        self.cache_size += size
        self.verified_indices.add(idx)
        return file

    def read(self, size=-1):
        remaining = max(0, self.length - self.offset)
        size = remaining if size < 0 else min(size, remaining)
        require(size <= self.read_limit, "QUERY_READ_BUDGET")
        output = bytearray()
        while len(output) < size:
            idx = bisect_right(self.starts, self.offset) - 1
            rel = self.offset - self.starts[idx]
            n = min(size - len(output), self.parts[idx]["size"] - rel)
            file = self._segment(idx)
            file.seek(rel)
            data = file.read(n)
            require(len(data) == n, "QUERY_LOCAL_SEGMENT_TRUNCATED")
            output.extend(data)
            self.offset += n
        return bytes(output)

    def close(self):
        for file, _, _ in getattr(self, "cached", {}).values():
            file.close()
        if hasattr(self, "cached"):
            self.cached.clear()
        super().close()


def extract_verified_products(
    remote, description, members, names, *, scratch, output,
    max_media=384*1024**2, cache_bytes=96*1024**2, max_output=512*1024**2,
):
    """Select only Parquet products from an independently SHA-pinned manifest.

    The caller must qualify the whole description and member list from the
    sealed receipt before invoking this read-only transport. Verification
    covers accessed segment bytes and selected members, not the global ZIP.
    Outputs are published as one new private directory only after all checks.
    """
    if type(names) is not tuple or not 1 <= len(names) <= 64:
        require(False, "QUERY_BAD_SELECTION")
    if type(max_output) is not int or max_output <= 0:
        require(False, "QUERY_BAD_LIMIT")
    require(isinstance(members,list) and 1 <= len(members) <= 2048, "QUERY_BAD_MEMBER_COUNT")
    manifest = _member_map(members)
    for name in names:
        safe_name(name)
        parts = Path(name).parts
        require(parts[:2] == ("warehouse","normalized") and len(parts) >= 3
                and all(not item.startswith(".") for item in parts[2:])
                and name.endswith(".parquet") and name in manifest, "QUERY_PRODUCT_ONLY")
    require(len(set(names)) == len(names), "QUERY_BAD_SELECTION")
    output, scratch = Path(output), Path(scratch)
    require(not output.exists() and not output.is_symlink()
            and output.parent.is_dir() and not output.parent.is_symlink()
            and scratch.is_dir() and not scratch.is_symlink(), "QUERY_OUTPUT_OR_SCRATCH")
    require(os.name != "posix" or (output.parent.stat().st_uid == os.geteuid()
                                   and output.parent.stat().st_mode & 0o077 == 0),
            "QUERY_OUTPUT_PARENT_NOT_PRIVATE")
    require(sum(manifest[n]["size"] for n in names) <= max_output, "QUERY_OUTPUT_BUDGET")

    with tempfile.TemporaryDirectory(prefix="query-cache-",dir=scratch) as cache,          tempfile.TemporaryDirectory(prefix="query-out-",dir=output.parent) as temp:
        private = Path(temp)/"verified"
        private.mkdir(mode=0o700)
        with _VerifiedZipView(remote,description,cache,max_media=max_media,
                              cache_bytes=cache_bytes,read_limit=16*1024**2) as source:
            with zipfile.ZipFile(source) as archive:
                infos = archive.infolist()
                require(len(infos)==len(manifest) and {i.filename for i in infos}==set(manifest),
                        "QUERY_ZIP_MEMBER_SET")
                for name in names:
                    info = archive.getinfo(name)
                    require(not info.is_dir() and info.file_size == manifest[name]["size"], "QUERY_MEMBER_SIZE")
                    dest = private / name
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    guard(private, info.file_size)
                    with archive.open(info) as inp, atomic_file(dest) as out:
                        _copy_verified(inp, manifest[name], out)
            require(not output.exists() and not output.is_symlink(), "QUERY_OUTPUT_OR_SCRATCH")
            private.rename(output)
            return {"verified_segments":sorted(source.verified_indices),
                    "downloaded_bytes":source.downloaded,"verified_products":len(names),
                    "global_zip_sha_verified":False}


def iter_fixture_rows(path, *, event_id=None, team_id=None, league_id=None, kickoff_date=None):
    """Stream fixture identities from a previously verified fixture Parquet.

    kickoff_date is an exact ISO calendar date in UTC, not an archive label.
    IDs are typed integers. The yielded rows are private; export is separate.
    """
    from datetime import UTC, date, datetime
    import pyarrow as pa
    import pyarrow.parquet as pq

    for value in (event_id,team_id,league_id):
        require(value is None or type(value) is int and value > 0, "QUERY_BAD_FIXTURE_FILTER")
    day = date.fromisoformat(kickoff_date) if kickoff_date is not None else None
    if day is not None:
        require(day.isoformat() == kickoff_date, "QUERY_BAD_KICKOFF_DATE")
    cols = ("event_id","home_id","away_id","home_name","away_name","league_id","league_name","source_time_unix")
    table = pq.ParquetFile(path)
    schema = table.schema_arrow
    require(all(schema.names.count(col) == 1 for col in cols)
            and all(pa.types.is_integer(schema.field(col).type) for col in
                    ("event_id","home_id","away_id","league_id","source_time_unix"))
            and all(pa.types.is_string(schema.field(col).type)
                    or pa.types.is_large_string(schema.field(col).type) for col in
                    ("home_name","away_name","league_name")), "QUERY_BAD_FIXTURE_SCHEMA")
    for batch in table.iter_batches(columns=list(cols),batch_size=8192,use_threads=False):
        for row in batch.to_pylist():
            if event_id is not None and row["event_id"] != event_id:
                continue
            if team_id is not None and team_id not in (row["home_id"],row["away_id"]):
                continue
            if league_id is not None and row["league_id"] != league_id:
                continue
            if day is not None:
                seconds = row["source_time_unix"]
                if type(seconds) is not int or datetime.fromtimestamp(seconds, UTC).date() != day:
                    continue
            yield row


def iter_match_rows(path, event_id, *, columns):
    """Yield matching Arrow batches with specified columns from a verified file."""
    import pyarrow as pa
    import pyarrow.compute as pc
    import pyarrow.parquet as pq

    require(type(event_id) is int and 0 < event_id < 2**63, "QUERY_BAD_EVENT_ID")
    require(type(columns) is tuple and 1 <= len(columns) <= 64
            and all(type(n) is str and n for n in columns)
            and len(set(columns)) == len(columns), "QUERY_BAD_COLUMNS")
    table = pq.ParquetFile(path)
    requested = list(dict.fromkeys(("event_id",*columns)))
    schema = table.schema_arrow
    require(set(requested) <= set(schema.names) and pa.types.is_int64(schema.field("event_id").type),
            "QUERY_BAD_PRODUCT_SCHEMA")
    for batch in table.iter_batches(columns=requested,batch_size=8192,use_threads=False):
        select = pc.equal(batch.column(batch.schema.get_field_index("event_id")), event_id)
        subset = batch.filter(select).select(columns)
        if subset.num_rows:
            yield subset
