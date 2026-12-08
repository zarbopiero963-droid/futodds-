"""One Linux QA canary, with durable bounded restart. No production mode."""
import argparse
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

from .state import Stop, fingerprint, lock, read, require, save

MAX_ATTEMPTS = 4
SUSPENDED = "FUTODDS_NATIVE_QA_SUSPENDED"
AUTHORIZATION = "FUTODDS_NATIVE_QA_AUTHORIZED.json"
STATE = "FUTODDS_NATIVE_QA_SUPERVISOR.json"


def preflight(root, config):
    require(root.is_dir() and not root.is_symlink() and config.is_file()
            and not config.is_symlink(), "INVALID_QA_WORKSPACE")
    auth_path = root / AUTHORIZATION
    require(not auth_path.is_symlink(), "INVALID_QA_AUTHORIZATION")
    cfg = read(config)
    require(isinstance(cfg, dict) and cfg.get("transport") == "drive-v3",
            "QA_NATIVE_TRANSPORT_REQUIRED")
    destination = cfg.get("drive_folder")
    require(isinstance(destination, str) and destination
            and destination != cfg.get("originals_folder")
            and destination != cfg.get("predecessor_read_folder"), "QA_DESTINATION_NOT_ISOLATED")
    require(read(auth_path) == {"drive_folder": destination, "scope": "QA_ONLY"},
            "NATIVE_QA_DESTINATION_NOT_AUTHORIZED")
    return fingerprint(config)["sha256"]


def run_loop(root, config, launch, *, stopping=lambda: False, sleep=time.sleep):
    root, config = Path(root), Path(config)
    config_sha = preflight(root, config)
    state_path = root / STATE
    require(not state_path.is_symlink(), "INVALID_QA_SUPERVISOR_STATE")
    state = read(state_path) if state_path.exists() else {
        "config_sha256": config_sha, "attempts": 0, "status": "NEW"}
    require(isinstance(state, dict) and state.get("config_sha256") == config_sha
            and type(state.get("attempts")) is int and 0 <= state["attempts"] <= MAX_ATTEMPTS
            and state.get("status") in {"NEW", "RUNNING", "RETRY", "PAUSED", "COMPLETE", "BLOCKED"},
            "QA_SUPERVISOR_STATE_MISMATCH")

    def mark(status, attempts):
        state.update(attempts=attempts, status=status)
        save(state_path, state)

    def paused():
        return stopping() or (root / SUSPENDED).is_symlink() or (root / SUSPENDED).exists()

    if state["status"] in {"COMPLETE", "BLOCKED"}:
        return 0 if state["status"] == "COMPLETE" else 2
    while state["attempts"] < MAX_ATTEMPTS:
        if paused():
            mark("PAUSED", state["attempts"])
            return 0
        # The durable attempt debit precedes spawn. Reboot never resets the cap.
        # Check the writer lock before the debit; the worker acquires it itself.
        require(preflight(root, config) == config_sha, "QA_CONFIGURATION_CHANGED")
        with lock(root / ".pilot.lock"):
            pass
        mark("RUNNING", state["attempts"] + 1)
        if paused():
            mark("PAUSED", state["attempts"])
            return 0
        outcome = launch(root, config, paused)
        if outcome == 0:
            mark("COMPLETE", state["attempts"])
            return 0
        if outcome is None or paused():
            mark("PAUSED", state["attempts"])
            return 0
        if outcome not in {75, -signal.SIGKILL}:
            break
        mark("RETRY", state["attempts"])
        for _ in range(2 ** state["attempts"]):
            if paused():
                break
            sleep(1)
    if paused():
        mark("PAUSED", state["attempts"])
        return 0
    mark("BLOCKED", state["attempts"])
    return 2


def native_child(root, config, paused):
    cmd = [sys.executable, "-m", "agent37_v2.worker", "canary",
           str(root), "--config", str(config)]
    with subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL, start_new_session=True, umask=0o077) as child:
        try:
            while child.poll() is None and not paused():
                time.sleep(1)
            return child.returncode
        finally:
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=100)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()
    stop = False

    def suspend(*_):
        nonlocal stop
        stop = True

    signal.signal(signal.SIGTERM, suspend)
    signal.signal(signal.SIGINT, suspend)
    try:
        require(sys.platform.startswith("linux"), "NATIVE_QA_LINUX_ONLY")
        preflight(args.root, args.config)
        with lock(args.root / ".native-qa-supervisor.lock"):
            return run_loop(args.root, args.config, native_child, stopping=lambda: stop)
    except Stop as exc:
        print(exc.code, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
