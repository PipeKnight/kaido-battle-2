"""Small VU microcode listing for reading recorded programs (games/NAME/vu1/*.bin).

usage: vudis.py FILE [FIRST LAST]    hex byte offsets
"""
from pathlib import Path
import struct
import sys

LOW = {0x00: "lq", 0x01: "sq", 0x04: "ilw", 0x05: "isw", 0x08: "iaddiu", 0x09: "isubiu", 0x10: "fceq", 0x11: "fcset",
       0x12: "fcand", 0x13: "fcor", 0x14: "fseq", 0x15: "fsset", 0x16: "fsand", 0x17: "fsor", 0x18: "fmeq", 0x1A: "fmand",
       0x1B: "fmor", 0x1C: "fcget", 0x20: "b", 0x21: "bal", 0x24: "jr", 0x25: "jalr", 0x28: "ibeq", 0x29: "ibne",
       0x2C: "ibltz", 0x2D: "ibgtz", 0x2E: "iblez", 0x2F: "ibgez"}
T3 = {(0x0C, 0): "move", (0x0C, 1): "mr32", (0x0D, 0): "lqi", (0x0D, 1): "sqi", (0x0D, 2): "lqd", (0x0D, 3): "sqd",
      (0x0E, 0): "div", (0x0E, 1): "sqrt", (0x0E, 2): "rsqrt", (0x0E, 3): "waitq", (0x0F, 0): "mtir", (0x0F, 1): "mfir",
      (0x0F, 2): "ilwr", (0x0F, 3): "iswr", (0x10, 0): "rnext", (0x10, 1): "rget", (0x10, 2): "rinit", (0x10, 3): "rxor",
      (0x19, 0): "mfp", (0x1A, 0): "xtop", (0x1A, 1): "xitop", (0x1B, 0): "xgkick"}
UP = {0x1C: "mulq", 0x1D: "maxi", 0x1E: "muli", 0x1F: "minii", 0x20: "addq", 0x21: "maddq", 0x22: "addi", 0x23: "maddi",
      0x24: "subq", 0x25: "msubq", 0x26: "subi", 0x27: "msubi", 0x28: "add", 0x29: "madd", 0x2A: "mul", 0x2B: "max",
      0x2C: "sub", 0x2D: "msub", 0x2E: "opmsub", 0x2F: "mini"}
BC = "add sub madd msub max mini mul".split()
ACC = {0: "addA", 1: "subA", 2: "maddA", 3: "msubA", 4: "itof", 5: "ftoi", 6: "mulA"}
WIDE = {(7, 0): "mulAq", (7, 1): "abs", (7, 2): "mulAi", (7, 3): "clip", (8, 0): "addAq", (8, 1): "maddAq",
        (8, 2): "addAi", (8, 3): "maddAi", (9, 0): "subAq", (9, 1): "msubAq", (9, 2): "subAi", (9, 3): "msubAi",
        (10, 0): "addA", (10, 1): "maddA", (10, 2): "mulA", (11, 0): "subA", (11, 1): "msubA", (11, 2): "opmulA",
        (11, 3): "nop"}


def fields(w):
    dest = "".join(c for i, c in enumerate("xyzw") if w >> (24 - i) & 1)
    return dest, w >> 16 & 31, w >> 11 & 31, w >> 6 & 31


def upper(w):
    dest, t, s, d = fields(w)
    op, sub = w & 63, w & 3
    bits = "".join(c for i, c in enumerate("IEMDT") if w >> (31 - i) & 1)
    if op < 0x3C:
        name = f"{BC[op >> 2]}{'xyzw'[sub]}" if op < 0x1C else UP.get(op, f"?{op:02x}")
        text = f"{name}.{dest} vf{d},vf{s},vf{t}"
    elif d in (4, 5):
        text = f"{ACC[d]}{(0, 4, 12, 15)[sub]}.{dest} vf{t},vf{s}"
    elif d in ACC:
        text = f"{ACC[d]}{'xyzw'[sub]}.{dest} vf{s},vf{t}"
    else:
        name = WIDE.get((d, sub), f"?{d}/{sub}")
        text = "nop" if name == "nop" else f"{name}.{dest} vf{t},vf{s}" if name == "abs" else f"{name}.{dest} vf{s},vf{t}"
    return text + (f" [{bits}]" if bits else "")


def lower(w, pc):
    op = w >> 25
    dest, t, s, d = fields(w)
    imm = (w & 0x7FF) - (0x800 if w & 0x400 else 0)
    if op == 0x40:
        f = w & 63
        if f == 0x32:
            return f"iaddi vi{t},vi{s},{(d ^ 16) - 16}"
        if f in (0x30, 0x31, 0x34, 0x35):
            return f"{ {0x30: 'iadd', 0x31: 'isub', 0x34: 'iand', 0x35: 'ior'}[f]} vi{d},vi{s},vi{t}"
        name = T3.get((d, sub := f & 3), f"?{d:02x}/{sub}")
        if name == "move" and not dest:
            return "nop"
        return f"{name}.{dest} t{t} s{s} fs{w >> 21 & 3} ft{w >> 23 & 3}"
    name = LOW.get(op, f"?{op:02x}")
    if op >= 0x20:
        return f"{name} vi{t},vi{s} -> {pc + 8 + imm * 8:04X}"
    if 0x10 <= op <= 0x13:
        return f"{name} {w & 0xFFFFFF:06X}"
    if op in (8, 9):
        return f"{name} vi{t},vi{s},{(w >> 10 & 0x7800) | w & 0x7FF:#x}"
    return f"{name}.{dest} t{t} s{s} {imm}"


def main():
    data = Path(sys.argv[1]).read_bytes()
    first, last = (int(a, 16) for a in sys.argv[2:4]) if len(sys.argv) > 3 else (0, len(data))
    for pc in range(first, min(last, len(data) - 7), 8):
        lo, up = struct.unpack_from("<II", data, pc)
        low = f"loi {struct.unpack('<f', data[pc:pc + 4])[0]:g}" if up >> 31 else lower(lo, pc)
        print(f"{pc:04X}  {upper(up):34} {low}")


if __name__ == "__main__":
    main()
