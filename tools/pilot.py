"""Drive a course along the road line the game keeps in memory. Started by probe.py --driver through the PS2_DRIVE hook.

It only reads the car position and the road, and answers with ordinary pad input, which hook.py records for a replay
without this program. Addresses belong to the European disc, SLES_531.91 v1.02.
"""
import argparse
from array import array
import json
import math
from pathlib import Path
import struct

from hook import BUTTONS, CROSS, SQUARE, Hook

CAR = 0x004365B0  # x, y, z in metres
FRONT, REAR = 0x01EEB020, 0x01EEB2A0  # left wheels; the line between them is where the car points
CARS = 0x0036F358  # holds the address of the list of cars: the player's first, then the rival's (name from Kaido-Decomp-Racer)
PLACE = 0x110  # x, y, z inside a car
HANDBRAKE = BUTTONS["r2"]
RATE = 60  # the game advances 1/60 s per frame, in the 50 Hz mode too
STEP = 2.5  # metres between road points
# Course sections: address of the first centre point, records of 32 bytes starting with x, y, z, number of points.
COURSES = {"hakone-down": [(0x00B8C348, 565, True), (0x00B7DB8C, 740, True)]}
COURSES["hakone-night"] = [*COURSES["hakone-down"], (0x00B73790, 524, True)]  # night battles start later and go further


def road(hook, name):
    points = []
    for address, count, backwards in COURSES[name]:
        data = hook.read(address, 32 * count)
        part = [struct.unpack_from("<3f", data, 32 * i) for i in range(count)]
        # a night battle leaves the outermost records of a section empty
        points += [(p[0], p[2]) for p in (reversed(part) if backwards else part) if math.isfinite(p[0]) and math.isfinite(p[2])]
    gaps = [math.dist(a, b) for a, b in zip(points, points[1:])]
    if not all(0.5 < g < 8 for g in gaps):  # 7.5 m where two sections meet without their empty records
        raise SystemExit(f"The road is not where it was expected (steps {min(gaps):.1f} to {max(gaps):.1f} m)")
    return points


def angle(a, b):
    return math.atan2(b[1] - a[1], b[0] - a[0])


def cut_corners(centre, width):
    """The line of least bending that stays within WIDTH metres of the middle of the road."""
    line = [list(p) for p in centre]
    for _ in range(400 if width else 0):
        for i in range(2, len(line) - 2):
            a, b, c, d = line[i - 2], line[i - 1], line[i + 1], line[i + 2]
            x, z = ((4 * (b[k] + c[k]) - a[k] - d[k]) / 6 for k in (0, 1))
            off = math.hypot(x - centre[i][0], z - centre[i][1])
            if off > width:
                x, z = (m + (v - m) * width / off for m, v in zip(centre[i], (x, z)))
            line[i] = [x, z]
    return [tuple(p) for p in line]


def recorded(name, path, pace):
    """A line and speeds from the rival.txt of an earlier run (frame x z per line), joined to the road behind its end.

    The road in memory can end before the goal; the rival's line does not. With pace 0 the speeds come from the grip as on the road."""
    rows = [tuple(map(float, line.split())) for line in open(name)]
    line, speeds, last = [], [], None
    for i, (_, x, z) in enumerate(rows):
        if last and math.dist(last, (x, z)) < STEP:
            continue
        a, b = rows[max(0, i - 6)], rows[min(len(rows) - 1, i + 6)]
        line.append((x, z))
        speeds.append(math.dist(a[1:], b[1:]) * RATE / max(b[0] - a[0], 1) * pace)
        last = (x, z)
    speeds[:12] = [99.0] * min(12, len(speeds))  # pull away as fast as the car can
    if pace < 0:  # the road first, then the rival's line behind the end of the road
        near = min(range(len(line)), key=lambda i: math.dist(line[i], path[-1]))
        return path + line[near + 2:], []
    end = min(range(len(path)), key=lambda i: math.dist(path[i], line[-1]))
    return line + path[end + 2:], speeds if pace else []


def rival(hook):
    """Address of the second car, or 0."""
    cars = struct.unpack("<I", hook.read(CARS, 4))[0]
    car = struct.unpack("<I", hook.read(cars + 4, 4))[0] if 0x00100000 <= cars < 0x02000000 else 0
    return car if 0x00100000 <= car < 0x02000000 else 0


class Pilot:
    def __init__(self, path, args, speeds=()):
        self.path, self.a = path, args
        self.at = self.last = self.yaw = None
        self.slow = self.back = self.pull = self.rest = self.finished = 0
        self.nose = 0.0
        self.travel = 0.0
        n = len(path)
        span = 4
        bends = [0.0] * n
        for i in range(span, n - span):
            a, b, c = path[i - span], path[i], path[i + span]
            bends[i] = math.remainder(angle(b, c) - angle(a, b), math.tau) / max((math.dist(a, b) + math.dist(b, c)) / 2, 1)
        self.bends = bends
        low = args.hairpin or args.grip  # bends of 20 m radius and less; from 60 m on --grip counts, between them a mix
        grip = [low + (args.grip - low) * max(0, min(1, (1 / max(abs(b), 1e-4) - 20) / 40)) for b in bends]
        self.limit = [min(args.top, math.sqrt(g / abs(b))) if abs(b) > 1e-4 else args.top for g, b in zip(grip, bends)]
        for i in range(n - 2, -1, -1):  # brake early enough for what follows
            self.limit[i] = min(self.limit[i], math.sqrt(self.limit[i + 1] ** 2 + 2 * args.brake * STEP))
        self.limit[:len(speeds)] = speeds

    def step(self, me):
        a, path = self.a, self.path
        if self.last is None:
            self.last = me
            self.at = min(range(len(path)), key=lambda i: math.dist(path[i], me))
            return CROSS, 128, 0.0, 0.0
        vx, vz = (me[0] - self.last[0]) * RATE, (me[1] - self.last[1]) * RATE
        self.last = me
        v = math.hypot(vx, vz)
        self.travel += v / RATE
        self.at = min(range(max(0, self.at - 3), min(len(path), self.at + 12)), key=lambda i: math.dist(path[i], me))
        i = self.at
        heading = math.atan2(vz, vx) if v > 2 else self.yaw if self.yaw is not None else angle(path[i], path[min(i + 2, len(path) - 1)])
        turn = math.remainder(heading - self.yaw, math.tau) * RATE if self.yaw is not None else 0.0
        self.yaw = heading
        side = math.sin(math.atan2(me[1] - path[i][1], me[0] - path[i][0]) - angle(path[i], path[min(i + 1, len(path) - 1)])) * math.dist(path[i], me)
        target = path[min(len(path) - 1, i + max(2, round((a.near + a.ahead * v) / STEP)))]
        distance = math.dist(me, target)
        error = math.remainder(angle(me, target) - heading, math.tau)
        want = 2 * v * math.sin(error) / max(distance, 1)  # yaw rate that leads through the target point
        steer = a.gain * (want + a.damp * (want - turn)) / max(v, 5) * 10
        if a.drift:
            bend = self.bends[min(len(path) - 1, i + round((2 + 0.25 * v) / STEP))]
            slip = math.degrees(math.remainder(self.nose - heading, math.tau)) if v > 4 else 0
            self.pull, self.rest = max(0, self.pull - 1), max(0, self.rest - 1)
            if abs(bend) > a.tight and v > 9 and abs(slip) < a.slip and not self.rest:
                self.pull, self.rest = a.drift, a.drift + a.pause
            if self.pull:
                return HANDBRAKE | (CROSS if a.power else 0), 128 + int(math.copysign(127, bend)), v, side
        limit = self.limit[min(len(path) - 1, i + round(v * 0.25 / STEP))]
        if self.finished or (v < 0.3 and self.travel > a.finish):
            self.finished += 1  # result screens: three taps, then leave the menu alone
            return (CROSS if self.finished % 150 < 6 and 150 <= self.finished < 600 else 0), 128, v, side
        if self.back:
            self.back -= 1
            return SQUARE, 128 - int(100 * math.copysign(1, error)), v, side
        self.slow = self.slow + 1 if v < 1.5 and self.travel > 10 else 0
        if self.slow > 90:
            self.slow, self.back = 0, 90
        stick = max(0, min(255, round(128 + 127 * max(-1, min(1, steer)))))
        buttons = SQUARE if v > limit + 1.5 else CROSS if v < limit else 0
        return buttons, stick, v, side


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--course", choices=COURSES, default="hakone-down")
    parser.add_argument("--grip", type=float, default=7.0, help="cornering, m/s2")
    parser.add_argument("--hairpin", type=float, default=0, help="cornering in tight bends, m/s2; 0: the same as --grip")
    parser.add_argument("--brake", type=float, default=5.0, help="braking, m/s2")
    parser.add_argument("--top", type=float, default=40, help="speed limit, m/s")
    parser.add_argument("--near", type=float, default=4.0, help="look ahead, metres")
    parser.add_argument("--ahead", type=float, default=0.45, help="look ahead, seconds")
    parser.add_argument("--gain", type=float, default=1.6, help="stick per yaw rate")
    parser.add_argument("--damp", type=float, default=0.5)
    parser.add_argument("--drift", type=int, default=0, help="handbrake pulls in corners, frames each")
    parser.add_argument("--pause", type=int, default=30, help="frames between pulls")
    parser.add_argument("--tight", type=float, default=0.02, help="bend that counts as a corner, 1/m")
    parser.add_argument("--slip", type=float, default=10, help="pull again below this slip angle")
    parser.add_argument("--power", action="store_true", help="accelerate while pulling")
    parser.add_argument("--finish", type=float, default=1000, help="metres after which a standstill means the goal")
    parser.add_argument("--points", type=lambda t: int(t, 0), help="address of the point total, for the log")
    parser.add_argument("--score", help="BEFORE:AFTER:VALUE, list words that go from 0 to VALUE between two frames")
    parser.add_argument("--hold", default="", help="BUTTONS:FIRST:LAST[:STICK], joined buttons with +, for trying controls")
    parser.add_argument("--rival", action="store_true", help="write the rival's place in every frame to rival.txt and log the gap")
    parser.add_argument("--line", help="drive the line and speeds of this rival.txt instead of the middle of the road")
    parser.add_argument("--pace", type=float, default=1.0, help="factor for the speeds of --line; 0: choose them from --grip; -1: use the line only behind the end of the road")
    parser.add_argument("--cut", type=float, default=0, help="leave the middle of the road by up to this many metres to cut corners")
    parser.add_argument("--wait", action="store_true", help="leave the pad alone until the race is loaded; start over when the car is moved")
    parser.add_argument("--stop", type=int, default=10**9, help="let go of the pad from this frame on")
    args = parser.parse_args()
    hook = Hook(args.folder)
    pilot = None
    held, first, last, forced = (args.hold.split(":") + [""])[:4] if args.hold else ("", 0, -1, "")
    held = sum(BUTTONS[b] for b in held.split("+") if b)
    with open(args.folder / "pilot.txt", "w") as log:
        while (frame := hook.frame()) is not None:
            if pilot is None:
                try:
                    path = cut_corners(road(hook, args.course), args.cut)
                    other = rival(hook) if args.rival else 0
                    if args.rival and not other:
                        raise SystemExit("There is no rival")
                except SystemExit:
                    if not args.wait:
                        raise
                    hook.pad(frame)
                    continue
                pilot = Pilot(*((lambda line, speeds: (line, args, speeds))(*recorded(args.line, path, args.pace)) if args.line else (path, args)))
                trace = open(args.folder / "rival.txt", "w") if other else None
            x, y, z = hook.floats(CAR, 3)
            if args.wait and pilot.last and math.dist(pilot.last, (x, z)) > 5:  # placed on another road or at the start
                pilot = None
                hook.pad(frame)
                continue
            gap = ""
            if other:
                rx, _, rz = hook.floats(other + PLACE, 3)
                trace.write(f"{frame} {rx:.3f} {rz:.3f}\n")
                here, there = (min(range(len(path)), key=lambda i: math.dist(path[i], q)) for q in ((x, z), (rx, rz)))
                gap = f" gap {(here - there) * STEP:.0f}"
            points = struct.unpack("<I", hook.read(args.points, 4))[0] if args.points else 0
            front, rear = hook.floats(FRONT, 3), hook.floats(REAR, 3)
            nose = math.atan2(front[2] - rear[2], front[0] - rear[0])
            pilot.nose = nose
            buttons, stick, v, side = pilot.step((x, z))
            if args.score:
                first_at, second_at, value = map(int, args.score.split(":"))
                if frame in (first_at, second_at):
                    words = array("I", hook.read(0x00100000, 0x01F00000))
                    if frame == first_at:
                        zero = words
                    else:
                        as_float = struct.unpack("<I", struct.pack("<f", value))[0]
                        print("score words", [hex(0x00100000 + 4 * i) for i, w in enumerate(words) if w in (value, as_float) and zero[i] == 0])
            if frame >= args.stop:
                buttons, stick = 0, 128
            if int(first) <= frame <= int(last):
                buttons, stick = held, int(forced) if forced else stick
            hook.pad(frame, buttons, stick)
            if frame % 30 == 0:
                log.write(f"{frame} at {pilot.at} pos {x:.1f},{y:.1f},{z:.1f} v {v:.1f} limit {pilot.limit[pilot.at]:.1f} side {side:.1f} "
                          f"slip {math.degrees(math.remainder(nose - pilot.yaw, math.tau)) if pilot.yaw is not None else 0:.0f} "
                          f"stick {stick} buttons {buttons:04x} points {points}{gap}{' BACK' if pilot.back else ''}\n")
                log.flush()
    (args.folder / "pilot.json").write_text(json.dumps(vars(args), default=str))


if __name__ == "__main__":
    main()
