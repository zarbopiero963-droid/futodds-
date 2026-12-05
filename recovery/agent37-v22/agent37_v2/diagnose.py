"""Inspect the real installed runtime without executing any Composio action."""
import os
import sys
from pathlib import Path

from .native import create_remote, runtime_classes
from .state import Stop, budget, read, require, resources, save


def main():
    root = Path(sys.argv[1])
    path = Path(sys.argv[2]) if len(sys.argv) > 2 else root / "agent37-v21.json"
    config = read(path) if path.is_file() else {}
    status = {"resources": resources(root), "cpu_affinity": len(os.sched_getaffinity(0)),
              "suspended": (root / "FUTODDS_V2_SUSPENDED").is_file(), "mcp_action_executed": False,
              "budget_micros": budget(root / "call_counter.json")["micros_spent"]}
    cap = Path("/sys/fs/cgroup/cpu.max")
    if cap.is_file():
        status["cpu_max"] = cap.read_text().strip()
    try:
        _, box = runtime_classes(config)
        status["native_imports"] = "AVAILABLE"
        status["box_agent37_contract"] = all(callable(getattr(box, name, None))
                                              for name in ("get_token", "get_file_info", "upload_file"))
        status["box_native_credentials_present"] = Path(
            "/home/node/.config/futodds-box/credentials.json").is_file()
    except Stop as exc:
        status["native_imports"] = exc.code
    status["box_existing_ccg_environment"] = all(os.environ.get(key) for key in
                                                 ("BOX_CLIENT_ID", "BOX_CLIENT_SECRET", "BOX_SUBJECT_ID"))
    if status["native_imports"] == "AVAILABLE" and config.get("diagnose_box_read") is True and os.environ.get("FUTODDS_HOTFIX_OFFLINE") != "1":
        remote = None
        try:
            require(status["suspended"], "BATCH_NOT_SUSPENDED")
            remote = create_remote(root, config)
            response = remote.box("GET", f"https://api.box.com/2.0/folders/{remote.box_folder}",
                                  (200,), params={"fields": "id,type"})
            data = response.json()
            require(data.get("id") == remote.box_folder and data.get("type") == "folder",
                    "BOX_FOLDER_SCOPE_MISMATCH")
            status["box_authenticated_read"] = "PASS"
        except Stop as exc:
            status["box_authenticated_read"] = exc.code
        finally:
            if remote is not None:
                remote.close()
    status["operational_gate"] = "PENDING"  # No provider transaction is made by diagnostics.
    save(root / "V2_1_RUNTIME_DIAGNOSTICS.json", status)
    print(status)


if __name__ == "__main__":
    main()
