#!/usr/bin/env bash
# One exploration step through the queue: resume a state, press, capture, save a state at the end, make a contact sheet.
# usage: tools/step.sh NAME FROM|- FRAMES EVERY "FRAME:BUTTON:HOLD ..."     frames count from the start of the step
# KIND=run (software, default) or gpu. The step ends in local/steps/NAME with end.state, card.ps2, sheet.jpg and absolute inputs.txt.
set -euo pipefail
cd "$(dirname "$0")/.."
name=$1 from=$2 frames=$3 every=$4 keys=$5; out=local/steps/$name; kind=${KIND:-run}
R=local/bin/ps2run; I=${ISO:-$HOME/recomp/discs/kaido-battle-2/image/kaido-racer-eu.iso}; G=local/backend/games/kaido2
base=0; resume=()
if [ "$from" != - ]; then base=$(cat "local/steps/$from/end"); resume=(--load-state "local/steps/$from/end.state" --card "local/steps/$from/card.ps2"); fi
[ -f "local/steps/$from/card.ps2" ] || resume=("${resume[@]:0:2}")
mkdir -p local/steps; rm -rf "$out"
end=$((base + frames)); list=local/steps/$name.inputs
for k in $keys; do echo "$((base + ${k%%:*})):${k#*:}"; done > "$list"
at=$(seq $((base + every)) "$every" "$end")
renderer=soft; [ "$kind" != gpu ] || renderer=gpu
~/recomp/bin/recomp-job start "kaido2-$name" "$PWD" "$kind" 14 <<E2
python3 tools/probe.py $R "$I" $G $out --frames $((end + 1)) --at $(echo $at) --inputs $list --renderer $renderer --timeout 800 --allow-misses ${resume[*]} --save-state $end:end.state --set PS2_VU_RECORD=$PWD/$G/vu1 --set PS2_VU0_RECORD=$PWD/$G/vu0 ${EXTRA:-}
echo $end > $out/end; mv $list $out/inputs.txt
montage -label "%f" $out/frame_*.ppm -tile 6x -geometry 240x180+3+3 $out/sheet.jpg
E2
~/recomp/bin/recomp-job wait "kaido2-$name" | tail -3
