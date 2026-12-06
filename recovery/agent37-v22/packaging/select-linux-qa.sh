#!/usr/bin/env bash
# Switch an isolated QA install between already installed versions.
# Never starts/stops a process or edits configuration or workspace.
set -euo pipefail
umask 077
if [[ $# != 3 || $1 != /* || ! $2 =~ ^(none|[a-f0-9]{40})$ || ! $3 =~ ^[a-f0-9]{40}$ ]]; then
    echo "Uso: select-linux-qa.sh /percorso/qa-releases SHA_ATTIVO_O_none SHA_DESTINAZIONE" >&2
    exit 2
fi
[[ -d "$1" && ! -L "$1" ]] || exit 2
root="$(cd -- "$1" && pwd -P)"
[[ "$root" != / && "$(stat -c %u -- "$root")" == "$(id -u)" && "$(stat -c %a -- "$root")" == 700 ]] || exit 2
lock="$root/.qa-select.lock"
pointer="$root/qa-current"
[[ ! -L "$lock" && ( ! -e "$lock" || -f "$lock" ) ]] || exit 2
exec 9>>"$lock"
flock -x -n 9 || { echo QA_SELECTION_BUSY >&2; exit 3; }
previous=none
if [[ -L "$pointer" ]]; then
    target="$(readlink -- "$pointer")"
    [[ "$target" =~ ^release-([a-f0-9]{40})$ ]] || exit 2
    previous="${BASH_REMATCH[1]}"
elif [[ -e "$pointer" ]]; then
    exit 2
fi
[[ "$previous" == "$2" ]] || { echo QA_SELECTION_STALE >&2; exit 3; }
release="$root/release-$3"
[[ -d "$release" && ! -L "$release" && -f "$release/RELEASE_COMMIT" && ! -L "$release/RELEASE_COMMIT" && \
   -x "$release/start-qa.sh" && ! -L "$release/start-qa.sh" && -x "$release/venv/bin/python" && \
   -d "$release/lib/agent37_v2" && "$(cat -- "$release/RELEASE_COMMIT")" == "$3" ]] || {
    echo QA_RELEASE_NOT_READY >&2; exit 2;
}
tmp="$(mktemp -d -- "$root/.qa-select.XXXXXXXX")"
trap 'unlink -- "$tmp/next" 2>/dev/null || true; rmdir -- "$tmp"' EXIT
ln -s -- "release-$3" "$tmp/next"
mv -T -- "$tmp/next" "$pointer"
[[ "$(readlink -- "$pointer")" == "release-$3" ]]
printf 'QA_SELECTED %s\n' "$3"
