"""The first setup with the finished program as a browser saves it, up to the first step of the compiler. No game data.

    windows_first_setup.py PROGRAM WORK     (needs about 300 MB from the sites of the build tools)

Windows marks a file from a browser. In other ports of mine .NET then refused to load the program's own check of the tools, and the first setup stopped
there. This port has no such step, and this keeps it so. The program runs as RecompLauncher starts it (--prepare) and as a double-click does it: without any
option, with the disc image chosen before. The disc is made up: its program returns at once. WORK/data/cache/portable has the build tools afterwards.
On Linux, with the AppImage or AppRun, only the way is tested, not the mark. Idea and mark from the check of my Rally Evolved port (Check-FinishedExe.py).
"""
import os
from pathlib import Path
import re
import shutil
import signal
import struct
import subprocess
import sys
import threading

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "tools")]
from test_tools import sectors  # noqa: E402

WINDOWS = os.name == "nt"
COMPILER = re.compile(r"progress 0\.\d+ (Building the translator|Compiling the game), [1-9]")


def made_up_disc(path):
    code = struct.pack("<4I", 0x03E00008, 0, 0, 0)  # jr ra
    header = struct.pack("<16sHHIIIIIHHHHHH", b"\x7fELF\x01\x01\x01", 2, 8, 1, 0x100000, 52, 0, 0x20924001, 52, 32, 1, 40, 0, 0)
    program = struct.pack("<8I", 1, 0x80, 0x100000, 0x100000, len(code), len(code), 5, 0x80)
    path.write_bytes(b"".join(sectors(elf=(header + program).ljust(0x80, b"\0") + code)))


def home():
    """Where a start by double-click keeps everything."""
    if WINDOWS:
        import ctypes
        folder = ctypes.create_unicode_buffer(260)
        ctypes.windll.shell32.SHGetFolderPathW(None, 0x1C, None, 0, folder)  # as .NET asks, not from the environment
        return Path(folder.value) / "KaidoRacerRecomp"
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "KaidoRacerRecomp"


def end(process):
    if WINDOWS:
        subprocess.run([Path(os.environ["SystemRoot"]) / "System32/taskkill.exe", "/PID", str(process.pid), "/T", "/F"], stdin=subprocess.DEVNULL, capture_output=True)
    else:
        os.killpg(process.pid, signal.SIGKILL)


def first_step(name, command, data, limit=1500):
    """Start it and end it with everything behind it at the compiler's first step, which must have left a compiled file below DATA: the step is counted, too,
    when it fails, and ending the others makes them say FAILED. A message box that waits for a click runs into the limit."""
    process = subprocess.Popen(command, cwd=command[0].parent, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                               errors="replace", start_new_session=not WINDOWS)
    watch = threading.Timer(limit, end, [process])
    watch.start()
    reached = False
    for line in process.stdout:
        print(f"  {line.rstrip()}", flush=True)
        if not reached and COMPILER.search(line):
            reached = True
            end(process)
    process.wait()
    watch.cancel()
    made = [f.name for f in data.glob("cache/setup/*/build/**/*.cpp.o*") if f.suffix in (".o", ".obj") and f.stat().st_size]
    said = f"the compiler made {', '.join(made)}" if made else "the first step of the compiler failed" if reached else f"ended with {process.returncode} before the compiler"
    print(f"{'ok   ' if reached and made else 'WRONG'} {name}: {said}", flush=True)
    return reached and bool(made)


def main():
    program, work = (Path(a).resolve() for a in sys.argv[1:])
    if home().exists():
        sys.exit(f"{home()} is there already; this test must not touch a real installation")
    marked, image, data = work / "downloaded" / program.name, work / "made-up disc.iso", work / "data"
    marked.parent.mkdir(parents=True)
    shutil.copy(program, marked)
    if WINDOWS:
        with open(f"{marked}:Zone.Identifier", "w") as mark:
            mark.write("[ZoneTransfer]\nZoneId=3\n")
        with open(f"{marked}:Zone.Identifier") as mark:
            print(f"the mark on the program: {mark.read().split()}")
    made_up_disc(image)
    good = first_step("--prepare, as RecompLauncher starts it", [marked, "--prepare", "--disc", image, "--data-dir", data], data)
    try:
        home().mkdir(parents=True)
        (home() / "disc.txt").write_text(f"{image}\n")
        if (data / "cache/portable").exists():
            shutil.copytree(data / "cache/portable", home() / "cache/portable")  # not 300 MB once more
        good &= first_step("without options, as a double-click does it", [marked], home())
    finally:
        shutil.rmtree(home(), ignore_errors=True)  # made by this test, see above
    sys.exit(not good)


if __name__ == "__main__":
    main()
