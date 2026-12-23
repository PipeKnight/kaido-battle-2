#!/usr/bin/env bash
# Translate the disc program twice (the second time with the pointer tables of the first) and build the Linux runner.
# usage: tools/build.sh ISO SCANNERS     SCANNERS: scripts/ of AlexWooz/gt4-staticrecomp at fa4ce44e
set -euo pipefail
cd "$(dirname "$0")/.."
iso=$(realpath "$1"); scanners=$(realpath "$2"); backend=$PWD/local/backend; game=$backend/games/kaido2
program=$(python3 tools/inspect_disc.py "$iso" | python3 -c "import json,sys; print(json.load(sys.stdin)[\"program\"])")
[ -x "$backend/build/tools/eerecomp" ] || bash "$backend/scripts/setup.sh" --native-only
mkdir -p "$game/disc"
python3 -I "$backend/scripts/disc.py" extract "$iso" "$game/disc" "$program" > /dev/null
work=$(mktemp -d "$PWD/local/scan-XXXXXX"); trap "rm -rf \"$work\"" EXIT
"$backend/build/tools/eerecomp" "$game/disc/$program" --out "$work" | head -1
python3 tools/scan_entries.py "$scanners" "$game/disc/$program" "$work" "$game/entries.txt"
bash "$backend/scripts/port.sh" kaido2 "$iso" --native-only --no-explore
