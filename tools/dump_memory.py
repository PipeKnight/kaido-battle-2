"""Save the guest memory of one frame as last.npy for find_road.py and print the car. Started by probe.py --driver."""
from pathlib import Path
import sys

import numpy as np

from hook import Hook
from pilot import CAR, FRONT, REAR

hook = Hook(Path(sys.argv[1]))
frame = hook.frame()
np.save(Path(sys.argv[1]) / "last.npy", np.frombuffer(hook.read(0x00100000, 0x01F00000), dtype=np.float32))
print(*(f"{v:.1f}" for v in hook.floats(CAR, 3)), "| wheels", hook.floats(FRONT, 3), hook.floats(REAR, 3))
while frame is not None:
    hook.pad(frame)
    frame = hook.frame()
