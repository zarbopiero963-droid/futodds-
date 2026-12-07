"""Isolated Agent37 worker. V1 state remains available for reconciliation."""
import argparse
import hashlib
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

from . import archive, science
from .state import (Journal, Stop, budget, canonical, chunks, fingerprint, guard, lock,
                    matches, read, require, save, sync_dir)
from .transport import identifier
from .native import create_remote
from .drive_v3_upload import DriveV3Uploads

VERSION = "futodds-agent37/v2"
LADDER = (1_000_000, 5_000_000, 10_000_000, 15_000_000, 20_000_000)


def signature(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def init_dir(path):
    require(not path.is_symlink(), "SYMLINK_WORKSPACE")
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    return path


def prepare_normalization_workspace(payload, evidence, source_name):
    """Quarantine derivative output while retaining the durable shard ledger.

    Ingest validates every preserved shard against the source, schema and
    implementation before reuse. This preparation never interprets a shard as
    evidence of completed normalization and never moves the ledger in transit.
    """
    warehouse = init_dir(payload / "warehouse")
    resume = warehouse / ".resume"
    require(not resume.is_symlink(), "SYMLINK_NORMALIZATION_RESUME")
    if resume.exists():
        require(resume.is_dir(), "INVALID_NORMALIZATION_RESUME")
        require(all(p.name == source_name and not p.is_symlink() and p.is_dir()
                    for p in resume.iterdir()), "INVALID_NORMALIZATION_RESUME")
    old_products = [item for item in warehouse.iterdir() if item.name != ".resume"]
    if old_products:
        quarantine = init_dir(evidence / f"incomplete-warehouse-{time.time_ns()}")
        for item in old_products:
            item.rename(quarantine / item.name)
        sync_dir(quarantine)
        sync_dir(warehouse)
        sync_dir(evidence)
    checkpoints = payload / "local_checkpoints"
    if checkpoints.is_symlink() or checkpoints.exists():
        checkpoints.rename(evidence / f"incomplete-local_checkpoints-{time.time_ns()}")
        sync_dir(payload)
        sync_dir(evidence)


def stable_tree(root):
    for directory, _, filenames in os.walk(root, topdown=False):
        for name in filenames:
            with (Path(directory) / name).open("rb") as stream:
                os.fsync(stream.fileno())
        sync_dir(Path(directory))


def sha1_file(path):
    digest = hashlib.sha1()
    with path.open("rb") as stream:
        for block in chunks(stream):
            digest.update(block)
    return digest.hexdigest()


def publish(remote, journal, path, entry, name):
    """Write intent before mutation. An unresolved Drive write blocks duplicates."""
    objects = journal.data["objects"]
    state = objects.setdefault(name, {})
    if isinstance(remote,DriveV3Uploads):
        checkpoint=journal.path.parent / f"native-upload-{signature(name)}.json"
        intent={"name":name,"folder":remote.folder,"size":entry["size"],"sha256":entry["sha256"]}
        if state.get("drive_id"):
            require(state.get("native_intent")==intent and remote._confirmed(intent,state["drive_id"]),
                    "DRIVE_UPLOAD_REUSE_NOT_VERIFIED")
            return state["drive_id"]
        drive_id=remote.upload(path,name,entry,checkpoint)
        state.update(drive_id=drive_id,location_confirmed=True,native_intent=intent)
        journal.record("NATIVE_DRIVE_TRANSFER",object=name)
        return drive_id
    if not state.get("box_id"):
        digest = sha1_file(path)
        state["box_id"] = remote.stage(path, name, entry["size"], digest)
        state.update(box_size=entry["size"], box_sha1=digest)
        journal.record("BOX_UPLOAD", object=name)
    if not state.get("drive_id"):
        candidates = remote.find_drive(name)
        require(len(candidates) <= 1, "DUPLICATE_DRIVE_OBJECTS")
        if candidates:
            state.update(drive_id=candidates[0], location_confirmed=True)
        else:
            if state.get("intent"):
                raise Stop("DRIVE_WRITE_UNRESOLVED", True)
            url = remote.signed_url(state["box_id"])
            state["intent"] = True
            journal.record("DRIVE_INTENT", object=name)
            state["drive_id"] = remote.transfer(url, name)
        journal.record("DRIVE_TRANSFER", object=name)
    if not state.get("location_confirmed"):
        candidates = remote.find_drive(name)
        if not candidates:
            raise Stop("DRIVE_OBJECT_NOT_YET_VISIBLE", True)
        require(candidates == [state["drive_id"]], "DRIVE_LOCATION_OR_DUPLICATE")
        state["location_confirmed"] = True
        journal.record("DRIVE_LOCATION_CONFIRMED", object=name)
    return state["drive_id"]


def source_entry(item):
    entry = {"name": archive.safe_name(item["name"]), "size": item["size"],
             "sha256": item["expected_sha256"], "drive_id": identifier(item["file_id"])}
    require(re.fullmatch(r"\d{4}-\d{2}-\d{2}\.parquet", entry["name"]), "INVALID_SOURCE_NAME")
    from datetime import date
    try:
        date.fromisoformat(entry["name"].removesuffix(".parquet"))
    except ValueError:
        require(False,"INVALID_SOURCE_DATE")
    archive.validate_entry(entry)
    return entry


def read_sources(path):
    files = read(Path(path))["files"]
    sources = [source_entry(item) for item in files]
    require(sources and len({s["drive_id"] for s in sources}) == len(sources)
            and [s["name"] for s in sources] == sorted({s["name"] for s in sources}),
            "INVALID_CHRONOLOGICAL_SELECTION")
    return sources


def inventory(config):
    path = Path(config["inventory"])
    require(fingerprint(path)["sha256"] == config["inventory_sha256"], "INVENTORY_HASH_MISMATCH")
    sources = read_sources(path)
    require(len(sources) == 437, "AUTHORITATIVE_INVENTORY_NOT_437")
    return sources


def predecessor(sources, source):
    require(source in sources, "SOURCE_OUTSIDE_AUTHORITATIVE_INVENTORY")
    index = sources.index(source)
    return sources[index - 1] if index else None


def selection(config, originals):
    sources = read_sources(config["selection"])
    expected = predecessor(originals, sources[0])
    start = originals.index(sources[0])
    require(originals[start:start + len(sources)] == sources, "NONCONTIGUOUS_SELECTION")
    return sources, expected


def verify_manifest(manifest):
    require(manifest.get("schema") == VERSION, "MANIFEST_SCHEMA")
    require(all(manifest.get("integrity", {}).get(gate) is True for gate in
                ("DRIVE_RESTORE_PASS", "ZIP_MEMBERS_SHA256_PASS", "ORIGINAL_SHA256_PASS")),
            "MANIFEST_INTEGRITY_GATES_MISSING")
    source = manifest["source"]
    archive.validate_entry(source)
    entries = manifest["members"]
    require(len({archive.safe_name(e["name"]) for e in entries}) == len(entries), "DUPLICATE_MEMBER")
    for entry in entries:
        archive.validate_entry(entry)
    originals = [entry for entry in entries if entry["name"] == source["name"]]
    require(len(originals) == 1 and matches(originals[0], source), "MANIFEST_SOURCE_MISMATCH")
    science.check(manifest["gates"])


def restore_contents(remote, manifest, directory, extract=False, on_segment=lambda _: None, selected=None):
    init_dir(directory)
    target = directory / "restored.zip"
    archive.reconstruct(remote, manifest["archive"], target, directory / "segment.download", on_segment)
    archive.verify_zip(target, manifest["members"], init_dir(directory / "contents") if extract else None, selected)
    names = {member["name"] for member in manifest["members"]}
    for index, artifact in enumerate(manifest.get("detached", [])):
        name = archive.safe_name(artifact["name"])
        require(name not in names, "DUPLICATE_ARTIFACT")
        names.add(name)
        if extract and (selected is None or selected(name)):
            base = directory / "contents"
            output = base / name
            require(output.resolve().is_relative_to(base.resolve()), "UNSAFE_EXTRACTION")
            init_dir(output.parent)
        else:
            output = directory / f"detached-{index}.restore"
        archive.reconstruct(remote, artifact, output, directory / "segment.download")
        if selected is not None and not selected(name):
            output.unlink()
            output.with_name(output.name + ".identity.json").unlink()


def restore(remote, manifest, directory, extract=False, on_segment=lambda _: None):
    verify_manifest(manifest)
    restore_contents(remote, manifest, directory, extract, on_segment)


def prior_from_manifest(remote, reference, directory, expected_predecessor):
    require(reference and expected_predecessor, "MISSING_PREDECESSOR_EVIDENCE")
    if type(reference) is dict and reference.get("kind") == "DW2_DIRECTORY":
        from .legacy_directory import restore_predecessor_directory
        return restore_predecessor_directory(remote, reference, directory, expected_predecessor)
    init_dir(directory)
    path = directory / "manifest.json"
    if not path.is_file() or not matches(fingerprint(path), reference):
        remote.download(reference["drive_id"], path, reference["size"])
    require(matches(fingerprint(path), reference), "PREDECESSOR_MANIFEST_HASH")
    manifest = read(path)
    require(manifest["source"] == expected_predecessor, "PREDECESSOR_IDENTITY")
    verify_manifest(manifest)

    def selected(name):
        return name == expected_predecessor["name"] or name.startswith("warehouse/normalized/match_snapshots__")

    contents = directory / "contents"
    extracted = [entry for entry in [*manifest["members"], *manifest.get("detached", [])] if selected(entry["name"])]
    require(len(extracted) > 1, "PREDECESSOR_MATCH_SNAPSHOTS_MISSING")
    seal = directory / "predecessor-ready.json"
    identity = {"archive_sha256": manifest["archive"]["sha256"], "manifest": reference}
    if not seal.is_file():
        restore_contents(remote, manifest, directory, extract=True, selected=selected)
        save(seal, identity)
    require(read(seal) == identity, "PREDECESSOR_SEAL_CHANGED")
    for entry in extracted:
        product = contents / archive.safe_name(entry["name"])
        require(product.is_file() and matches(fingerprint(product), entry), "PREDECESSOR_CACHE_MISMATCH")
    for name in ("restored.zip", "restored.zip.identity.json", "segment.download"):
        (directory / name).unlink(missing_ok=True)
    sync_dir(directory)
    return contents / manifest["source"]["name"], contents / "warehouse" / "normalized"


def run_science(action, source, root, extra=None):
    """Run heavy MASTER routines in a child that can be stopped under pressure."""
    config = root / "science-input.json"
    result = root / "science-output.json"
    save(config, {"action": action, "source": str(source), "extra": extra or {}})
    result.unlink(missing_ok=True)
    environment = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1",
                       ARROW_DEFAULT_MEMORY_POOL="system", MALLOC_ARENA_MAX="2",
                       FUTODDS_V2_SPILL=str(root.parent / "duck-spill"),
                       FUTODDS_V2_SCIENCE_PARENT=str(os.getpid()))
    proc = subprocess.Popen([sys.executable, "-m", "agent37_v2.worker", "science", str(root)],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
                            env=environment)
    try:
        while proc.poll() is None:
            guard(root)
            if stopped:
                raise Stop("STOP_REQUESTED")
            time.sleep(.2)
        require(proc.returncode == 0, "SCIENCE_CHILD_EXIT_" + str(proc.returncode))
        evidence = read(result)
        if error := evidence.get("__error__"):
            raise Stop("SCIENCE_" + error)
        return evidence
    finally:
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()


def science_child(root):
    import ctypes
    import resource
    parent = int(os.environ["FUTODDS_V2_SCIENCE_PARENT"])
    libc = ctypes.CDLL(None, use_errno=True)
    require(libc.prctl(1, signal.SIGKILL, 0, 0, 0) == 0 and os.getppid() == parent,
            "SCIENCE_PARENT_GONE")
    # Inherited ceiling for the audit subprocess too. cgroup guards cover aggregate use.
    resource.setrlimit(resource.RLIMIT_AS, (3 * 1024**3, 3 * 1024**3))
    request = read(root / "science-input.json")
    source = Path(request["source"])
    action = {"normalize": science.normalize, "certify": science.certify}[request["action"]]
    try:
        save(root / "science-output.json", action(source, root, **request["extra"]))
    except (Exception, SystemExit) as exc:
        save(root / "science-output.json", {"__error__": exc.code if isinstance(exc, Stop) else type(exc).__name__})


def segment_target(generation, part):
    return f"futodds-v2-{generation}-{part['index']:06d}-{part['sha256'][:16]}.bin"


def admit_native_day(remote, data, generation):
    """Count all segments not yet confirmed, plus a reserve for the manifest."""
    plan = data["plan"]
    require(type(plan) is list and bool(plan) and
            all(type(part.get("size")) is int and part["size"] > 0 for part in plan)
            and sum(part["size"] for part in plan) == data["archive"]["size"],
            "DRIVE_QUOTA_BAD_PLAN")
    targets = [segment_target(generation, part) for part in plan]
    require(len(set(targets)) == len(targets), "DRIVE_QUOTA_BAD_PLAN")
    remaining = 0
    for part, name in zip(plan, targets):
        state = data["objects"].get(name, {})
        if state.get("drive_id"):
            intent = {"name": name, "folder": remote.folder,
                      "size": part["size"], "sha256": part["sha256"]}
            require(state.get("native_intent") == intent
                    and remote._confirmed(intent, state["drive_id"]),
                    "DRIVE_UPLOAD_REUSE_NOT_VERIFIED")
        else:
            remaining += part["size"]
    return remote.require_storage(remaining)


def _private_split_dir(path):
    require(path.is_absolute() and path == path.resolve() and path.is_dir()
            and not path.is_symlink() and (os.name != "posix" or
                (path.stat().st_uid == os.geteuid() and path.stat().st_mode & 0o077 == 0)),
            "WORKER_SPLIT_PRIVATE_ROOT")


_REBUILDABLE_KEYS = {"original", "members", "normalization", "gates", "archive", "plan"}
_REBUILDABLE_PHASES = {
    "DOWNLOAD_ORIGINAL", "VERIFY_ORIGINAL", "NORMALIZATION", "SCIENTIFIC_GATE_RESULTS",
    "SCIENTIFIC_GATES_PASS", "COMPRESSION", "SEGMENTATION", "SPLIT_SCRATCH_REBUILD",
}


def _rebuild_before_publication(directory, journal):
    """Discard only checkpointed local computations, never a remote upload intent."""
    data=journal.data
    require(set(data) <= {"identity","events","objects"} | _REBUILDABLE_KEYS
            and type(data.get("events")) is list
            and all(type(e) is dict and e.get("phase") in _REBUILDABLE_PHASES
                    for e in data["events"])
            and data.get("objects")=={}
            and not any(directory.glob("native-upload-*.json"))
            and not os.path.lexists(directory/"receipt.json")
            and not os.path.lexists(directory.parent/"append-intent.json"),
            "WORKER_SPLIT_SCRATCH_LOST")
    for key in _REBUILDABLE_KEYS:
        data.pop(key,None)
    journal.record("SPLIT_SCRATCH_REBUILD")


def _bind_scratch(directory, work, context, journal, rebuild=None):
    # Rebuild only when the durable journal proves all recorded work was local.
    # Never create a replacement generation once publication may have begun.
    _private_split_dir(directory)
    _private_split_dir(work.parent)
    require(not (directory == work or directory in work.parents or work in directory.parents)
            and directory.stat().st_dev != work.parent.stat().st_dev, "WORKER_SPLIT_LAYOUT")
    marker = work / "worker-scratch.json"
    if work.exists() or work.is_symlink():
        _private_split_dir(work)
    if journal.get("receipt") is not None and not work.exists():
        return
    binding = {"checkpoint_dir": str(directory), "identity": signature(context)}
    require(not marker.is_symlink(), "WORKER_SPLIT_MARKER")
    if marker.is_file():
        require(read(marker) == binding, "WORKER_SPLIT_REBIND")
        return
    require(not marker.exists() and (not work.exists() or not any(work.iterdir())),
            "WORKER_SPLIT_NOT_EMPTY")
    if journal.get("events") or any(key in journal for key in _REBUILDABLE_KEYS) or journal.get("objects"):
        require(rebuild is not None, "WORKER_SPLIT_SCRATCH_LOST")
        rebuild()
    elif rebuild is not None:
        # Even a newly created journal must not ignore a surviving upload intent.
        require(not any(directory.glob("native-upload-*.json"))
                and not os.path.lexists(directory/"receipt.json")
                and not os.path.lexists(directory.parent/"append-intent.json"),
                "WORKER_SPLIT_SCRATCH_LOST")
    init_dir(work)
    require(not any(work.iterdir()), "WORKER_SPLIT_NOT_EMPTY")
    save(marker,binding)


def process(remote, directory, source, segment_bytes, previous=None, first=False, expected_previous=None,
            *, scratch_directory=None, before_remote_publication=lambda:None):
    init_dir(directory)
    context = {"schema": VERSION, "folder": remote.folder, "source": source, "first": first,
               "previous": previous, "expected_previous": expected_previous}
    work = directory if scratch_directory is None else Path(scratch_directory)
    if scratch_directory is not None:
        context["scratch_layout"] = signature({"path":str(work)})
    journal = Journal(directory / "checkpoint.json", context)
    data = journal.data
    if scratch_directory is not None:
        rebuild=(lambda: _rebuild_before_publication(directory,journal)) if isinstance(remote,DriveV3Uploads) else None
        _bind_scratch(directory, work, context, data, rebuild=rebuild)
    local = work / "payload" / source["name"]
    packed = work / "production.zip"
    scratch = work / "segment.upload"
    evidence = init_dir(directory / "evidence")
    receipt = directory / "receipt.json"
    if "receipt" in data:
        require(read(receipt) == data["receipt"], "RECEIPT_CHANGED")
        cleanup(work, journal)
        purge_certified(remote, journal, evidence)
        return data["receipt"]

    payload = init_dir(work / "payload")
    if "original" not in data:
        if not local.exists() or not matches(fingerprint(local), source):
            guard(work, source["size"])
            remote.download(source["drive_id"], local, source["size"])
        journal.record("DOWNLOAD_ORIGINAL")
    require(matches(fingerprint(local), source), "ORIGINAL_SHA256_OR_SIZE")
    if "original" not in data:
        data["original"] = source
        journal.record("VERIFY_ORIGINAL")

    if "members" not in data:
        quarantine = evidence if work == directory else init_dir(work / "scratch-evidence")
        prepare_normalization_workspace(payload, quarantine, source["name"])
        normalize = run_science("normalize", local, payload)
        stable_tree(payload)
        (payload / "science-input.json").unlink(missing_ok=True)
        (payload / "science-output.json").unlink(missing_ok=True)
        members = []
        paths = [local]
        for subtree in ("warehouse/normalized", "warehouse/manifest", "warehouse/data_quality", "local_checkpoints"):
            paths.extend((payload / subtree).rglob("*"))
        for path in sorted(paths):
            require(not path.is_symlink(), "SYMLINK_PRODUCT")
            if path.is_file():
                members.append({"name": path.relative_to(payload).as_posix(), **fingerprint(path)})
        data.update(members=members, normalization=normalize)
        journal.record("NORMALIZATION")
    for member in data["members"]:
        require(matches(fingerprint(payload / member["name"]), member), "PRODUCT_CHANGED_ON_RESUME")

    if "gates" not in data:
        extra = {"first": first}
        if not first:
            prior, norm = prior_from_manifest(remote, previous, work / "predecessor", expected_previous)
            extra.update(previous_source=str(prior), previous_norm=str(norm))
        gates = run_science("certify", local, payload, extra)
        save(evidence / "gates.json", gates)
        journal.record("SCIENTIFIC_GATE_RESULTS")
        science.check(gates)
        data["gates"] = gates
        journal.record("SCIENTIFIC_GATES_PASS")
    science.check(data["gates"])
    if "archive" not in data:
        data["archive"] = archive.pack(payload, data["members"], packed)
        journal.record("COMPRESSION")
    require(matches(fingerprint(packed), data["archive"]), "PACKED_ARCHIVE_CHANGED")
    if "plan" not in data:
        data["plan"] = archive.segment_plan(packed, segment_bytes)
        journal.record("SEGMENTATION", bytes_per_segment=segment_bytes)
    require(all(part["size"] <= segment_bytes for part in data["plan"]), "RESUME_PLAN_EXCEEDS_NATIVE_PROFILE")
    generation = signature({"identity": context, "archive": data["archive"], "segments": data["plan"]})[:28]
    before_remote_publication()
    if isinstance(remote, DriveV3Uploads):
        admit_native_day(remote, data, generation)
        if scratch_directory is not None and not any(
                event.get("phase")=="SPLIT_PUBLISH_BEGIN" for event in data["events"]):
            journal.record("SPLIT_PUBLISH_BEGIN")
    segments = []
    for part in data["plan"]:
        if stopped:
            raise Stop("STOP_REQUESTED")
        name = segment_target(generation, part)
        if not data["objects"].get(name, {}).get("drive_id"):
            archive.materialize(packed, part, scratch)
        before_remote_publication()
        drive_id = publish(remote, journal, scratch, part, name)
        segment={**part,"drive_id":drive_id,"name":name}
        if "box_id" in data["objects"][name]:
            segment["box_id"]=data["objects"][name]["box_id"]
        segments.append(segment)
    manifest = {"schema": VERSION, "source": source, "gates": data["gates"], "members": data["members"],
                "archive": {**data["archive"], "segments": segments}, "previous": previous,
                "destination": remote.folder, "normalization": data["normalization"]}
    def progress(count):
        data.update(read_back=count, inplace_read_back=count)
        journal.record("SEGMENT_READBACK", count=count)
        if stopped:
            raise Stop("STOP_REQUESTED")
    archive.verify_in_place(remote, manifest["archive"], packed, scratch,
                            data.get("inplace_read_back", 0), progress)
    archive.verify_zip(packed, data["members"])
    manifest["integrity"] = {"DRIVE_RESTORE_PASS": True, "ZIP_MEMBERS_SHA256_PASS": True,
                             "ORIGINAL_SHA256_PASS": True}
    journal.record("RECONSTRUCTION_AND_MEMBERS")
    local_manifest = evidence / "manifest.json"
    save(local_manifest, manifest)
    raw = fingerprint(local_manifest)
    before_remote_publication()
    manifest_id = publish(remote, journal, local_manifest, raw,
                          f"futodds-v2-{generation}-{raw['sha256'][:16]}.manifest.json")
    manifest_readback = evidence / "manifest.readback.json"
    if data.get("manifest_readback_id") != manifest_id or not manifest_readback.is_file():
        remote.download(manifest_id, manifest_readback, raw["size"])
    require(matches(fingerprint(manifest_readback), raw), "MANIFEST_READBACK_MISMATCH")
    data["manifest_readback_id"] = manifest_id
    journal.record("REMOTE_MANIFEST_READBACK", drive_id=manifest_id)

    final = {"status": "VERIFIED", "source": source, "manifest": {**raw, "drive_id": manifest_id},
             "integrity": {**manifest["integrity"], "MANIFEST_READBACK_PASS": True},
             "certified_at": time.time()}
    save(receipt, final)
    data["receipt"] = final
    journal.record("FINAL_RECEIPT")
    cleanup(work, journal)
    purge_certified(remote, journal, evidence)
    return final


def purge_certified(remote, journal, evidence, staged_manifest_only=False):
    """Allow purge only for objects tied to this committed, reread manifest."""
    if not getattr(remote, "config", {}).get("box_cleanup_enabled"):
        return
    receipt = journal.data["receipt"]
    raw = evidence / "manifest.readback.json"
    require(receipt["integrity"].get("MANIFEST_READBACK_PASS") is True
            and matches(fingerprint(raw), receipt["manifest"]), "BOX_CLEANUP_EVIDENCE_MISMATCH")
    manifest = read(raw)
    verify_manifest(manifest)
    expected = {}
    if not staged_manifest_only:
        expected = {part["name"]: part["drive_id"] for part in manifest["archive"]["segments"]}
    manifest_names = [name for name, obj in journal.data["objects"].items()
                      if name.endswith(".manifest.json") and obj.get("drive_id") == receipt["manifest"]["drive_id"]]
    require(len(manifest_names) == 1, "BOX_CLEANUP_MANIFEST_AMBIGUOUS")
    expected[manifest_names[0]] = receipt["manifest"]["drive_id"]
    for name, drive_id in expected.items():
        state = journal.data["objects"].get(name, {})
        if state.get("box_purged") or not state.get("box_sha1"):
            continue
        require(state.get("drive_id") == drive_id and state.get("location_confirmed") is True,
                "BOX_CLEANUP_OBJECT_MISMATCH")
        state["box_purge_intent"] = True
        journal.record("BOX_PURGE_INTENT", object=name)
        try:
            remote.purge_staging(state["box_id"], name, state["box_size"], state["box_sha1"])
        except Stop as exc:
            journal.record("BOX_PURGE_PENDING", object=name, code=exc.code)
            raise
        state["box_purged"] = True
        journal.record("BOX_PURGED", object=name)


def cleanup(directory, journal):
    if journal.data.get("cleaned"):
        return
    for name in ("payload", "restore", "predecessor", "duck-spill", "scratch-evidence"):
        path = directory / name
        if path.exists():
            shutil.rmtree(path)
    for name in ("production.zip", "segment.upload"):
        (directory / name).unlink(missing_ok=True)
    journal.data["cleaned"] = True
    journal.record("CLEANUP")


def create_probe(path, size, seed):
    from .state import atomic_file
    with atomic_file(path) as output:
        for block in range(0, size, 1_000_000):
            output.write(hashlib.shake_256(f"{seed}:{size}:{block}".encode()).digest(min(1_000_000, size - block)))


def profile_identity(config):
    if config.get("transport")=="drive-v3":
        return {"transport":"drive-v3","drive_folder":config.get("drive_folder")}
    return {"transport": "agent37-managed-v2.2", "drive_folder": config.get("drive_folder"),
            "box_folder": config.get("box_folder"), "legacy_module_dir": config.get("legacy_module_dir")}


def probe(remote, run_root):
    root = init_dir(run_root / ("probe-native-v22" if hasattr(remote, "mcp_type") else "probe"))
    identity = profile_identity(remote.config)
    journal = Journal(root / "checkpoint.json", identity)
    passed = journal.data.setdefault("passed", [])
    for size in LADDER:
        if size == journal.data.get("rejected_size"):
            break
        if size in passed:
            continue
        path = root / "probe.bin"
        create_probe(path, size, signature(identity))
        entry = fingerprint(path)
        name = f"futodds-probe-{signature(identity)[:20]}-{size}-{entry['sha256'][:16]}.bin"
        try:
            identifier_value = publish(remote, journal, path, entry, name)
            destination = root / "readback.bin"
            remote.download(identifier_value, destination, size)
            require(matches(fingerprint(destination), entry), "PROBE_READBACK_MISMATCH")
        except Stop as exc:
            journal.record("PROBE_ERROR", size=size, code=exc.code)
            if exc.code in {"CONNECTOR_SIZE_LIMIT", "MCP_SIZE_LIMIT"} and passed:
                journal.data["rejected_size"] = size
                journal.record("PROBE_UPPER_BOUND", rejected_size=size)
                break
            raise
        passed.append(size)
        journal.record("PROBE_READBACK", size=size)
    require(passed, "NO_VERIFIED_SEGMENT_SIZE")
    save(run_root / "segment-profile.json", {"identity": identity, "passed": passed})


stopped = False


def stop_handler(_signum, _frame):
    global stopped
    stopped = True


def command(mode, root, config):
    if config.get("transport")=="drive-v3":
        return command_drive_v3(mode,root,config)
    run_root = init_dir(root / "v2-data")
    if mode == "restore":
        reference = read(Path(config["restore_reference"]))
        archive.validate_entry(reference)
        destination = init_dir(run_root / "standalone-restore")
        remote = create_remote(root, config)
        try:
            remote.download(reference["drive_id"], destination / "manifest.json", reference["size"])
            require(matches(fingerprint(destination / "manifest.json"), reference), "MANIFEST_HASH_MISMATCH")
            restore(remote, read(destination / "manifest.json"), destination, extract=True)
        finally:
            remote.close()
        return
    if mode in {"discover-inventory", "discover-predecessor"}:
        from .discovery import recover_inventory, recover_predecessor
        require(config.get("discovery_reviewed") is True, "DISCOVERY_COST_UNREVIEWED")
        remote = create_remote(root, config)
        try:
            if mode == "discover-inventory":
                recover_inventory(remote, run_root / "inventory-candidate.json", config.get("originals_folder"))
            else:
                recover_predecessor(remote, run_root, config)
        finally:
            remote.close()
        return
    canary = mode in {"probe", "recertify", "canary"}
    if canary:
        authorization = read(root / "FUTODDS_V2_CANARY_AUTHORIZED.json")
        require(authorization.get("drive_folder") == config.get("drive_folder")
                and authorization.get("box_folder") == config.get("box_folder"),
                "CANARY_DESTINATION_NOT_AUTHORIZED")
    else:
        require(not (root / "FUTODDS_V2_SUSPENDED").exists(), "BATCH_SUSPENDED")
    budget(root / "call_counter.json")
    remote = create_remote(root, config)
    try:
        if mode == "recertify":
            from .legacy import recertify
            recertify(remote, run_root, config)
            return
        if mode == "probe":
            diagnostic = read(root / "V2_2_MCP_DIAGNOSTIC.json")
            require(diagnostic.get("status") == "RECONCILED"
                    and diagnostic.get("drive_folder") == remote.folder
                    and diagnostic.get("box_folder") == remote.box_folder,
                    "MCP_DIAGNOSTIC_NOT_RECONCILED")
            probe(remote, run_root)
            return
        profile = read(run_root / "segment-profile.json")
        identity = profile_identity(config)
        require(profile["identity"] == identity and profile["passed"]
                and list(LADDER[:len(profile["passed"])]) == profile["passed"], "UNVERIFIED_SEGMENT_PROFILE")
        prior = config.get("predecessor_manifest")
        originals = inventory(config)
        files, expected = selection(config, originals)
        require(bool(prior) == bool(expected), "PREDECESSOR_CONFIGURATION_REQUIRED")
        if mode == "canary":
            allowed = (["2025-10-05.parquet"],
                       [f"2025-10-{day:02d}.parquet" for day in (6, 7, 8)])
            require([item["name"] for item in files] in allowed, "CANARY_OUTSIDE_MANDATE")
        legacy = read(root / "pilot_state.json").get("files", {})
        for source in files:
            require(not stopped and (canary or not (root / "FUTODDS_V2_SUSPENDED").exists()), "STOP_REQUESTED")
            if legacy.get(source["drive_id"], {}).get("status") in {"VERIFIED", "ALREADY_VERIFIED"}:
                receipt = run_root / "recertified" / (source["drive_id"] + ".json")
                require(receipt.is_file(), "LEGACY_RECERTIFICATION_REQUIRED")
                final = read(receipt)
                require(final.get("source") == source and final.get("status") == "VERIFIED",
                        "LEGACY_RECEIPT_IDENTITY")
            else:
                directory = run_root / ("job-" + source["drive_id"])
                final = process(remote, directory, source, max(profile["passed"]), prior,
                                expected is None, expected)
            prior = final["manifest"]
            expected = source
    finally:
        remote.close()



def command_drive_v3(mode, root, config):
    """Native path remains QA-only, explicit and independent from staging services."""
    from .drive_v3_oauth import GoogleOAuth

    require(mode in {"probe","canary","restore","discover-inventory"},"NATIVE_MODE_NOT_AUTHORIZED")
    require("box_folder" not in config and "legacy_module_dir" not in config
            and not config.get("box_cleanup_enabled"),"NATIVE_STAGING_CONFIG_REFUSED")
    run_root=init_dir(root/"native-v3-data")
    folder=identifier(config.get("drive_folder"))
    allowed=[identifier(config.get("originals_folder"))]
    if value:=config.get("predecessor_read_folder"):
        allowed.append(identifier(value))
    if mode in {"probe","canary"}:
        qa=read(root/"FUTODDS_NATIVE_QA_AUTHORIZED.json")
        require(qa=={"drive_folder":folder,"scope":"QA_ONLY"},
                "NATIVE_QA_DESTINATION_NOT_AUTHORIZED")
    if mode=="canary":
        prior=config.get("predecessor_manifest")
        originals=inventory(config)
        files,expected=selection(config,originals)
        require([i["name"] for i in files]==["2025-09-29.parquet","2025-09-30.parquet","2025-10-01.parquet"]
                and expected and expected["name"]=="2025-09-28.parquet"
                and isinstance(prior,dict) and prior.get("kind")=="DW2_DIRECTORY"
                and prior.get("folder") in allowed,"NATIVE_CANARY_SEQUENCE_NOT_AUTHORIZED")
        profile=read(run_root/"segment-profile.json")
        require(profile["identity"]==profile_identity(config) and profile["passed"]
                and list(LADDER[:len(profile["passed"])])==profile["passed"],"UNVERIFIED_SEGMENT_PROFILE")
    grant=config.get("drive_oauth_file")
    require(type(grant) is str and Path(grant).is_absolute(),"NATIVE_OAUTH_FILE_REQUIRED")
    auth=GoogleOAuth(grant)
    try:
        if mode in {"restore","discover-inventory"}:
            from .drive_v3 import DriveV3Reads
            remote=DriveV3Reads(auth,folders=[*allowed,folder])
        else:
            remote=DriveV3Uploads(auth,folders=allowed,write_folder=folder)
            remote.config={"transport":"drive-v3","drive_folder":folder}
        try:
            if mode=="discover-inventory":
                from .discovery import recover_inventory
                recover_inventory(remote,run_root/"inventory-candidate.json",allowed[0])
            elif mode=="restore":
                restore_ref=read(Path(config["restore_reference"]))
                archive.validate_entry(restore_ref)
                target=init_dir(run_root/"standalone-restore")
                remote.download(restore_ref["drive_id"],target/"manifest.json",restore_ref["size"])
                require(matches(fingerprint(target/"manifest.json"),restore_ref),"MANIFEST_HASH_MISMATCH")
                restore(remote,read(target/"manifest.json"),target,extract=True)
            elif mode=="probe":
                probe(remote,run_root)
            else:
                for source in files:
                    require(not stopped,"STOP_REQUESTED")
                    final=process(remote,run_root/("job-"+source["drive_id"]),source,max(profile["passed"]),
                                  prior,False,expected)
                    prior,expected=final["manifest"],source
        finally:
            remote.close()
    finally:
        auth.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("run", "probe", "restore", "recertify", "canary", "science", "discover-inventory", "discover-predecessor"))
    parser.add_argument("root", type=Path)
    parser.add_argument("--config", type=Path)
    args = parser.parse_args()
    if args.mode == "science":
        science_child(args.root)
        return 0
    signal.signal(signal.SIGTERM, stop_handler)
    signal.signal(signal.SIGINT, stop_handler)
    try:
        with lock(args.root / ".pilot.lock"):
            command(args.mode, args.root, read(args.config))
        return 0
    except Stop as exc:
        save(args.root / "V2_WORKER_STATUS.json", {"error": exc.code, "time": time.time()})
        print(exc.code, file=sys.stderr)
        return 75 if exc.transient else 2
    except (Exception, SystemExit) as exc:
        code = type(exc).__name__
        save(args.root / "V2_WORKER_STATUS.json", {"error": code, "time": time.time()})
        print(code, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
