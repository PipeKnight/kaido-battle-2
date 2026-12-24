"""Beam search for a high score: from saved states, try several driving styles, keep the best and go on from there.

Runs inside one queued job. The runner may skip drawing (PS2_TEST_DRAW_EVERY, patches/test-skip-draw.patch) because only the input is kept;
replay it with the normal runner before calling it a result.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import subprocess
import sys

STYLES = ["--grip 6.5", "--drift 15 --grip 7", "--drift 15 --grip 8", "--drift 10 --grip 8", "--drift 20 --grip 7.5",
          "--drift 12 --grip 9 --pause 45", "--drift 18 --grip 7 --pause 60"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runner", "iso", "game", "state", "inputs", "out"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--frame", type=int, required=True, help="frame of the first state")
    parser.add_argument("--points", required=True, help="address of the point total")
    parser.add_argument("--step", type=int, default=360)
    parser.add_argument("--beam", type=int, default=3)
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--last", type=int, default=1012, help="road index behind the last corner")
    parser.add_argument("--rounds", type=int, default=16)
    args = parser.parse_args()
    args.out.mkdir(parents=True)

    def run(task):
        node, style, frame, index = task
        folder = args.out / f"{frame}-{index}"
        end = frame + args.step
        command = [sys.executable, "-B", Path(__file__).with_name("probe.py"), args.runner, args.iso, args.game, folder,
                   "--frames", str(end + 1), "--load-state", node["state"], "--save-state", f"{end}:end.state", "--allow-misses",
                   "--driver", "pilot.py", "--driver-args", f"{style} --points {args.points} --finish 99999", "--set", "PS2_TEST_DRAW_EVERY=1000000"]
        done = subprocess.run([*map(str, command)], capture_output=True, text=True)
        lines = (folder / "pilot.txt").read_text().splitlines() if (folder / "pilot.txt").exists() else []
        last = re.search(r" at (\d+) .* v ([\d.]+) .*points (\d+)", lines[-1]) if lines else None
        if done.returncode or not last:
            print("failed", folder, (done.stdout + done.stderr)[-200:], flush=True)
            return None
        at, speed, points = int(last[1]), float(last[2]), int(last[3])
        rows = [line for line in (folder / "driver.inputs").read_text().splitlines() if int(line.split()[0]) <= end]
        return {"state": folder / "end.state", "at": at, "points": points, "score": points + 2 * at - (400 if speed < 3 else 0),
                "rows": node["rows"] + rows, "styles": node["styles"] + [style]}

    beam = [{"state": args.state, "rows": [r for r in args.inputs.read_text().splitlines() if r and int(r.split()[0]) <= args.frame],
             "styles": [], "at": 0, "points": 0, "score": 0}]
    frame = args.frame
    with ThreadPoolExecutor(args.jobs) as pool:
        for _ in range(args.rounds):
            tasks = [(node, style, frame, f"{b}{s}") for b, node in enumerate(beam) for s, style in enumerate(STYLES)]
            results = sorted(filter(None, pool.map(run, tasks)), key=lambda n: -n["score"])
            kept = []
            for node in results:  # do not keep twins
                if all((node["points"], node["at"]) != (k["points"], k["at"]) for k in kept):
                    kept.append(node)
            beam = kept[:args.beam]
            if not beam:
                raise SystemExit("No run survived")
            frame += args.step
            print(frame, " | ".join(f"{n['points']} pts at {n['at']} [{n['styles'][-1]}]" for n in beam), flush=True)
            (args.out / "best.inputs").write_text("\n".join(beam[0]["rows"]) + "\n")
            (args.out / "best.state").write_bytes(beam[0]["state"].read_bytes())
            (args.out / "best.txt").write_text(f"{frame} {beam[0]['points']}\n")
            for old in args.out.glob(f"{frame - 2 * args.step}-*/end.state"):
                old.unlink()
            if beam[0]["at"] >= args.last:
                break


if __name__ == "__main__":
    main()
