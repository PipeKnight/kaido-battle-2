"""Start in 60 Hz: two places of the European program, version 1.02, that can be told so.

Every picture moves the game on by 1/60 s, so at 50 Hz it runs 17 % too slowly. It offers 60 Hz on its first menu only, at every start. Before the
program is translated, two places are changed to read a word from unused bytes behind its data. The words keep the disc's own behaviour; the runner
writes others at the start if the player wants 60 Hz (patches/start-sixty.patch). One translated game does both.

What to change comes from "Autoboot in PAL60" by Silent in https://github.com/PCSX2/pcsx2_patches (SLES-53191_F7780E06.pnach).
"""
import struct

BASE = 0x3766F0  # the program's register gp
MENU, MODE = 0x36EF60, 0x36EF64  # MENU: 2 asks as on the disc, 0 goes on; MODE: 1 is 50 Hz, 0 is 60 Hz


def load(register, address):
    return 0x8F800000 | register << 16 | address - BASE & 0xFFFF


# address: instruction or word on the disc, the new one
PLACES = {
    0x17BE94: (0x24040001, load(4, MODE)),  # the mode at the start: 50 Hz
    # the first menu, after it was drawn: go on if the player has chosen, and now also if the word says so
    0x2FD328: (0x00000000, 0x8F838D68),
    0x2FD32C: (0x8F838D68, 0x2402FFFF),
    0x2FD330: (0x2402FFFF, 0x8C640024),
    0x2FD334: (0x8C640024, 0x14820071),
    0x2FD338: (0x14820070, load(2, MENU)),
    0x2FD33C: (0x00000000, 0x1040006F),
    0x2FD340: (0x24020002, 0x0000202D),
    MENU: (0, 2),
    MODE: (0, 1),
}


def edited(elf):
    """The program with both places changed. Only for the version they were read in."""
    data = bytearray(elf)
    header, = struct.unpack_from("<I", data, 28)
    count, = struct.unpack_from("<H", data, 44)
    parts = [struct.unpack_from("<8I", data, header + 32 * n) for n in range(count)]
    for address, (old, new) in PLACES.items():
        at = next((address - start + offset for kind, offset, start, _, size, *_ in parts if kind == 1 and start <= address and address + 4 <= start + size), None)
        if at is None or struct.unpack_from("<I", data, at)[0] != old:
            raise ValueError(f"The program is another one than expected at {address:X}")
        struct.pack_into("<I", data, at, new)
    return bytes(data)


def words():
    """Lines for the runner's --sixty: written once, before the first instruction."""
    return "".join(f"0 {address:x} 4 0\n" for address in (MENU, MODE))


if __name__ == "__main__":
    print(__doc__)
