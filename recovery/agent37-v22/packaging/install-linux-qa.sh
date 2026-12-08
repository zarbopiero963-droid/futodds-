#!/usr/bin/env bash
# Install an already qualified bundle; never install a service or start a job.
set -euo pipefail
umask 077
bundle="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
if [[ $# != 2 || "$1" != --prefix || "$2" != /* || "$2" == / || "$2" == */ ]]; then
    echo "Uso: bash packaging/install-linux-qa.sh --prefix /percorso/nuovo" >&2
    exit 2
fi
parent="$(cd -- "$(dirname -- "$2")" && pwd -P)"
name="$(basename -- "$2")"
[[ "$name" =~ ^[a-zA-Z0-9][a-zA-Z0-9._-]{0,80}$ ]] || exit 2
prefix="$parent/$name"
(
    cd -- "$bundle"
    sha256sum --strict --check --quiet SHA256SUMS
)
python_bin="${FUTODDS_INSTALL_PYTHON:-python3.12}"
actual_runtime="$("$python_bin" -I "$bundle/packaging/linux_qa_runtime.py")"
if [[ ! -f "$bundle/RELEASE_RUNTIME" || "$(cat -- "$bundle/RELEASE_RUNTIME")" != "$actual_runtime" ]]; then
    echo QA_BUNDLE_RUNTIME_MISMATCH >&2
    exit 2
fi
# Atomic reservation protects an existing or concurrently installed prefix.
mkdir -- "$prefix"
trap 'echo "Installazione non completata: nessun comando di avvio pubblicato." >&2' ERR
"$python_bin" -I -m venv "$prefix/venv"
"$prefix/venv/bin/python" -I -m pip --isolated --disable-pip-version-check install \
    --no-index --no-deps --only-binary=:all: --find-links "$bundle/wheelhouse" \
    -r "$bundle/packaging/requirements-linux-qa.lock"
"$prefix/venv/bin/python" -I -m pip --isolated check
mkdir -- "$prefix/lib"
cp -R -- "$bundle/agent37_v2" "$bundle/src" "$prefix/lib/"
# The user chooses where private state lives. cwd and environment are not imports.
(
    cd -- "$prefix/lib"
    PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$prefix/lib:$prefix/lib/src" \
        "$prefix/venv/bin/python" -P -m agent37_v2.native_qa_supervisor --help >/dev/null
)
cp -- "$bundle/RELEASE_COMMIT" "$prefix/RELEASE_COMMIT"
cp -- "$bundle/RELEASE_RUNTIME" "$prefix/RELEASE_RUNTIME"
cp -- "$bundle/packaging/start-linux-qa.sh" "$prefix/.start-qa.sh.new"
chmod 0700 "$prefix/.start-qa.sh.new"
mv -T -- "$prefix/.start-qa.sh.new" "$prefix/start-qa.sh"
printf '%s\n' "QA installata in $prefix; nessun processo avviato."
