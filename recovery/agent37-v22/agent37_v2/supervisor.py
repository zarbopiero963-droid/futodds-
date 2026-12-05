"""Finite crash recovery using child handles and durable retry state."""
import argparse
import html
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

from .state import Stop, atomic_file, budget, lock, read, resources, save
from .worker import init_dir

MAX_RESTARTS = 3
SUSPENSION = "FUTODDS_V2_SUSPENDED"
stopping = False


def stop(root):
    save(root / SUSPENSION, {"time": time.time()})
    global stopping
    stopping = True


def dashboard(root, started, supervisor_state, worker_state, retry, reset=False, worker_pid=None):
    data = root / "v2-data"
    receipts, checkpoints = [], []
    for path in [*data.glob("job-*/receipt.json"), *data.glob("recertified/*.json")]:
        confirmation = read(path)
        # A receipt is only counted after its durable checkpoint also commits.
        ledger = path.parent / "checkpoint.json"
        if path.parent.name == "recertified":
            ledger = data / ("legacy-" + confirmation["source"]["drive_id"]) / "checkpoint.json"
        from .worker import signature
        if ledger.is_file():
            envelope = read(ledger)
            if envelope.get("sha256") == signature(envelope["data"]) and envelope["data"].get("receipt") == confirmation:
                receipts.append(confirmation)
    for path in [*data.glob("job-*/checkpoint.json"), *data.glob("legacy-*/checkpoint.json")]:
        checkpoints.append(path)
    active = max(checkpoints, key=lambda p: p.stat().st_mtime) if checkpoints else None
    checkpoint = read(active)["data"] if active is not None else {}
    done = {r["source"]["drive_id"] for r in receipts}
    new = {r["source"]["drive_id"] for r in receipts if r["certified_at"] >= started}
    elapsed = max(1, time.time() - started)
    legacy = read(root / "pilot_state.json").get("files", {})
    pending = sum(k not in done and v.get("status") in {"VERIFIED", "ALREADY_VERIFIED"}
                  for k, v in legacy.items())
    try:
        # Atomic snapshot without attempting a second concurrent budget lock.
        account = read(root / "call_counter.json")
    except Stop:
        account = {}
    objects = checkpoint.get("objects", {})
    transferred = sum(name.endswith(".bin") and bool(obj.get("drive_id")) for name, obj in objects.items())
    error = root / "V2_WORKER_STATUS.json"
    stats = resources(root)
    now = time.monotonic()
    previous = root / "V2_RESOURCE_SAMPLE.json"
    old = read(previous) if previous.exists() else {}
    if now > old.get("monotonic", now) and stats["cgroup_cpu_usec"] >= old["usage_usec"]:
        stats["cgroup_cpu_percent_of_one_core"] = round(
            (stats["cgroup_cpu_usec"] - old["usage_usec"]) / ((now - old["monotonic"]) * 10_000), 2)
    if worker_pid is not None:
        try:
            proc = Path(f"/proc/{worker_pid}/statm")
            stats["worker_rss"] = int(proc.read_text().split()[1]) * os.sysconf("SC_PAGE_SIZE")
        except OSError:
            pass
    save(previous, {"monotonic": now, "usage_usec": stats["cgroup_cpu_usec"]})
    values = {"Parquet totali": 437, "Parquet certificati": len(done), "Da ricertificare": pending,
              "Parquet rimanenti": 437 - len(done), "Percentuale certificata": round(100 * len(done) / 437, 2),
              "File": checkpoint.get("identity", {}).get("source", {}).get("name"),
              "Fase e ultimo checkpoint": (checkpoint.get("events") or [None])[-1],
              "Segmenti trasferiti": transferred, "Segmenti verificati": checkpoint.get("read_back", 0),
              "Risorse Linux": stats, "File/ora dalla sessione": round(len(new) * 3600 / elapsed, 2),
              "ETA batch completo": "Dati insufficienti" if len(new) < 3 or reset else
                                    round((437 - len(done)) * elapsed / len(new) / 3600, 1),
              "Costo cumulativo USD": account.get("micros_spent", 0) / 1e6 if "micros_spent" in account else None,
              "Chiamate Composio riservate": account.get("calls"),
              "Supervisore": supervisor_state, "Worker": worker_state,
              "Ultimo errore": read(error) if error.is_file() else None,
              "Retry": retry["restarts"], "Ultimo riavvio": retry.get("last_restart"),
              "Gate": checkpoint.get("gates", {}).get("intra", {}).get("gates"),
              "Gate specializzati": {key: value for key, value in
                                    checkpoint.get("gates", {}).get("specialized", {}).items() if key.endswith("_PASS")},
              "Gate cronologico": checkpoint.get("gates", {}).get("cross")}
    save(root / "V2_STATUS.json", values)
    rows = "".join(f"<dt>{html.escape(label)}</dt><dd>{html.escape(json.dumps(value, ensure_ascii=False))}</dd>"
                   for label, value in values.items())
    with atomic_file(root / "dashboard-v2.html") as output:
        output.write(("""<!doctype html><html lang="it"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>FUTODDS V2</title>
<style>body{font:1rem system-ui;max-width:60rem;margin:auto;padding:1rem}
dl{display:grid;grid-template-columns:1fr 2fr;gap:.45rem 1rem}
dd{margin:0;overflow-wrap:anywhere}dt{font-weight:600}</style>
<h1>FUTODDS V2</h1><dl>""" + rows + "</dl></html>").encode())


def supervise(root, config):
    retry_file = root / "V2_SUPERVISOR_RETRY.json"
    retry = read(retry_file) if retry_file.exists() else {"restarts": 0}
    started = time.time()
    process = None
    result = "SUSPENDED"
    try:
        if (root / SUSPENSION).exists():
            return 0
        budget(root / "call_counter.json")
        # A previous supervisor might have died while its worker was running.
        # Acquire the same kernel lock before attempting to supervise a replacement.
        with lock(root / ".pilot.lock"):
            pass
        while not stopping and not (root / SUSPENSION).exists():
            if retry.get("exhausted") or retry["restarts"] > MAX_RESTARTS:
                result = "RETRY_EXHAUSTED"
                return 2
            with (root / "worker-v2.log").open("ab") as log:
                process = subprocess.Popen([sys.executable, "-m", "agent37_v2.worker", "run",
                                            str(root), "--config", str(config)], stdout=log, stderr=log,
                                           start_new_session=True)
            while process.poll() is None and not stopping and not (root / SUSPENSION).exists():
                dashboard(root, started, "RUNNING", "RUNNING", retry, worker_pid=process.pid)
                time.sleep(2)
            if process.poll() is None:
                break
            code = process.returncode
            process = None
            if code == 0:
                result = "COMPLETE_SELECTION"
                return 0
            if code not in {75, -signal.SIGKILL}:
                result = f"BLOCKED_EXIT_{code}"
                stop(root)
                return code
            if retry["restarts"] == MAX_RESTARTS:
                retry["exhausted"] = True
                save(retry_file, retry)
                stop(root)
                result = "RETRY_EXHAUSTED"
                return 2
            retry["restarts"] += 1
            retry["last_restart"] = time.time()
            save(retry_file, retry)
            deadline = time.monotonic() + 2 ** retry["restarts"]
            while time.monotonic() < deadline and not stopping and not (root / SUSPENSION).exists():
                dashboard(root, started, "BACKOFF", f"EXIT_{code}", retry)
                time.sleep(1)
        return 0
    finally:
        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=100)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        dashboard(root, started, result, "STOPPED", retry, reset=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--config", type=Path)
    args = parser.parse_args()
    root = args.root
    signal.signal(signal.SIGTERM, lambda *_: stop(root))
    signal.signal(signal.SIGINT, lambda *_: stop(root))
    try:
        with lock(root / ".futodds-v2-supervisor.lock"):
            return supervise(root, args.config)
    except Stop as exc:
        print(exc.code, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
