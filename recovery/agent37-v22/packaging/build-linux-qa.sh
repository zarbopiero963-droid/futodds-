#!/usr/bin/env bash
set -euo pipefail
umask 077
if [[ $# != 3 || ! "$2" =~ ^[a-f0-9]{40}$ || "$3" != /* ]]; then
    echo "Uso: bash build-linux-qa.sh REPO SHA_ESATTO /percorso/nuovo.tar.gz" >&2
    exit 2
fi
repo="$1" sha="$2" archive="$3"
[[ ! -e "$archive" && ! -L "$archive" ]] || exit 2
epoch="$(git -C "$repo" show -s --format=%ct "$sha")"
tree="$(git -C "$repo" rev-parse "$sha:recovery/agent37-v22")"
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
base="$work/FUTODDS-LINUX-QA"
mkdir -- "$base"
git -C "$repo" archive "$tree" -- agent37_v2 src packaging | tar -xf - -C "$base"
printf '%s\n' "$sha" > "$base/RELEASE_COMMIT"
python_bin="${FUTODDS_INSTALL_PYTHON:-python3.12}"
if [[ -f "$base/packaging/linux_qa_runtime.py" ]]; then
    "$python_bin" -I "$base/packaging/linux_qa_runtime.py" > "$base/RELEASE_RUNTIME"
else
    # The former 3.12-only format remains buildable for rollback testing.
    "$python_bin" -I -c 'import platform,sys; sys.exit(0 if sys.platform=="linux" and platform.machine()=="x86_64" and sys.version_info[:2]==(3,12) else "QA_BUNDLE_REVISION_NOT_PORTABLE")'
fi
"$python_bin" -I -m pip --isolated --disable-pip-version-check download --only-binary=:all: \
    --no-deps --dest "$base/wheelhouse" -r "$base/packaging/requirements-linux-qa.lock"
(
    cd -- "$base"
    LC_ALL=C find . -type f ! -name SHA256SUMS -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > SHA256SUMS
    sha256sum --strict --check --quiet SHA256SUMS
)
tar --sort=name --format=gnu --mtime="@$epoch" --owner=0 --group=0 --numeric-owner \
    --mode='u+rwX,go+rX,go-w' -cf - -C "$work" FUTODDS-LINUX-QA | gzip -n > "$work/qa.tar.gz"
( set -o noclobber; cat "$work/qa.tar.gz" > "$archive" )
sha256sum -- "$archive"
