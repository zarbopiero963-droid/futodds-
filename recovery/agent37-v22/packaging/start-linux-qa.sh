#!/usr/bin/env bash
set -euo pipefail
umask 077
prefix="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
if [[ $# != 2 || "$1" != /* || "$2" != /* ]]; then
    echo "Uso: start-qa.sh /percorso/qa /percorso/config-qa.json" >&2
    exit 2
fi
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$prefix/lib:$prefix/lib/src"
exec "$prefix/venv/bin/python" -P -m agent37_v2.native_qa_supervisor "$1" --config "$2"
