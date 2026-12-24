"""Test driver: hold Cross and Square at given pressures and log the car's speed (started by tools/probe.py --driver pedals.py).

Idea and command from the Enthusia port's tools/pedals.py. --set FRAME:THROTTLE:BRAKE holds pressures from 0 to 255 from that frame on;
the stick stays centred. Writes speed.txt: frame, throttle, brake, metres per second."""
import argparse
import math
import os
from pathlib import Path
import struct

from hook import CROSS, SQUARE, Hook
from pilot import CAR, RATE


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--set", action="append", default=[], metavar="FRAME:THROTTLE:BRAKE")
    args = parser.parse_args()
    schedule = sorted(tuple(map(int, entry.split(":"))) for entry in args.set)
    hook, last = Hook(args.folder), None
    with open(args.folder / "speed.txt", "w") as log:
        while (frame := hook.frame()) is not None:
            place = hook.floats(CAR, 3)
            speed = math.dist(place, last) * RATE if last else 0.0
            last = place
            throttle, brake = next(((t, b) for f, t, b in reversed(schedule) if frame >= f), (0, 0))
            log.write(f"{frame} {throttle} {brake} {speed:.3f}\n")
            if throttle:
                os.write(hook.commands, b"P" + struct.pack("<BB", 14, throttle))
            hook.pad(frame, (CROSS if throttle else 0) | (SQUARE if brake else 0), 128, brake)


if __name__ == "__main__":
    main()
