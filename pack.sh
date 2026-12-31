#!/bin/sh
# Packs the games into .evo files, which Evisto opens with a double click. Needs zip, or Python 3.
# Usage: ./pack.sh [-o folder] [game ...]    without a name: every folder with a presentation.json
set -eu

root=$(cd "$(dirname "$0")" && pwd)
output=$root/evo
while getopts o: option; do
    case $option in
        o) output=$OPTARG ;;
        *) echo "Usage: $0 [-o folder] [game ...]" >&2; exit 2 ;;
    esac
done
shift $((OPTIND - 1))
mkdir -p "$output"
output=$(cd "$output" && pwd)

# Files of the current folder, without the development ones.
list() {
    find . \( -path ./tests -o -path ./probes -o -path ./docs -o -path ./dev -o -name __pycache__ -o -name '.?*' \) -prune \
        -o -type f ! -name '*.pyc' -print | sed 's|^\./||' | LC_ALL=C sort
}

pack() {
    if command -v zip >/dev/null 2>&1; then
        list | zip -q -X -9 - -@ > "$1"
    else
        # Windows has a python3 which only opens its store: keep one which runs.
        for python in python3 python ""; do
            [ -n "$python" ] || { echo "zip or Python 3 is needed" >&2; exit 1; }
            "$python" -c "" >/dev/null 2>&1 && break
        done
        list | "$python" -c '
import sys, zipfile
names = sys.stdin.buffer.read().decode("utf-8").splitlines()
with zipfile.ZipFile(sys.stdout.buffer, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
    for name in names:
        archive.write(name)
' > "$1"
    fi
}

if [ $# -eq 0 ]; then
    for file in "$root"/*/presentation.json; do
        [ -f "$file" ] && set -- "$@" "$(basename "$(dirname "$file")")"
    done
fi
for game in "$@"; do
    game=$(basename "$game")
    [ -f "$root/$game/presentation.json" ] || { echo "No presentation.json in $root/$game" >&2; exit 1; }
    (cd "$root/$game" && pack "$output/$game.evo.tmp")
    mv -f "$output/$game.evo.tmp" "$output/$game.evo"
    echo "$output/$game.evo  $(($(wc -c < "$output/$game.evo") / 1024)) KB"
done
