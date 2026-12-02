#!/usr/bin/env bash
# Permanent auto-resume watchdog for the Parquet MASTER pipeline.
# Any authorized agent can clone GitHub and resume from Google Drive only —
# this script must not depend on a previous machine's /workspace scratch.
#
# Required environment (never commit secrets):
#   FUTODDS_DRIVE_CREDENTIALS_PATH or GOOGLE_APPLICATION_CREDENTIALS
#     OR FUTODDS_DRIVE_BRIDGE_DIR for the host-connector backend
#   FUTODDS_ISOLATED_ROOT_FOLDER_ID  (isolated E2E / non-Codex root)
# Optional:
#   FUTODDS_ORIGINALS_FOLDER_ID
#   FUTODDS_WORK_DIR          (default: ./var/parquet-master-work)
#   FUTODDS_REPO_URL          (default: current origin)
#   FUTODDS_REPO_REF          (default: main)
#   FUTODDS_WORKERS           (default: 4)
#   FUTODDS_AUTHORIZE_TAKEOVER=1  # OFF by default; never set unless owner authorized
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

WORK_DIR="${FUTODDS_WORK_DIR:-$ROOT/var/parquet-master-work}"
mkdir -p "$WORK_DIR"
WORKERS="${FUTODDS_WORKERS:-4}"
ORIGINALS="${FUTODDS_ORIGINALS_FOLDER_ID:-1PB_vaUp7q_vo11BU9YxO1OoW7xzEBvna}"
ISOLATED="${FUTODDS_ISOLATED_ROOT_FOLDER_ID:-}"

if [[ -z "$ISOLATED" && "${FUTODDS_AUTHORIZE_TAKEOVER:-}" != "1" ]]; then
  echo "parquet_master_resume_watchdog: set FUTODDS_ISOLATED_ROOT_FOLDER_ID (isolated Drive root) or, only after explicit owner authorization, FUTODDS_AUTHORIZE_TAKEOVER=1" >&2
  exit 2
fi

if [[ -z "${FUTODDS_DRIVE_CREDENTIALS_PATH:-}" && -z "${GOOGLE_APPLICATION_CREDENTIALS:-}" && -z "${FUTODDS_DRIVE_BRIDGE_DIR:-}" ]]; then
  echo "parquet_master_resume_watchdog: no Drive backend configured" >&2
  exit 2
fi

PYTHON="${PYTHON:-python3}"
ARGS=(run --work-dir "$WORK_DIR" --originals-folder-id "$ORIGINALS" --workers "$WORKERS" --resume)
if [[ -n "$ISOLATED" ]]; then
  ARGS+=(--isolated-root-folder-id "$ISOLATED")
fi
if [[ "${FUTODDS_AUTHORIZE_TAKEOVER:-}" == "1" && -n "${FUTODDS_ROOT_FOLDER_ID:-}" ]]; then
  ARGS+=(--authorize-takeover --root-folder-id "$FUTODDS_ROOT_FOLDER_ID")
fi
if [[ -n "${FUTODDS_IMPORT_CODEX:-}" ]]; then
  ARGS+=(--import-codex "$FUTODDS_IMPORT_CODEX")
fi
if [[ -n "${FUTODDS_LOSSLESS_LISTING:-}" ]]; then
  ARGS+=(--lossless-listing "$FUTODDS_LOSSLESS_LISTING")
fi
if [[ -n "${FUTODDS_DAYS:-}" ]]; then
  ARGS+=(--days "$FUTODDS_DAYS")
fi

echo "parquet_master_resume_watchdog: $(date -Is) starting $PYTHON -m futodds.parquet_master ${ARGS[*]}"
exec "$PYTHON" -m futodds.parquet_master "${ARGS[@]}"
