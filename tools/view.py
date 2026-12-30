"""The width of the game's 3D view.

The game keeps four numbers that say how much a picture is squeezed sideways, 1.0 each: the view, reflections, the mirror and the weather. With 0.75
the picture holds a third more to the left and right and has the right shape on a 16:9 screen. The places in memory of the European disc,
version 1.02, come from the 16:9 patch by val in https://github.com/PCSX2/pcsx2_patches (SLES-53191_F7780E06.pnach).
"""
import struct

PLACES = 0x431190, 0x4322D0, 0x433410, 0x433F90
ORIGINAL, WIDE = 1.0, 0.75


def values(squeeze, place=1):
    """Lines for the runner's --patches, written again before every picture: a quick save made in the other format takes on this one."""
    number, = struct.unpack("<I", struct.pack("<f", squeeze))
    return "".join(f"{place} {address:x} 4 {number:x}\n" for address in PLACES)


def both():
    """The lines for 4:3 (place 3) and for 16:9 (place 4). The runner takes those of the format that is shown, so the F1 menu can switch it."""
    return values(ORIGINAL, 3) + values(WIDE, 4)
