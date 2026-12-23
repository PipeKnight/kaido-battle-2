"""List point sequences in a memory snapshot (last.npy of scan_memory.py) that run past the car: possible road lines."""
import sys

import numpy as np

FIRST = 0x00100000
data = np.load(sys.argv[1])
car = np.array([float(v) for v in sys.argv[2:5]])
found = []
with np.errstate(all="ignore"):
    clean = np.where(np.isfinite(data) & (np.abs(data) < 1e5), data, 1e9).astype(np.float64)
    near = np.flatnonzero((np.abs(clean[:-2] - car[0]) < 40) & (np.abs(clean[2:] - car[2]) < 40) & (np.abs(clean[1:-1] - car[1]) < 15))
    print(len(near), "triples near the car")
    seen = set()
    for a in near:
        for stride in range(3, 129):
            if (stride, a % stride, a // (stride * 64)) in seen:
                continue
            def ok(i, j):
                if not (0 <= i and i + 2 < len(clean) and 0 <= j and j + 2 < len(clean)):
                    return False
                d = np.linalg.norm(clean[i:i + 3] - clean[j:j + 3])
                return 0.3 < d < 40
            if not ok(a, a + stride) or not ok(a + stride, a + 2 * stride):
                continue
            lo = hi = a
            while ok(hi, hi + stride):
                hi += stride
            while ok(lo, lo - stride):
                lo -= stride
            count = (hi - lo) // stride + 1
            if count < 30:
                continue
            p = clean[lo + np.arange(count)[:, None] * stride + np.arange(3)]
            steps = np.linalg.norm(np.diff(p, axis=0), axis=1)
            d = np.diff(p[:, [0, 2]], axis=0)
            turn = np.abs(np.angle(np.exp(1j * np.diff(np.arctan2(d[:, 1], d[:, 0])))))
            seen.update((stride, a % stride, k) for k in range(lo // (stride * 64), hi // (stride * 64) + 1))
            found.append((float(np.median(turn)), count, stride * 4, FIRST + 4 * lo, steps.sum(), p[0], p[-1], float(np.median(steps))))
found.sort(key=lambda r: (r[0] > 0.4, -r[4]))
for turn, count, stride, at, length, first, last, step in found[:40]:
    print(f"{at:08X} stride {stride:4d} n {count:5d} length {length:8.0f} step {step:5.1f} turn {turn:.2f} {np.round(first, 1)} -> {np.round(last, 1)}")
