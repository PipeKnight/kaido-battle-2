"""Extend the entry list with function pointers the translator does not follow, and with misses reported by probes.

The boot program is one segment with code, data and microcode mixed. Only candidates inside a real code range are
accepted: a range is a run of "jr ra" instructions with gaps under 16 KiB and at least MINIMUM of them. A range that
writes the TLB is left out: it is the SDK kernel patch, copied to kernel memory and replaced by the runtime.
"""
import argparse
from pathlib import Path
import struct
import sys

GAP, MINIMUM = 0x4000, 20
JR_RA = 0x03E00008
TLBWI = 0x42000002


def segment(program):
    data = program.read_bytes()
    header = struct.unpack_from("<I", data, 28)[0]
    offset, base, _, size = struct.unpack_from("<4I", data, header + 4)
    return base, struct.unpack_from(f"<{size // 4}I", data, offset)


def code_ranges(base, words):
    ranges = []
    for at in (base + 4 * i for i, word in enumerate(words) if word == JR_RA):
        if ranges and at - ranges[-1][1] <= GAP:
            ranges[-1][1:] = [at, ranges[-1][2] + 1]
        else:
            ranges.append([at, at, 1])
    result = []
    for first, last, count in ranges:
        if count >= MINIMUM:
            # The first function starts before its return: walk back to the padding or data in front of it.
            i = (first - base) // 4
            while i and words[i - 1] != 0:
                i -= 1
            if TLBWI not in words[i:(last - base) // 4]:
                result.append((base + 4 * i, last + 8))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scripts", type=Path, help="scripts/ of AlexWooz/gt4-staticrecomp at fa4ce44e")
    parser.add_argument("program", type=Path)
    parser.add_argument("generated", type=Path)
    parser.add_argument("entries", type=Path, help="list to extend")
    parser.add_argument("--misses", type=Path, nargs="*", default=[])
    args = parser.parse_args()
    sys.path.insert(0, str(args.scripts.resolve()))
    import spec2_entry_seeds as seeds
    base, words = segment(args.program)
    ranges = code_ranges(base, words)
    print("code ranges", ", ".join(f"{a:#x}-{b:#x}" for a, b in ranges))
    inside = lambda pc: any(a <= pc < b for a, b in ranges)
    registered = seeds.ledger.translated_entries(args.generated)
    # Constructor and callback tables point at functions; a function follows padding or the delay slot of a return.
    pointers = set()
    for word in set(words):
        if word % 4 == 0 and word not in registered and inside(word):
            i = (word - base) // 4
            j = i - 1
            while words[j] == 0 and i - j < 5:
                j -= 1
            if words[i] and (words[i - 2] == JR_RA or words[j - 1] == JR_RA or words[j] == JR_RA or (word % 16 == 0 and i - j == 5)):
                pointers.add(word)
    candidates = set(seeds.collect(args.program, args.generated)["candidates"])
    known = {int(t, 16) for t in args.entries.read_text().split()} if args.entries.exists() else set()
    found = {pc for pc in candidates if inside(pc)} | pointers
    missed = {int(t, 16) for path in args.misses if path.exists() for t in path.read_text().split()}
    result = known | found | missed
    args.entries.write_text("".join(f"{pc:x}\n" for pc in sorted(result)))
    print(f"{len(found)} from the scan ({len(pointers)} from pointer tables, {len(candidates - found)} outside code left out), "
          f"{len(missed - found)} from probes only, {len(result - known)} new, {len(result)} in all")


if __name__ == "__main__":
    main()
