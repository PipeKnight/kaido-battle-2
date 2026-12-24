#!/usr/bin/env bash
# Which vector level does the backend's scripts/cxx.sh choose? usage: tests/simd_choice.sh BACKEND
# A stand-in compiler hides AVX2, or AVX2 and SSE4.1, from the question "what does this PC have?".
set -euo pipefail
backend=$(realpath "$1"); work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
real=$(command -v "${CXX:-clang++-18}" || command -v clang++)
for hide in none avx2 sse4; do
  { echo '#!/usr/bin/env bash'
    echo "hide=$hide; real=$real"
    cat <<'E'
case " $* " in
  *" -march=native "*) "$real" "$@" | { case $hide in none) cat ;; avx2) grep -v __AVX2__ ;; sse4) grep -v '__AVX2__\|__SSE4_1__' ;; esac; } ;;
  *) exec "$real" "$@" ;;
esac
E
  } > "$work/cxx-$hide"; chmod +x "$work/cxx-$hide"
done
choice() { # compiler, settings...
  local cxx=$1; shift
  env -u PS2_AVX2 -u PS2_SIMD -u CXXFLAGS XDG_CACHE_HOME="$work/cache" CXX="$work/cxx-$cxx" "$@" bash -c '
    set -euo pipefail; cd "$0"; root=$PWD; cxx_flags=(); . scripts/cxx.sh > /dev/null; echo "$cxx_extra"' "$backend"
}
bad=0
expect() { local want=$1; shift; local got; got=$(choice "$@"); if [ "$got" = "$want" ]; then echo "[ok] $* -> '${got}'"; else echo "[FAIL] $* -> '${got}', expected '${want}'"; bad=1; fi; }
expect "-mavx2 -ffp-contract=off" none
expect "-msse4.1 -ffp-contract=off" avx2
expect "" sse4
expect "-ffp-contract=off" none PS2_SIMD=sse2
expect "-msse4.1 -ffp-contract=off" none PS2_SIMD=sse4.1
expect "-mavx2 -ffp-contract=off" avx2 PS2_SIMD=avx2
expect "" none PS2_AVX2=0
expect "-mavx2 -ffp-contract=off" avx2 PS2_AVX2=1
exit $bad
