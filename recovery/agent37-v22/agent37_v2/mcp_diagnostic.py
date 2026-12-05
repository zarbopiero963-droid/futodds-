"""One isolated managed Drive read, then compare the official meter."""
import argparse
from pathlib import Path

from .native import create_remote
from .state import Stop, budget, lock, read, require, save


def totals(value):
    count, micros = value.get("calls"), value.get("micros_spent")
    require(type(count) is int and type(micros) is int and count >= 0 and micros >= 0,
            "INVALID_PROVIDER_TOTALS")
    return {"calls": count, "micros_spent": micros}


def execute(root, config, provider):
    require((root / "FUTODDS_V2_SUSPENDED").is_file(), "BATCH_NOT_SUSPENDED")
    require(config.get("diagnostic_approved") is True, "MCP_DIAGNOSTIC_NOT_AUTHORIZED")
    local = totals(budget(root / "call_counter.json"))
    require(local == totals(provider), "MCP_BASELINE_MISMATCH")
    evidence = root / "V2_2_MCP_DIAGNOSTIC.json"
    require(not evidence.exists(), "MCP_DIAGNOSTIC_ALREADY_ATTEMPTED")
    remote = create_remote(root, config)
    result = {"provider_before": totals(provider), "local_before": local, "status": "INTENT",
              "drive_folder": remote.folder, "box_folder": remote.box_folder}
    try:
        save(evidence, result)
        folder = remote.folder
        result["status"] = "FAILED"
        data = remote.action("GOOGLEDRIVE_LIST_FILES", {
            "q": f"'{folder}' in parents and trashed = false", "pageSize": 1,
            "fields": "files(id,parents,trashed)", "supportsAllDrives": True,
            "includeItemsFromAllDrives": True})
        files = data.get("files")
        require(isinstance(files, list) and len(files) <= 1
                and all(folder in file.get("parents", []) and file.get("trashed") is False
                        for file in files), "MCP_READ_SCOPE_UNVERIFIED")
        result["status"] = "READ_OK_PROVIDER_RECONCILIATION_PENDING"
    finally:
        try:
            result["local_after"] = totals(budget(root / "call_counter.json"))
            save(evidence, result)
        finally:
            remote.close()


def reconcile(root, provider):
    path = root / "V2_2_MCP_DIAGNOSTIC.json"
    result = read(path)
    require(result["status"] == "READ_OK_PROVIDER_RECONCILIATION_PENDING", "NO_SUCCESSFUL_DIAGNOSTIC")
    official = totals(provider)
    local = totals(budget(root / "call_counter.json"))
    before = result["provider_before"]
    require(result["local_after"] == local and local["calls"] == before["calls"] + 1
            and official["calls"] == local["calls"], "MCP_CALL_COUNT_DISCREPANCY")
    require(before["micros_spent"] <= official["micros_spent"] <= local["micros_spent"],
            "MCP_COST_DISCREPANCY")
    result.update(provider_after=official, status="RECONCILED")
    save(path, result)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("mode", choices=("read", "reconcile"))
    parser.add_argument("config", type=Path)
    parser.add_argument("provider_totals", type=Path)
    args = parser.parse_args()
    try:
        with lock(args.root / ".pilot.lock"):
            if args.mode == "read":
                execute(args.root, read(args.config), read(args.provider_totals))
            else:
                reconcile(args.root, read(args.provider_totals))
        print(read(args.root / "V2_2_MCP_DIAGNOSTIC.json")["status"])
    except Stop as exc:
        print(exc.code)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
