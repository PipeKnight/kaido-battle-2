"""Deterministic bounded run: fixed clock, scripted pad, captures and SHA-256 list.

Fails if the guest halts early, reaches untranslated code or draws only uniform
pictures. The software renderer is the default so that captures do not depend on
a GPU driver.
"""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import view

CLOCK = "1700000000"


def summarize(folder, frames, allow_misses=False, pictures=True):
    log = (folder / "run.log").read_text(errors="replace")
    stop = re.search(r"\[ee\] stopped after (\d+) frames, (\d+) cycles: ([^\r\n]+)", log)
    if not stop or int(stop[1]) != frames or stop[3] != "frame limit reached":
        raise SystemExit(f"Unexpected halt: {stop[0] if stop else 'no stop line'}; see {folder / 'run.log'}")
    misses = (folder / "misses.txt")
    count = len(set(misses.read_text().split())) if misses.exists() else 0
    if count and not allow_misses:
        raise SystemExit(f"{count} untranslated entries; see {misses}")
    lines, varied = [], 0
    for path in sorted(folder.glob("frame_*.ppm")):
        data = path.read_bytes()
        head = re.match(rb"P6\n(\d+) (\d+)\n255\n", data)
        if not head or len(data) - head.end() != 3 * int(head[1]) * int(head[2]):
            raise SystemExit(f"Invalid capture {path.name}")
        pixels = data[head.end():]
        varied += pixels != pixels[:3] * (len(pixels) // 3)
        lines.append(f"{hashlib.sha256(data).hexdigest()}  {path.name}\n")
    (folder / "SHA256SUMS").write_text("".join(lines))
    print(f"{frames} frames, {stop[2]} cycles, {len(lines)} captures ({varied} non-uniform), {count} misses")
    if pictures and lines and not varied:
        raise SystemExit("Every capture is a single colour")
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runner", type=Path)
    parser.add_argument("iso", type=Path)
    parser.add_argument("game", type=Path, help="prepared game folder")
    parser.add_argument("out", type=Path, help="new output folder")
    parser.add_argument("--frames", type=int, required=True)
    parser.add_argument("--inputs", type=Path, help="text file of FRAME:BUTTON:HOLD or FRAME:AXIS:VALUE:HOLD")
    parser.add_argument("--replay", type=Path, help="driver.inputs of an earlier run, replayed as plain pad input")
    parser.add_argument("--driver", help="program in tools/ that plays through the PS2_DRIVE hook")
    parser.add_argument("--driver-args", default="", help="its options, as one string")
    parser.add_argument("--at", type=int, nargs="*", default=[])
    parser.add_argument("--every", type=int)
    parser.add_argument("--card", type=Path, help="copy this memory card into the run")
    parser.add_argument("--load-state", type=Path)
    parser.add_argument("--save-state", help="FRAME:FILE, passed to the runner")
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--allow-misses", action="store_true")
    parser.add_argument("--renderer", default="soft", choices=("soft", "gpu"))
    parser.add_argument("--timeout", type=int, default=1500, help="seconds")
    parser.add_argument("--squeeze", type=float, help="width of the 3D view, see tools/view.py: 0.75 is what --widescreen of the program sets")
    parser.add_argument("--set", action="append", default=[], metavar="PS2_NAME=VALUE")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True)
    card = out / "card.ps2"
    if args.card:
        shutil.copyfile(args.card, card)
    # The setup changes the program (sixty.py). Without its name the runner takes the one on the disc, and the game then starts in 60 Hz.
    program = [f.resolve() for f in args.game.iterdir() if re.fullmatch(r"[A-Z]{4}_\d{3}\.\d{2}", f.name)]
    command = [args.runner.resolve(), *program, "--disc", args.iso.resolve(), "--game-dir", args.game.resolve(),
               "--memcard", card, "--frames", str(args.frames), "--frames-dir", out,
               "--misses", out / "misses.txt", "--rtc", CLOCK, "--no-record"]
    for frame in args.at:
        command += ["--frame-at", str(frame)]
    if args.every:
        command += ["--frame-every", str(args.every)]
    for token in args.inputs.read_text().split("\n") if args.inputs else []:
        for item in token.split("#")[0].split():
            command += ["--press" if item.count(":") == 2 else "--axis", item]
    if args.replay:
        sys.path.insert(0, str(Path(__file__).parent))
        from hook import plain_inputs
        for item in plain_inputs(args.replay, args.frames):
            command += ["--press" if item.count(":") == 2 else "--axis", item]
    if args.squeeze:
        (out / "view.txt").write_text(view.values(args.squeeze))
        command += ["--patches", out / "view.txt", *(["--widescreen"] if args.squeeze != view.ORIGINAL else [])]
    if args.load_state:
        command += ["--load-state", args.load_state.resolve()]
    if args.save_state:
        command += ["--save-state", args.save_state]
    env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
    env["PS2_GS"] = args.renderer
    env.update(item.split("=", 1) for item in args.set)
    driver = None
    if args.driver:
        os.mkfifo(out / "commands")
        os.mkfifo(out / "replies")
        env["PS2_DRIVE"] = str(out / "commands") + "," + str(out / "replies")
        driver = subprocess.Popen([sys.executable, "-B", Path(__file__).with_name(args.driver), out, *args.driver_args.split()])
    try:
        with (out / "run.log").open("wb") as log:
            code = subprocess.run(command, cwd=out, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=args.timeout).returncode
        if driver and driver.wait(60):
            raise SystemExit("The driver failed")
    finally:
        if driver and driver.poll() is None:
            driver.kill()
    if code:
        raise SystemExit(f"Runner exited with {code}; see {out / 'run.log'}")
    lines = summarize(out, args.frames, args.allow_misses, "PS2_TEST_DRAW_EVERY" not in env)
    if args.reference and sorted(args.reference.read_text().splitlines()) != sorted(l.rstrip() for l in lines):
        raise SystemExit(f"Captures differ from {args.reference}")


if __name__ == "__main__":
    main()
