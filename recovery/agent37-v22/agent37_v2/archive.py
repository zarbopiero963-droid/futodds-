"""Lossless ZIP construction, ordered reconstruction and member verification."""
import hashlib
import os
import re
import zipfile
from pathlib import PurePosixPath

from .state import BLOCK, atomic_file, chunks, fingerprint, guard, matches, measure, read, require, save, canonical


def safe_name(name):
    require(isinstance(name, str) and name and "\\" not in name
            and not any(ord(char) < 32 for char in name), "UNSAFE_MEMBER")
    path = PurePosixPath(name)
    require(not path.is_absolute() and ".." not in path.parts
            and path.parts and path.as_posix() == name, "UNSAFE_MEMBER")
    return name


def validate_entry(entry):
    require(type(entry.get("size")) is int and entry["size"] > 0
            and isinstance(entry.get("sha256"), str)
            and re.fullmatch(r"[a-f0-9]{64}", entry["sha256"]), "INVALID_MANIFEST_ENTRY")


def pack(root, members, target):
    guard(root, sum(member["size"] for member in members) + BLOCK)
    with atomic_file(target) as output:
        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=3, allowZip64=True) as archive:
            for member in members:
                name = safe_name(member["name"])
                target_path = root / name
                require(matches(fingerprint(target_path), member), "LOCAL_MEMBER_CHANGED")
                archive.write(target_path, name)
    return fingerprint(target)


def verify_zip(path, members, extract=None, selected=None):
    expected = {safe_name(member["name"]): member for member in members}
    require(len(expected) == len(members), "DUPLICATE_MEMBER")
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        require(len(entries) == len(expected) and {entry.filename for entry in entries} == set(expected),
                "ZIP_MEMBER_SET_MISMATCH")
        for entry in entries:
            member = expected[entry.filename]
            require(entry.file_size == member["size"], "ZIP_MEMBER_SIZE")
            with archive.open(entry) as source:
                if extract is None or (selected is not None and not selected(entry.filename)):
                    actual = measure(source)
                else:
                    target = extract / safe_name(entry.filename)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    require(target.resolve().is_relative_to(extract.resolve()), "UNSAFE_EXTRACTION")
                    guard(extract, entry.file_size)
                    with atomic_file(target) as output:
                        for block in chunks(source):
                            output.write(block)
                    actual = fingerprint(target)
            require(matches(actual, member), "ZIP_MEMBER_HASH")


def segment_plan(path, segment_bytes):
    parts = []
    offset = 0
    with path.open("rb") as source:
        while offset < path.stat().st_size:
            size = min(segment_bytes, path.stat().st_size - offset)
            h = hashlib.sha256()
            remaining = size
            while remaining:
                block = source.read(min(BLOCK, remaining))
                require(block, "LOCAL_ARCHIVE_TRUNCATED")
                remaining -= len(block)
                h.update(block)
            parts.append({"index": len(parts), "offset": offset, "size": size, "sha256": h.hexdigest()})
            offset += size
    return parts


def materialize(path, part, target):
    guard(target.parent, part["size"])
    with path.open("rb") as source, atomic_file(target) as output:
        source.seek(part["offset"])
        remaining = part["size"]
        while remaining:
            block = source.read(min(BLOCK, remaining))
            require(block, "LOCAL_ARCHIVE_TRUNCATED")
            output.write(block)
            remaining -= len(block)
    require(matches(fingerprint(target), part), "LOCAL_SEGMENT_CHANGED")


def reconstruct(remote, description, target, scratch, progress=lambda count: None):
    """Reuse a verified prefix after a crash. Each prefix slice is hashed again."""
    validate_entry(description)
    seen, offset = set(), 0
    parts = description["segments"]
    require(isinstance(parts, list) and parts, "MISSING_SEGMENTS")
    for number, part in enumerate(parts):
        validate_entry(part)
        remote_id = part["drive_id"]
        require(remote_id and remote_id not in seen and part["index"] == number
                and part["offset"] == offset, "SEGMENT_ORDER_OR_DUPLICATE")
        seen.add(remote_id)
        offset += part["size"]
    require(offset == description["size"], "SEGMENT_TOTAL_MISMATCH")
    require(not target.is_symlink() and not scratch.is_symlink(), "SYMLINK_RESTORE")
    binding = target.with_name(target.name + ".identity.json")
    identity = {"archive_description_sha256": hashlib.sha256(canonical(description)).hexdigest()}
    if binding.exists():
        require(read(binding) == identity, "RESTORE_DESCRIPTION_CHANGED")
    else:
        require(not target.exists(), "UNBOUND_RESTORE_EXISTS")
        save(binding, identity)
    target.touch(mode=0o600, exist_ok=True)
    with target.open("r+b") as output:
        for index, part in enumerate(parts, 1):
            offset, size = part["offset"], part["size"]
            output.seek(offset)
            digest = hashlib.sha256()
            remaining = size
            while remaining and (block := output.read(min(BLOCK, remaining))):
                digest.update(block)
                remaining -= len(block)
            if remaining or digest.hexdigest() != part["sha256"]:
                output.seek(offset)
                output.truncate()
                guard(target.parent, 2 * size)
                remote.download(part["drive_id"], scratch, size)
                require(matches(fingerprint(scratch), part), "DRIVE_SEGMENT_MISMATCH")
                with scratch.open("rb") as source:
                    for block in chunks(source):
                        output.write(block)
                output.flush()
                os.fsync(output.fileno())
            progress(index)
    require(matches(fingerprint(target), description), "RESTORED_ARCHIVE_MISMATCH")


def verify_in_place(remote, description, target, scratch, completed, progress):
    """Reconstruct over the original ZIP using only authenticated identical slices."""
    validate_entry(description)
    seen, offset = set(), 0
    parts = description["segments"]
    require(parts and type(completed) is int and 0 <= completed <= len(parts), "SEGMENT_PLAN_INVALID")
    require(matches(fingerprint(target), description), "PACKED_ARCHIVE_CHANGED")
    for number, part in enumerate(parts):
        validate_entry(part)
        require(part["index"] == number and part["offset"] == offset and part["drive_id"]
                and part["drive_id"] not in seen, "SEGMENT_ORDER_OR_DUPLICATE")
        seen.add(part["drive_id"])
        offset += part["size"]
    require(offset == description["size"], "SEGMENT_TOTAL_MISMATCH")
    with target.open("r+b") as output:
        for index, part in enumerate(parts, 1):
            if index <= completed:
                continue
            guard(target.parent, 2 * part["size"])
            remote.download(part["drive_id"], scratch, part["size"])
            require(matches(fingerprint(scratch), part), "DRIVE_SEGMENT_MISMATCH")
            output.seek(part["offset"])
            with scratch.open("rb") as source:
                for block in chunks(source):
                    output.write(block)
            output.flush()
            os.fsync(output.fileno())
            progress(index)
    require(matches(fingerprint(target), description), "RESTORED_ARCHIVE_MISMATCH")
