"""The first setup with the finished program as a browser saves it, up to the first step of the compiler. No game data.

    windows_first_setup.py PROGRAM WORK     (needs about 300 MB from the sites of the build tools)

Windows marks a file from a browser. In other ports of mine .NET then refused to load the program's own check of the tools, and the first setup stopped
there. This port has no such step, and this keeps it so. The program runs as RecompLauncher starts it (--prepare) and as a double-click does it: without any
option, with the disc image chosen before, and a click on "Start the game" in the start window. The disc is made up: its program returns at once. WORK/data/cache/portable has the build tools afterwards.
Then, on Windows, a build that is broken off twice in a folder with square brackets, where every start of the EXE runs a copy of CMake of its own: it has to go
on. (From my Rumble Racing port, 559d0dd.)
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
import tempfile
import threading
import time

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


def start_window(process, clicked, seconds=120):
    """Presses "Start the game" in the start window, as a player does, and notes that in CLICKED."""
    from windows_folder import parts, text, user, windows
    until = time.monotonic() + seconds
    while time.monotonic() < until and process.poll() is None:
        for window in windows(process.pid):
            inner = parts(window)
            button = next((part for part in inner if text(part) == "Start the game"), None)
            if button:
                time.sleep(0.5)
                user.PostMessageW(button, 0xF5, 0, 0)  # BM_CLICK
                clicked.append(window)
                return
        time.sleep(0.1)


def first_step(name, command, data, limit=1500, window=False):
    """Start it and end it with everything behind it at the compiler's first step, which must have left a compiled file below DATA: the step is counted, too,
    when it fails, and ending the others makes them say FAILED. A message box that waits for a click runs into the limit.
    WINDOW: the start window has to come up first, and is answered."""
    process = subprocess.Popen(command, cwd=command[0].parent, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                               errors="replace", start_new_session=not WINDOWS)
    watch = threading.Timer(limit, end, [process])
    watch.start()
    reached, clicked = False, []
    if window:
        threading.Thread(target=start_window, args=[process, clicked], daemon=True).start()
    for line in process.stdout:
        print(f"  {line.rstrip()}", flush=True)
        if not reached and COMPILER.search(line):
            reached = True
            end(process)
    process.wait()
    watch.cancel()
    made = [f.name for f in data.glob("cache/setup/*/build/**/*.cpp.o*") if f.suffix in (".o", ".obj") and f.stat().st_size]
    said = f"the compiler made {', '.join(made)}" if made else "the first step of the compiler failed" if reached else f"ended with {process.returncode} before the compiler"
    good = reached and bool(made) and (bool(clicked) or not window)
    print(f"{'ok   ' if good else 'WRONG'} {name}: {said}{'' if clicked or not window else '; the start window did not come up'}", flush=True)
    return good


# In the place of python.exe: with the folder of the EXE's tools it starts the real Python on BUILD. The installer asks it for its version.
STAND_IN = r"""using System; using System.Diagnostics; using System.IO;
class StandIn {
    static int Main(string[] args) {
        if (args[args.Length - 1] == "--version") { Console.WriteLine("Python, a stand-in"); return 0; }
        string tools = Path.GetDirectoryName(Array.Find(args, a => a.EndsWith("desktop.py"))), here = AppDomain.CurrentDomain.BaseDirectory;
        var start = new ProcessStartInfo(Path.Combine(here, "real.exe"), "-I -X utf8 -B \"" + Path.Combine(here, "broken off.py") + "\" \"" + tools + "\" " + Environment.GetEnvironmentVariable("TEST_OBJECTS"));
        start.UseShellExecute = false;
        using (var run = Process.Start(start)) { run.WaitForExit(); return run.ExitCode; }
    }
}"""
# Compiles the translator as the setup does, and breaks off once so many objects are there (0: goes on to the end).
BUILD = """import os, sys, time
from pathlib import Path
tools, objects, setup = Path(sys.argv[1]), int(sys.argv[2]), Path(os.environ["KAIDO_RACER_DATA"]) / "cache/setup"
sys.path.insert(0, str(tools))
import together
with together.started([sys.executable, "-I", "-X", "utf8", "-B", tools / "build.py", "--tools-only", "--work", setup / "broken off", "--downloads", setup / "downloads", "--jobs", "2"]) as part:
    while part.poll() is None:
        if objects and len(list((setup / "broken off/build/CMakeFiles").glob("*recomp.dir/**/*.obj"))) >= objects:
            sys.exit(77)
        time.sleep(0.05)
sys.exit(part.returncode)
"""


def broken_off(exe, data, folder, image):
    """The EXE and its own tools/build.py in "New place [2]", with a made-up step in the place of the setup. Returns what is wrong."""
    place, faults, seen = data.with_name("New place [2]"), [], {}

    def moved(source, target):
        for left in range(100, -1, -1):  # Windows may still hold a file of a program that has just ended
            try:
                return source.rename(target)
            except OSError:
                if not left:
                    raise
                time.sleep(0.2)
    moved(data, place)
    python, build = place / "cache/portable/python", place / "cache/setup/broken off/build"
    try:
        (folder / "StandIn.cs").write_text(STAND_IN)
        moved(python / "python.exe", python / "real.exe")
        csc = os.environ.get("CSC") or Path(os.environ["SystemRoot"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
        subprocess.run([csc, "/nologo", f"/out:{python / 'python.exe'}", folder / "StandIn.cs"], check=True)
        (python / "broken off.py").write_text(BUILD)
        for name, objects, expected in (("broken off", 2, 77), ("broken off again, its CMake is gone", 5, 77), ("to the end, its CMake is only half there", 0, 0)):
            done = subprocess.run([exe, "--prepare", "--disc", image, "--data-dir", place], env=dict(os.environ, TEST_OBJECTS=str(objects)), cwd=folder,
                                  stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", timeout=1200)
            kept = [file for file, when in seen.items() if file.is_file() and file.stat().st_mtime_ns == when]
            used = Path(re.search(r"^CMAKE_COMMAND:INTERNAL=(.+)$", (build / "CMakeCache.txt").read_text(encoding="utf-8"), re.M)[1])
            print(f"== {name}: exit {done.returncode}, {len(kept)} of {len(seen)} finished objects kept, CMake was {used}\n" + "\n".join(done.stdout.splitlines()[-12:]), flush=True)
            if done.returncode != expected:
                faults.append(f"{name}: exit {done.returncode} instead of {expected}")
                break
            if len(kept) < len(seen):
                faults.append(f"{name}: finished objects were compiled again")
            if "[" in str(used) or used.exists():
                faults.append(f"{name}: this test needs a CMake that is gone after the start: {used}")
                break
            log = (build / ".ninja_log").read_text(encoding="utf-8").splitlines()[1:]  # only what Ninja has finished
            seen = {file: file.stat().st_mtime_ns for file in (build / line.split("\t")[3] for line in log) if file.suffix == ".obj" and file.is_file()}
            if objects == 5:  # as after a start that was closed by force, when something has cleared up the temporary files since
                used.parent.mkdir(parents=True)
                shutil.copyfile(place / "cache/portable/cmake/bin/cmake.exe", used)
                half = used.parents[2]
        shutil.rmtree(half if "half" in locals() else folder / "nothing", ignore_errors=True)
        shutil.rmtree(build.parent, ignore_errors=True)
    finally:
        if (python / "real.exe").is_file():
            (python / "python.exe").unlink(missing_ok=True)
            moved(python / "real.exe", python / "python.exe")
        (python / "broken off.py").unlink(missing_ok=True)
        moved(place, data)
    return faults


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
        good &= first_step("without options, as a double-click does it", [marked], home(), window=WINDOWS)
    finally:
        shutil.rmtree(home(), ignore_errors=True)  # made by this test, see above
    if WINDOWS and good:
        with tempfile.TemporaryDirectory(prefix="bk", ignore_cleanup_errors=True) as folder:
            faults = broken_off(marked, data, Path(folder).resolve(), image)
        print("\n".join(faults) or "ok    a build that was broken off goes on", flush=True)
        good = not faults
    sys.exit(not good)


if __name__ == "__main__":
    main()
