"""Other end of the PS2_DRIVE hook (patches/test-driver.patch): read guest memory and set the pad once per frame.

Every wait has a time limit, so a runner that never starts or stops answering cannot hold a queue slot.
"""
import os
from pathlib import Path
import select
import struct
import time

BUTTONS = {name: 1 << bit for bit, name in enumerate(
    "select l3 r3 start up right down left l2 r2 l1 r1 triangle circle cross square".split())}
CROSS, SQUARE = BUTTONS["cross"], BUTTONS["square"]


class Hook:
    def __init__(self, folder, limit=120):
        self.folder, self.limit = Path(folder), limit
        # Read end first and without blocking; the write end only opens once the runner reads.
        self.replies = os.open(self.folder / "replies", os.O_RDONLY | os.O_NONBLOCK)
        until = time.monotonic() + limit
        while True:
            try:
                self.commands = os.open(self.folder / "commands", os.O_WRONLY | os.O_NONBLOCK)
                break
            except OSError:
                if time.monotonic() > until:
                    raise SystemExit("The runner never opened the command pipe")
                time.sleep(0.05)
        os.set_blocking(self.commands, True)
        self.inputs = open(self.folder / "driver.inputs", "w")
        self.held = None

    def take(self, size):
        data = bytearray()
        until = time.monotonic() + self.limit
        while len(data) < size:
            if not select.select([self.replies], [], [], max(0, until - time.monotonic()))[0]:
                raise SystemExit("The runner stopped answering")
            part = os.read(self.replies, min(size - len(data), 1 << 20))
            if not part:
                if not data and time.monotonic() < until and self.held is None:
                    time.sleep(0.02)  # nobody has opened the other end yet
                    continue
                return None
            data += part
        return bytes(data)

    def frame(self):
        """Number of the frame that waits for its pad, or None when the run is over."""
        data = self.take(8)
        return struct.unpack("<Q", data)[0] if data else None

    def read(self, address, size):
        os.write(self.commands, b"R" + struct.pack("<II", address, size))
        return self.take(size)

    def floats(self, address, count):
        return struct.unpack(f"<{count}f", self.read(address, 4 * count))

    def pad(self, frame, buttons=0, stick=128, brake=0):
        os.write(self.commands, b"G" + struct.pack("<HBB", buttons, stick, brake))
        if (buttons, stick) != self.held:
            self.held = buttons, stick
            self.inputs.write(f"{frame} {buttons} {stick}\n")
            self.inputs.flush()


def plain_inputs(path, end):
    """The runner's --press and --axis options for a recorded driver.inputs, so a race replays without the hook."""
    rows = [tuple(map(int, line.split())) for line in Path(path).read_text().splitlines()]
    options, down = [], {}
    for (frame, buttons, stick), after in zip(rows, [r[0] for r in rows[1:]] + [end]):
        for name, bit in BUTTONS.items():
            if buttons & bit:
                down.setdefault(name, frame)
            elif name in down:
                start = down.pop(name)
                options.append(f"{start}:{name}:{frame - start}")
        if stick != 128:
            options.append(f"{frame}:lx:{stick}:{after - frame}")
    options += [f"{start}:{name}:{end - start}" for name, start in down.items()]
    return options
