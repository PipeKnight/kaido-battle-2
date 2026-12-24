# Source this inside a queued job, like tools/branch.sh: peek NAME FROM FRAMES EVERY "FRAME:BUTTON:HOLD ..."
# Runs without drawing (PS2_TEST_DRAW_EVERY, patches/test-skip-draw.patch) and draws five frames at each sample. Much faster than
# branch on a busy machine; compare with the normal runner before calling a picture correct.
peek() {
  local name=$1 from=$2 frames=$3 every=$4 keys=$5 out=local/steps/$1 iso=${ISO:-$HOME/recomp/discs/kaido-battle-2/image/kaido-racer-eu.iso}
  local base f k state next card=()
  base=$(cat "local/steps/$from/end"); rm -rf "$out"; mkdir -p "$out"
  for k in $keys; do echo "$((base + ${k%%:*})):${k#*:}"; done > "$out/inputs.txt"
  state=local/steps/$from/end.state; [ -f "local/steps/$from/card.ps2" ] && card=(--card "local/steps/$from/card.ps2")
  for ((f = base + every; f <= base + frames; f += every)); do
    next=$out/n$f
    python3 tools/probe.py local/bin/ps2run "$iso" local/backend/games/kaido2 "$next" --frames $((f + 1)) --inputs "$out/inputs.txt" \
      --load-state "$state" "${card[@]}" --save-state "$f:end.state" --allow-misses --set PS2_TEST_DRAW_EVERY=1000000 > /dev/null || return
    [ -f "$next/card.ps2" ] && card=(--card "$next/card.ps2")
    python3 tools/probe.py local/bin/ps2run "$iso" local/backend/games/kaido2 "$out/p$f" --frames $((f + 6)) --at $((f + 5)) \
      --inputs "$out/inputs.txt" --load-state "$next/end.state" "${card[@]}" --allow-misses > /dev/null &&
      mv "$out/p$f/frame_$(printf %05d $((f + 5))).ppm" "$out/"
    rm -rf "$out/p$f"; [ "$state" = "local/steps/$from/end.state" ] || rm -f "$state"
    state=$next/end.state
  done
  mv "$state" "$out/end.state"; [ ${#card[@]} = 0 ] || cp "${card[1]}" "$out/card.ps2"
  echo $((f - every)) > "$out/end"; rm -rf "$out"/n*
  montage -label "%f" "$out"/frame_*.ppm -tile 7x -geometry 300x210+2+2 "$out/sheet.jpg"; echo "$name ends at $((f - every))"
}
