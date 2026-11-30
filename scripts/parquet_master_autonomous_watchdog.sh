#!/usr/bin/env bash
# Isolated-only watchdog for the production CLI:
#   python -m futodds.parquet_master run ...
# Refuses official Codex folder ids. Restarts the runner after an unclean exit.
# Intended as a systemd --user ExecStart or a detached nohup process.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
export PYTHONPATH="${ROOT}/src${PYTHONPATH:+:$PYTHONPATH}"
PYTHON="${PYTHON:-${ROOT}/.venv/bin/python}"
if [[ ! -x "$PYTHON" ]]; then
  PYTHON="${FUTODDS_PYTHON:-/workspace/.venv-futodds/bin/python}"
fi

# Refuse official reserved ids if present in argv.
for arg in "$@"; do
  case "$arg" in
    1YY48NyTQhXCWFpwNHZ8U3VsDfCzNvFKV|19iKUW-bLjDar09JNoyhOht0BS_mzcx2X|1NTC4t1tBHVl7zju91gj5fSCB9ZLM6PiF|1hGLDz7Fd7oF7CGq9Cti3lyKb_3A-HZjH|1oqSRTlfdgwfTgi-VYN7DaeJcNoerN3Ic|10fUWKHboTXdYJHFYo9Hi3skF8tbtNXY3|1XcXnUKby9ohsCcVN97s3plB9IxY7ofa7|1JRelOhLpSM1OjXWRkUITATvji6ktypa4)
      echo "watchdog refusing official Codex id: $arg" >&2
      exit 2
      ;;
  esac
done

if [[ -z "${FUTODDS_ISOLATED_ROOT_FOLDER_ID:-}" && "$*" != *isolated-root-folder-id* ]]; then
  echo "watchdog requires --isolated-root-folder-id (isolated only)" >&2
  exit 2
fi

WORKDIR="${FUTODDS_WORK_DIR:-.}"
mkdir -p "$WORKDIR"
PIDFILE="${FUTODDS_WATCHDOG_PIDFILE:-$WORKDIR/WATCHDOG.pid}"
echo $$ > "$PIDFILE"
LOG="${FUTODDS_WATCHDOG_LOG:-$WORKDIR/WATCHDOG.log}"
RESTARTS=0
MAX_RESTARTS="${FUTODDS_WATCHDOG_MAX_RESTARTS:-32}"
STOP="${FUTODDS_WATCHDOG_STOP:-$WORKDIR/WATCHDOG.STOP}"

cleanup() { rm -f "$PIDFILE"; }
trap cleanup EXIT

while [[ ! -f "$STOP" ]]; do
  echo "$(date -Iseconds) starting python -m futodds.parquet_master run $*" >>"$LOG"
  set +e
  "$PYTHON" -m futodds.parquet_master run "$@" >>"$LOG" 2>&1 &
  child=$!
  echo "$child" > "${FUTODDS_RUNNER_PIDFILE:-$WORKDIR/RUNNER.pid}"
  wait "$child"
  rc=$?
  set -e
  rm -f "${FUTODDS_RUNNER_PIDFILE:-$WORKDIR/RUNNER.pid}"
  echo "$(date -Iseconds) runner exited rc=$rc" >>"$LOG"
  if [[ $rc -eq 0 ]]; then
    echo "$(date -Iseconds) runner completed cleanly; watchdog stopping" >>"$LOG"
    exit 0
  fi
  RESTARTS=$((RESTARTS + 1))
  if [[ "$RESTARTS" -gt "$MAX_RESTARTS" ]]; then
    echo "too many restarts: $RESTARTS" >>"$LOG"
    exit 3
  fi
  sleep "${FUTODDS_WATCHDOG_POLL_SEC:-2}"
done
echo "$(date -Iseconds) stop file present; exiting" >>"$LOG"
exit 0
