#!/usr/bin/env bash
set -euo pipefail
umask 077
root="${FUTODDS_AGENT37_BATCH:-/home/node/.openclaw/workspace/futodds-runtime/batch}"
python="${FUTODDS_AGENT37_PYTHON:-/home/node/.futodds-venv/bin/python}"
release="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
export FUTODDS_LEGACY_PYTHONPATH="${FUTODDS_LEGACY_PYTHONPATH:-${PYTHONPATH:-}}"
export PYTHONPATH="$release:$release/src:$release/vendor"
export PYTHONDONTWRITEBYTECODE=1
mode="${1:?Specificare supervisor, run, probe, recertify, canary o restore}"
config="${2:?Specificare la configurazione}"
case "$mode" in
    supervisor) exec "$python" -m agent37_v2.supervisor "$root" --config "$config";;
    run|probe|recertify|canary|restore|discover-inventory|discover-predecessor) exec "$python" -m agent37_v2.worker "$mode" "$root" --config "$config";;
    diagnose) exec "$python" -m agent37_v2.diagnose "$root" "$config";;
    mcp-check|mcp-reconcile)
        operation=read; [[ "$mode" != mcp-reconcile ]] || operation=reconcile
        exec "$python" -m agent37_v2.mcp_diagnostic "$root" "$operation" "$config" "${3:?Specificare il consuntivo del provider}";;
    *) exit 2;;
esac
