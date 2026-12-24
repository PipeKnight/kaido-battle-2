# Source this inside a queued job: branch NAME FROM FRAMES EVERY "FRAME:BUTTON:HOLD ..." runs one step without queueing again.
# Same folders as tools/step.sh. Several branches can share one slot.
branch() {
  local name=$1 from=$2 frames=$3 every=$4 keys=$5 out=local/steps/$1 base end k card=()
  base=$(cat "local/steps/$from/end"); end=$((base + frames)); rm -rf "$out"
  for k in $keys; do echo "$((base + ${k%%:*})):${k#*:}"; done > "local/steps/$name.inputs"
  [ -f "local/steps/$from/card.ps2" ] && card=(--card "local/steps/$from/card.ps2")
  python3 tools/probe.py local/bin/ps2run "${ISO:-$HOME/recomp/discs/kaido-battle-2/image/kaido-racer-eu.iso}" local/backend/games/kaido2 "$out" \
    --frames $((end + 1)) --at $(seq $((base + every)) "$every" "$end") --inputs "local/steps/$name.inputs" --timeout 1500 \
    --load-state "local/steps/$from/end.state" "${card[@]}" --save-state "$end:end.state" --allow-misses
  echo "$end" > "$out/end"; mv "local/steps/$name.inputs" "$out/inputs.txt"
  montage -label "%f" "$out"/frame_*.ppm -tile 7x -geometry 280x196+2+2 "$out/sheet.jpg"
}
