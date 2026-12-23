"""Hold the accelerator, sample guest memory and list float triples that move like a car. Started by probe.py --driver."""
import argparse
from pathlib import Path

import numpy as np

from hook import CROSS, Hook

FIRST, LAST = 0x00100000, 0x02000000


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--start", type=int, required=True)
    parser.add_argument("--every", type=int, default=10)
    parser.add_argument("--count", type=int, default=30)
    args = parser.parse_args()
    hook = Hook(args.folder)
    frames, samples = [], []
    while (frame := hook.frame()) is not None:
        if frame >= args.start and len(samples) < args.count and (frame - args.start) % args.every == 0:
            samples.append(np.frombuffer(hook.read(FIRST, LAST - FIRST), "<f4"))
            frames.append(frame)
        hook.pad(frame, CROSS)
    data = np.stack(samples)
    np.save(args.folder / "last.npy", samples[-1])
    with np.errstate(all="ignore"):
        sane = (np.isfinite(data) & (np.abs(data) < 1e5)).all(axis=0)
        varies = (np.abs(np.diff(data, axis=0)) > 1e-3).sum(axis=0) > args.count // 2
        good = sane & varies & (np.abs(data).max(axis=0) > 1)
    print("frames", frames[0], frames[-1], "varying words", int(good.sum()))
    rows = []
    for a in np.flatnonzero(good[:-2] & good[2:]):
        p = data[:, [a, a + 2]].astype(float)
        step = np.hypot(*np.diff(p, axis=0).T) / args.every * 50  # m/s when units are metres and the game runs at 50 Hz
        jerk = np.abs(np.diff(step)).max()
        if 3 < step[-1] < 80 and step[0] < step[-1] / 2 and jerk < step[-1] / 4:
            rows.append((jerk / step[-1], a, step[-1]))
    rows.sort()
    print(len(rows), "candidates")
    for score, a, speed in rows[:60]:
        at = FIRST + 4 * int(a)
        print(f"{at:08X} end speed {speed:6.2f} roughness {score:.3f} first {np.round(data[0, a:a + 3], 2)} last {np.round(data[-1, a:a + 3], 2)}")
    np.savez(args.folder / "track.npz", frames=frames, at=[FIRST + 4 * int(r[1]) for r in rows],
             values=np.array([data[:, r[1]:r[1] + 3] for r in rows]))


if __name__ == "__main__":
    main()
