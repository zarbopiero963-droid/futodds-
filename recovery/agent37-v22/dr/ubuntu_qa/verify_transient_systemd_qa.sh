#!/usr/bin/env bash
# QA-only: transient runner units, no installation/enabling, network, worker or reboot.
set -euo pipefail
umask 077
export LC_ALL=C

report() {
    local state=$1 reason=$2
    printf '{"scope":"SYNTHETIC_UBUNTU_SYSTEMD_TRANSIENT","status":"%s","reason":"%s","worker_started":false,"production_proven":false}\n' "$state" "$reason"
    if [[ -n "${GITHUB_STEP_SUMMARY:-}" ]]; then
        printf 'Ubuntu transient QA: **%s** (%s). No worker, persistent service or reboot.\n' \
            "$state" "$reason" >> "$GITHUB_STEP_SUMMARY"
    fi
}

# A successful skip is deliberately labelled NOT_RUN, never a systemd PASS.
if [[ "$(uname -s)" != Linux || ! -r /proc/1/comm || "$(< /proc/1/comm)" != systemd ]]; then
    report NOT_RUN PID1_NOT_SYSTEMD
    exit 0
fi
if ! command -v systemctl >/dev/null || ! command -v systemd-run >/dev/null; then
    report NOT_RUN SYSTEMD_CLIENT_UNAVAILABLE
    exit 0
fi
if ! systemctl --system show --property=Version --value >/dev/null 2>&1; then
    report NOT_RUN SYSTEM_MANAGER_BUS_UNAVAILABLE
    exit 0
fi
if ! command -v sudo >/dev/null || ! sudo -n true; then
    report NOT_RUN TRANSIENT_UNIT_PRIVILEGE_UNAVAILABLE
    exit 0
fi

qa_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
python_bin="$(realpath -- "$(command -v python3)")"
if [[ -z "${RUNNER_TEMP:-}" ]]; then
    report NOT_RUN ISOLATED_RUNNER_TEMP_REQUIRED
    exit 0
fi
local_root="$(realpath -- "$RUNNER_TEMP")"
case "$local_root" in
    /tmp|/tmp/*|/var/tmp|/var/tmp/*) report NOT_RUN RUNNER_TEMP_HIDDEN_BY_PRIVATE_TMP; exit 0 ;;
esac
# These are local runner-only paths, not interpolated into a shell executed by systemd.
# Restrict special characters also for systemd's property parser.
for path in "$qa_dir" "$python_bin" "$local_root"; do
    [[ "$path" =~ ^/[A-Za-z0-9._/-]+$ ]] || { report FAIL UNEXPECTED_RUNNER_PATH; exit 1; }
done
scratch="$(mktemp -d "$local_root/futodds-sdqa-XXXXXXXX")"
[[ "$(stat -c '%u:%a' -- "$scratch")" == "$(id -u):700" ]]
base="$(basename -- "$scratch")"
[[ "$base" =~ ^futodds-sdqa-[A-Za-z0-9]{8}$ ]]
units=()
proven=0

cleanup() {
    local result=$?
    trap - EXIT
    for unit in "${units[@]}"; do
        sudo -n systemctl --system stop "$unit" >/dev/null 2>&1 || true
        sudo -n systemctl --system reset-failed "$unit" >/dev/null 2>&1 || true
    done
    # Unique mktemp directory in this CI shell; never enters a worker directory.
    if [[ -d "$scratch" && ! -L "$scratch" && "$scratch" == "$local_root"/futodds-sdqa-* ]]; then
        rm -rf -- "$scratch"
    fi
    if [[ "$proven" != 1 ]]; then
        report FAIL TRANSIENT_FIXTURE_CHECK_FAILED
        if [[ "$result" == 0 ]]; then result=1; fi
    fi
    exit "$result"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
mkdir -m 700 -- "$scratch/stop" "$scratch/retry" "$scratch/permanent"

system_property() {
    systemctl --system show "$1" --property="$2" --value
}

wait_health() {
    local directory=$1 target=$2 n
    for ((n=0; n<120; n++)); do
        if "$python_bin" -I -B -c '
import json,sys
try:
    with open(sys.argv[1]) as f: r=json.load(f)
except (FileNotFoundError,ValueError):
    raise SystemExit(1)
raise SystemExit(not (r.get("status")==sys.argv[2] and
    r.get("scope")=="QA_SCAFFOLD_ONLY" and r.get("archive_worker_started") is False
    and r.get("master_written") is False and r.get("safe_to_start") is False))
' "$directory/health.json" "$target"; then
            return 0
        fi
        sleep .1
    done
    return 1
}

start_fixture() {
    local unit=$1 dir=$2 delay=$3 outcome=$4
    units+=("$unit")
    sudo -n systemd-run --system --unit="$unit" --uid="$(id -u)" --gid="$(id -g)" \
        --expand-environment=no \
        --property=Type=exec --property=Restart=on-failure --property=RestartSec=200ms \
        --property=RestartPreventExitStatus='77 78' --property=StartLimitIntervalSec=60 \
        --property=StartLimitBurst=3 --property=TimeoutStopSec=10 \
        --property=KillMode=control-group --property=NoNewPrivileges=yes \
        --property=PrivateNetwork=yes --property=RestrictAddressFamilies=AF_UNIX \
        --property=PrivateTmp=yes --property=ProtectSystem=strict \
        --property="ReadWritePaths=$dir" --property=UMask=0077 \
        --property=TasksMax=16 --property=MemoryMax=128M \
        "$python_bin" -I -B "$qa_dir/systemd_qa_fixture_entry.py" \
        --state "$dir" --duration "$delay" --outcome "$outcome" >/dev/null
}

stop_unit="$base-stop.service"
start_fixture "$stop_unit" "$scratch/stop" 20 0
wait_health "$scratch/stop" RUNNING_FIXTURE
main_pid="$(system_property "$stop_unit" MainPID)"
[[ "$main_pid" =~ ^[1-9][0-9]*$ ]]
[[ "$(system_property "$stop_unit" PrivateNetwork)" == yes ]]
sudo -n systemctl --system stop "$stop_unit"
wait_health "$scratch/stop" FIXTURE_STOPPED
if systemctl --system is-active --quiet "$stop_unit"; then
    exit 1
fi
[[ "$(wc -l < "$scratch/stop/attempts")" -eq 1 ]]

retry_unit="$base-retry.service"
start_fixture "$retry_unit" "$scratch/retry" .6 75
limit_hit=0
for ((n=0; n<160; n++)); do
    if [[ "$(system_property "$retry_unit" Result)" == start-limit-hit ]]; then
        limit_hit=1
        break
    fi
    sleep .1
done
[[ "$limit_hit" -eq 1 ]]
[[ "$(wc -l < "$scratch/retry/attempts")" -eq 3 ]]
[[ "$(system_property "$retry_unit" ActiveState)" == failed ]]
wait_health "$scratch/retry" FIXTURE_TRANSIENT

permanent_unit="$base-permanent.service"
start_fixture "$permanent_unit" "$scratch/permanent" .6 1
wait_health "$scratch/permanent" FIXTURE_FAILED
for ((n=0; n<80; n++)); do
    if [[ "$(system_property "$permanent_unit" ActiveState)" == failed ]]; then break; fi
    sleep .1
done
[[ "$(system_property "$permanent_unit" ActiveState)" == failed ]]
[[ "$(system_property "$permanent_unit" ExecMainStatus)" == 78 ]]
[[ "$(system_property "$permanent_unit" NRestarts)" == 0 ]]
[[ "$(wc -l < "$scratch/permanent/attempts")" -eq 1 ]]
proven=1
report PASS PID1_SYSTEMD_STOP_AND_BOUNDED_RESTART_OR_NONRETRY_VERIFIED
