"""Identify a Kaido Battle 2 / Kaido Racer DVD from its contents.

Prints one JSON object. Exits 2 with a reason for any other game. The image is
only read; hashes are reported, never used as an allowlist.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import sys

ROOT = Path(__file__).resolve().parents[1]
# Boot IDs are candidates for recognition, not a statement that an edition works.
EDITIONS = {"SLPM-65514": ("Japan", "NTSC"), "SLES-53191": ("Europe", "PAL")}
LIMIT = 32 << 20


def read(image, entry, size=None):
    _, _, sector, length = entry
    size = length if size is None else min(size, length)
    if sector < 0 or sector * 2048 + length > image.size:
        raise ValueError(f"{entry[0]} extends beyond the image")
    image.file.seek(sector * 2048)
    data = image.file.read(size)
    if len(data) != size:
        raise ValueError(f"{entry[0]} is truncated")
    return data


def is_ee(data):
    # Little-endian MIPS executable with the R5900 machine flag.
    return (len(data) >= 52 and data[:6] == b"\x7fELF\x01\x01"
            and struct.unpack_from("<HH", data, 16) == (2, 8)
            and struct.unpack_from("<I", data, 36)[0] & 0x00FF0000 == 0x00920000)


def identify(image, details=False):
    files = {}
    for entry in image.files():
        name = entry[0].upper()
        if name in files:
            raise ValueError(f"Ambiguous disc entry {name}")
        files[name] = entry
    if "SYSTEM.CNF" not in files:
        raise ValueError("No SYSTEM.CNF")
    fields = {}
    for line in read(image, files["SYSTEM.CNF"], 4096).decode("ascii", "replace").splitlines():
        key, separator, value = line.partition("=")
        if separator:
            fields[key.strip().upper()] = value.strip()
    boot = re.fullmatch(r"cdrom0:[\\/]([^\\/;]+)(?:;1)?", fields.get("BOOT2", ""), re.I)
    if not boot or boot[1].upper() not in files:
        raise ValueError(f"No usable boot program: {fields.get('BOOT2')!r}")
    program = boot[1].upper()
    code = re.fullmatch(r"([A-Z]{4})_(\d{3})\.(\d{2})", program)
    if not code:
        raise ValueError(f"Custom boot loader {program}")
    serial = f"{code[1]}-{code[2]}{code[3]}"
    if serial not in EDITIONS:
        raise ValueError(f"{serial} is not Kaido Battle 2 / Kaido Racer")
    if files[program][3] > LIMIT:
        raise ValueError(f"{program} has an unexpected length")
    elf = read(image, files[program])
    if not is_ee(elf):
        raise ValueError(f"{program} is not an EE executable")
    region, video = EDITIONS[serial]
    result = {"serial": serial, "region": region, "program": program,
              "version": fields.get("VER", "unknown"),
              "video": fields.get("VMODE", video).upper(), "expected_video": video,
              "elf_size": len(elf), "elf_sha256": hashlib.sha256(elf).hexdigest()}
    if details:
        result["image_size"] = image.size
        result["file_count"] = len(files)
        result["files"] = [[n, e[3]] for n, e in sorted(files.items())]
        result["programs"] = {n: hashlib.sha256(read(image, e)).hexdigest() for n, e in sorted(files.items())
                              if n != program and 52 <= e[3] <= LIMIT and is_ee(read(image, e, 64))}
        result["modules"] = {n: hashlib.sha256(read(image, e)).hexdigest() for n, e in sorted(files.items())
                             if ".IRX" in n and e[3] <= LIMIT}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iso", type=Path)
    parser.add_argument("--backend", type=Path, default=ROOT / "local/backend")
    parser.add_argument("--details", action="store_true", help="also list files, extra programs and IOP modules")
    args = parser.parse_args()
    sys.path.insert(0, str(args.backend.resolve() / "scripts"))
    from disc import Image
    try:
        image = Image(args.iso)
        with image.file:
            print(json.dumps(identify(image, args.details), indent=1))
    except (OSError, ValueError, struct.error) as error:
        parser.exit(2, f"Disc not accepted: {error}\n")


if __name__ == "__main__":
    main()
