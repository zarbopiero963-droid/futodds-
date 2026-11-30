#!/bin/sh
# Fallback supervisor for hosts without systemd (tini as PID 1, no cron).
# Usage: supervisor.sh /path/to/repo /path/to/work-dir
set -eu
REPO=${1:-/opt/futodds}
WORK=${2:-$REPO/var/autonomy}
PY=${FUTODDS_PYTHON:-$REPO/.venv/bin/python}
if [ ! -x "$PY" ]; then
  PY=${FUTODDS_PYTHON:-python3}
fi
mkdir -p "$WORK/logs" "$WORK/state"
PIDFILE="$WORK/state/wrapper.pid"
echo $$ > "$PIDFILE"
export PYTHONUNBUFFERED=1
export FUTODDS_PARQUET_MODE="${FUTODDS_PARQUET_MODE:-isolated}"
export FUTODDS_SAFE_ONLY="${FUTODDS_SAFE_ONLY:-1}"
export FUTODDS_MIN_FREE_RAM_MB="${FUTODDS_MIN_FREE_RAM_MB:-700}"
cd "$REPO"
while true; do
  "$PY" -m futodds.autonomy --work-dir "$WORK" --repo-root "$REPO" --workers "${FUTODDS_AUTONOMY_WORKERS:-1}" supervise >> "$WORK/logs/wrapper.log" 2>&1 || true
  echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) wrapper restart" >> "$WORK/logs/wrapper.log"
  sleep 5
done
