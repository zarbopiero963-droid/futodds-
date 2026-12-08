#!/usr/bin/env bash
set -euo pipefail
umask 077
prefix="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
module=agent37_v2.native_qa_supervisor
if [[ "${1:-}" == --preflight ]]; then
    module=agent37_v2.native_qa_preflight
    shift
fi
if [[ $# != 2 || "$1" != /* || "$2" != /* ]]; then
    echo "Uso: start-qa.sh [--preflight] /percorso/qa /percorso/config-qa.json" >&2
    exit 2
fi
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$prefix/lib:$prefix/lib/src"
exec "$prefix/venv/bin/python" -P -m "$module" "$1" --config "$2"
