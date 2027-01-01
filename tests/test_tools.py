"""Checks of the disc reader and the player's options with made-up images. No game data."""
import argparse
import ast
import contextlib
import io
import json
import os
import re
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import desktop
import disc
import tidy


def record(name, lba, size, flags=0):
    data = bytearray(33 + len(name) + (len(name) + 1) % 2)
    data[0], data[25], data[32] = len(data), flags, len(name)
    struct.pack_into("<I4xI", data, 2, lba, size)
    data[33:33 + len(name)] = name
    return bytes(data)


def sectors(serial=b"SLES_531.91", elf=b"\x7fELF" + bytes(100), gap=0):
    """gap: sectors in front of SYSTEM.CNF, as if large files lay there. The directory then gives its size in bytes, not in whole sectors."""
    cnf = b"BOOT2 = cdrom0:\\" + serial + b";1\r\nVER = 1.01\r\nVMODE = PAL\r\n"
    volume = bytearray(2048)
    volume[:6] = b"\x01CD001"
    struct.pack_into("<I", volume, 80, 21 + gap)
    folder = record(b"\0", 18, 2048, 2) + record(b"\1", 18, 2048, 2) + record(b"SYSTEM.CNF;1", 19 + gap, len(cnf)) + record(serial + b";1", 20 + gap, len(elf))
    volume[156:156 + 34] = record(b"\0", 18, len(folder) if gap else 2048, 2)
    return [*[bytes(2048)] * 16, bytes(volume), bytes(2048), folder.ljust(2048, b"\0"), *[bytes(2048)] * gap, *(d.ljust(2048, b"\0") for d in (cnf, elf))]


class Discs(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="images [test] ")
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)

    def image(self, name, data, before=0, after=0):
        path = self.folder / name
        path.write_bytes(b"".join(b"\xAA" * before + s + b"\xBB" * after for s in data))
        return path

    def test_plain_and_raw_images_give_the_same_disc(self):
        plain = self.image("plain.iso", sectors())
        for name, before, after in (("mode2.bin", 24, 280), ("mode1.bin", 16, 288), ("sub.bin", 24, 376)):
            source = disc.Disc(self.image(name, sectors(), before, after))
            self.assertEqual(disc.identify(source)[:2], ("SLES-53191", "SLES_531.91"))
            info = disc.prepare(source, self.folder / name[:-4], source.file.name)
            self.assertEqual(Path(info["image"]).read_bytes(), plain.read_bytes())
            source.file.close()
        source = disc.Disc(plain)
        self.assertEqual(disc.prepare(source, self.folder / "game", plain)["image"], str(plain.resolve()))
        source.file.close()

    def test_the_made_up_disc_of_the_first_setup_is_accepted(self):
        import windows_first_setup
        path = self.folder / "made up.iso"
        windows_first_setup.made_up_disc(path)
        source = disc.Disc(path)
        self.assertEqual(disc.identify(source)[:2], ("SLES-53191", "SLES_531.91"))
        source.file.close()

    def test_other_and_damaged_images_are_refused(self):
        other = disc.Disc(self.image("other.iso", sectors(b"SLES_000.01")))
        with self.assertRaisesRegex(ValueError, "found SLES-00001"):
            disc.identify(other)
        other.file.close()
        with self.assertRaisesRegex(ValueError, "not a disc image that I can read"):
            disc.Disc(self.image("empty.iso", [bytes(2048)] * 20))
        short = disc.Disc(self.image("short.iso", sectors()[:20]))
        with self.assertRaisesRegex(ValueError, "truncated"):
            disc.identify(short)
        short.file.close()

    def test_a_cut_image_is_refused_and_a_trimmed_one_is_not(self):
        whole = sectors()
        whole[18] = (whole[18].rstrip(b"\0") + record(b"FILM.DAT;1", 21, 5000)).ljust(2048, b"\0")
        whole += [b"\x01" * 2048] * 3
        for name, data, before, after in (("whole.iso", whole, 0, 0), ("whole.bin", whole, 24, 280), ("padded.iso", whole + [bytes(2048)] * 9, 0, 0)):
            source = disc.Disc(self.image(name, data, before, after))
            self.assertEqual(disc.identify(source)[0], "SLES-53191")
            source.file.close()
        for name, data, before, after in (("cut.iso", whole[:-1], 0, 0), ("cut.bin", whole[:-1], 24, 280)):
            source = disc.Disc(self.image(name, data, before, after))
            with self.assertRaisesRegex(ValueError, "incomplete.*FILM.DAT"):
                disc.identify(source)
            source.file.close()


@contextlib.contextmanager
def unusable_input():
    """Windows: the standard input is a number that cannot be copied, as a launcher without a console can leave it. Error 50 if this process
    has a handle of a kind that Windows refuses to copy, otherwise error 6 with a number that belongs to nothing."""
    import _winapi
    import ctypes
    from ctypes import wintypes
    kernel, me, name = ctypes.WinDLL("kernel32"), _winapi.GetCurrentProcess(), wintypes.DWORD(-10)
    kernel.SetStdHandle.argtypes = [wintypes.DWORD, wintypes.HANDLE]
    kernel.GetStdHandle.argtypes = [wintypes.DWORD]
    kernel.GetStdHandle.restype = wintypes.HANDLE

    def refusal(handle):
        try:
            _winapi.CloseHandle(_winapi.DuplicateHandle(me, handle, me, 0, True, _winapi.DUPLICATE_SAME_ACCESS))
        except OSError as error:
            return error.winerror
    handle = next((h for h in range(4, 4000, 4) if refusal(h) == 50), 0x7FFFFFF0)
    before = kernel.GetStdHandle(name)
    kernel.SetStdHandle(name, handle)
    try:
        yield refusal(handle)
    finally:
        kernel.SetStdHandle(name, before)


class Input(unittest.TestCase):
    @unittest.skipUnless(os.name == "nt", "only Windows copies the input for a new program")
    def test_an_unusable_input_stops_neither_the_setup_nor_the_game(self):
        import build
        import together
        with tempfile.TemporaryDirectory() as temp:
            slot = Path(temp)
            (slot / "game").mkdir()
            (slot / "game/TEST.ELF").write_bytes(b"made up")
            args = argparse.Namespace(data_dir=slot / "data", api="auto", controls="classic", size=None, presentation="standard", vsync=None,
                                      scale=None, fullscreen=False, widescreen=False, no_card=True, frames=None, start_60hz=None)
            game = [sys.executable, "-I", "-c", "print('the game runs')"]

            def play():
                with mock.patch.object(desktop, "runner_command", return_value=game):
                    desktop.play(args, slot, {"program": "TEST.ELF"}, "disc.iso", sys.executable)
                self.assertIn("the game runs", next((args.data_dir / "logs").iterdir()).read_text())

            def part():
                with (slot / "part.log").open("wb") as log:
                    together.run(game, stdout=log)
            for name, start in (("version of the compiler", lambda: desktop.slot_for(slot, b"made up")), ("start of the game", play),
                                ("part of the setup", part), ("choice of the processor", lambda: build.best_cpu(sys.executable))):
                with self.subTest(name), mock.patch.dict(os.environ, CXX=sys.executable), contextlib.redirect_stdout(io.StringIO()):
                    with unusable_input() as code:
                        self.assertIn(code, (6, 50))
                        start()

    def test_the_builds_own_files_go_only_if_the_game_runs_without_them(self):
        with tempfile.TemporaryDirectory() as temp:
            slot, revision = Path(temp), "0123456789abcdef"
            built = [slot / n for n in ("generated/a.cpp", "src/runtime/a.cpp", "src-0123456789ab/a.cpp", "build/CMakeFiles/a.o", "build/libps2game.a", "build/.ninja_deps")]
            stay = [slot / n for n in (desktop.RUNNER, "build/SDL2.dll", "build/shaders-dx12/a.bin", "build/mine.cpp", "src-ffff/mine.txt", "vu/a.dll", "game/SLES_531.91")]
            for file in (*built, *stay):
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(file.name)

            def cut():
                raise KeyboardInterrupt  # ended by force in the middle

            def full():
                raise OSError("no space")
            for runs, after in ((lambda: False, built), (full, built), (cut, []), (lambda: not any(f.exists() for f in built), [])):
                with contextlib.suppress(KeyboardInterrupt):
                    self.assertEqual(tidy.build_files(slot, revision, runs), not after)
                self.assertEqual([f for f in built if f.exists()], after)
                self.assertEqual([f for f in stay if not f.exists() or f.read_text() != f.name], [])
            self.assertFalse((slot / "spare").exists() or (slot / "spent").exists())

    def test_only_downloaded_parts_of_the_tools_go(self):
        lines = [line.split("\t") for line in tidy.LIST.read_text().splitlines()]
        names = [line[1] for line in lines if line[0] == "part"]
        self.assertTrue({"cmake", "ninja", "llvm-mingw/bin/clangd.exe", "llvm-mingw/i686-w64-mingw32"} <= set(names))
        for needed in ("clang++.exe", "clang-23.exe", "ld.lld.exe", "libLLVM-23.dll", "libclang-cpp.dll", "x86_64-w64-mingw32-clang++.exe"):
            self.assertNotIn("llvm-mingw/bin/" + needed, names)
        self.assertFalse([n for n in names if "x86_64" in n or "*" in n or ".." in n or n.startswith("/")])

        def tree(root):
            files = {"llvm-mingw/bin/clang++.exe": "keep", "llvm-mingw/bin/clangd.exe": "tool", "llvm-mingw/bin/mine.exe": "keep", "llvm-mingw/python/a.py": "tool", "cmake/bin/cmake.exe": "tool",
                     "cmake/share/a.txt": "tool", "ninja/ninja.exe": "tool", "python/python.exe": "keep"}
            for name, text in files.items():
                (root / "portable" / name).parent.mkdir(parents=True, exist_ok=True)
                (root / "portable" / name).write_text(text)
            for name in ("llvm-mingw", "cmake", "ninja"):
                (root / "portable" / name / ".installed").write_text(name[0] * 64 + "\r\n")
            (root / "downloads").mkdir()
            (root / "downloads/a.zip").write_text("tool")
            return files
        with tempfile.TemporaryDirectory() as temp:
            made = Path(temp) / "list.txt"
            made.write_text("\n".join(["tool\tllvm-mingw\t" + "l" * 64, "part\tllvm-mingw/bin/clangd.exe\t4", "part\tllvm-mingw/python\t1\t" + tidy.listing([("a.py", 4)]),
                                       "tool\tcmake\t" + "c" * 64, "part\tcmake\t2\t" + tidy.listing([("bin/cmake.exe", 4), ("share/a.txt", 4)]),
                                       "tool\tninja\t" + "n" * 64, "part\tninja\t1\t" + tidy.listing([("ninja.exe", 4)]), "download\ta.zip\t4"]) + "\n")

            def go(name, change):
                root = Path(temp) / name
                files = tree(root)
                change(root)
                with mock.patch.object(tidy, "LIST", made):
                    tidy.tools(root / "portable", root / "downloads")
                self.assertFalse((root / "portable/.tidy").exists())
                self.assertEqual([n for n, t in files.items() if t == "keep" and not (root / "portable" / n).exists()], [])
                return root, {n for n, t in files.items() if t == "tool" and (root / "portable" / n).exists()}
            root, left = go("plain", lambda root: None)
            self.assertEqual(left, set())
            self.assertTrue((root / "portable/tidied.txt").is_file() and not (root / "downloads").exists())
            # one file of the player in a folder keeps the folder; another version of a tool is left alone; so is a download of another size
            root, left = go("mine", lambda root: ((root / "portable/cmake/share/mine.txt").write_text("x"), (root / "portable/llvm-mingw/python/mine.py").write_text("x"),
                                                  (root / "portable/ninja/.installed").write_text("other"), (root / "downloads/a.zip").write_text("longer")))
            self.assertEqual(left, {"llvm-mingw/python/a.py", "cmake/bin/cmake.exe", "cmake/share/a.txt", "ninja/ninja.exe"})
            self.assertTrue((root / "downloads/a.zip").exists() and (root / "portable/cmake/share/mine.txt").exists() and not (root / "portable/tidied.txt").exists())

    def test_a_finished_setup_is_cleaned_once_and_asks_for_the_tools_only_to_compile(self):
        """setup() with a made-up build: ready at once, cleaned once, a deleted copy of a raw image made again, and only a changed game needs the tools."""
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
            temp = Path(temp).resolve()
            (temp / "disc.bin").write_bytes(b"".join(bytes(24) + data + bytes(280) for data in sectors()))
            slot = temp / "setup/slot"
            (slot / "build").mkdir(parents=True)
            (slot / desktop.RUNNER).write_text("game")
            (slot / "build/build.ninja").write_text("old")
            (slot / "tmplz5xp7ww").mkdir()  # of a clean-up that was ended by force
            (slot / "tmplz5xp7ww/misses.txt").write_text("")
            (slot / "game").mkdir()
            (slot / "game/SLES_531.91").write_text("edited for 60 Hz")  # stays so when the copy of the image is made again
            (slot / "ready.json").write_text(json.dumps({name: desktop.digest(slot / name) for name in (desktop.RUNNER, "game/SLES_531.91")}))
            args = argparse.Namespace(disc=temp / "disc.bin", data_dir=temp, setup_dir=temp / "setup", direct=False, jobs=1, cpu="auto", api="software")
            with mock.patch.object(desktop, "slot_for", lambda *a: (slot, sys.executable)), mock.patch.object(desktop, "known", lambda *a: True), \
                    mock.patch.object(desktop.sixty, "edited", lambda elf: b"edited for 60 Hz"), \
                    mock.patch.object(desktop.linux_tools, "use", lambda *a: None), mock.patch.object(desktop, "starts", return_value=True) as starts, \
                    mock.patch.dict(os.environ, {"KAIDO_RACER_TOOLS": "tidied"}):
                image = desktop.setup(args)[2]
                self.assertEqual(image.read_bytes(), b"".join(sectors()))
                self.assertFalse((slot / "build/build.ninja").exists())
                self.assertEqual(list(slot.glob("tmp*")), [])
                desktop.setup(args)
                self.assertEqual(starts.call_count, 1)
                image.unlink()
                args.direct = True
                self.assertRaisesRegex(RuntimeError, "run --prepare", desktop.setup, args)
                args.direct = False
                desktop.setup(args)
                self.assertTrue(image.is_file() and desktop.installed(slot))
                (slot / desktop.RUNNER).write_text("changed")
                self.assertRaises(desktop.ToolsGone, desktop.setup, args)
                (temp / "logs").mkdir(exist_ok=True)
                with self.assertRaises(desktop.ToolsGone), desktop.Log(temp / "logs/setup-1.log"):
                    desktop.setup(args)
                self.assertFalse((temp / "logs/setup-1.log").exists())
            self.assertEqual(said.getvalue().count("Deleting what only the setup needed"), 1)

    def test_an_interrupted_build_goes_on_with_another_cmake(self):
        import build
        with tempfile.TemporaryDirectory(prefix="build [2] ") as temp:
            temp = Path(temp).resolve()
            folder, source, old, now = temp / "build", temp / "src", temp / "old/cmake", temp / "now/cmake"
            for file in (old, now):
                file.parent.mkdir()
                file.write_text("")

            def left(used, made_from=source, names=("CMakeCache.txt", "a.obj", "build.ninja")):
                shutil.rmtree(folder, ignore_errors=True)
                folder.mkdir()
                for name in names:
                    (folder / name).write_text(f"CMAKE_COMMAND:INTERNAL={used.as_posix()}\nCMAKE_HOME_DIRECTORY:INTERNAL={made_from.as_posix()}\n")
                with mock.patch.object(build.shutil, "which", return_value=str(now)):
                    build.forget_old_places(folder, source)
                return sorted(f.name for f in folder.iterdir()) if folder.exists() else None
            whole = ["CMakeCache.txt", "a.obj", "build.ninja"]
            self.assertEqual(left(now), whole)
            self.assertEqual(left(now.parent / "../now/cmake"), whole)  # another name for the same file
            self.assertEqual(left(old), ["a.obj"])  # still there, but not the one that runs now
            old.unlink()
            self.assertEqual(left(old), ["a.obj"])
            self.assertEqual(left(now, names=whole[:2]), ["a.obj"])  # a compiler check that failed
            self.assertEqual(left(now, names=whole[1:]), ["a.obj", "build.ninja"])
            self.assertIsNone(left(now, temp / "another"))
            build.forget_old_places(folder, source)  # nothing there yet

    def test_a_finished_setup_deletes_former_builds_and_those_that_broke_off(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            slot, former, broken, others = base / ("0" * 20), base / ("a" * 20), base / ("b" * 20), (base / "downloads", base / "my own folder", base / ("c" * 19))
            for folder in (slot, former, broken, *others):
                (folder / "build").mkdir(parents=True)
                (folder / "build/file").write_text("x")
            (former / "ready.json").write_text("{}")
            (base / ("d" * 20)).write_text("a file")
            desktop.delete_others(base, slot)
            self.assertEqual({f.name for f in base.iterdir()}, {slot.name, *(o.name for o in others), "d" * 20})
            self.assertTrue((slot / "build/file").is_file())

    def test_a_finished_build_moves_with_its_compiler(self):
        said = "clang version {}\nTarget: x86_64-w64-windows-gnu\nInstalledDir: {}/bin\nConfiguration file: {}/bin/x86_64-w64-windows-gnu.cfg\n"

        def slot(number, folder):
            with mock.patch.object(desktop.shutil, "which", return_value=folder + "/bin/clang++"), \
                    mock.patch.object(desktop.subprocess, "check_output", return_value=said.format(number, folder, folder).replace("\n", "\r\n").encode()):
                return desktop.slot_for(Path("base"), b"made up")[0]
        self.assertEqual(slot("23.1.1", "C:/old place"), slot("23.1.1", "D:/new place"))
        self.assertNotEqual(slot("23.1.1", "C:/old place"), slot("23.1.2", "C:/old place"))

    def test_every_start_with_its_output_elsewhere_names_its_input(self):
        import package
        for name in package.TOOLS:
            if not name.endswith(".py"):
                continue
            for call in ast.walk(ast.parse((ROOT / "tools" / name).read_text(encoding="utf-8"))):
                if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and getattr(call.func.value, "id", "") == "subprocess":
                    options = {option.arg for option in call.keywords}
                    if call.func.attr == "check_output" or options & {"stdout", "stderr", "capture_output"}:
                        self.assertTrue(options & {"stdin", "input"}, f"tools/{name}, line {call.lineno}")


class Program(unittest.TestCase):
    def test_another_version_is_not_refused_and_gets_no_entries(self):
        elf = b"\x7fELF" + bytes(100)
        self.assertFalse(desktop.known(elf))
        self.assertEqual(desktop.entries(elf), "")
        digest = re.search(r"^# sha256 (\w{64})$", desktop.ENTRIES.read_text(), re.M)[1]
        with mock.patch.object(desktop.hashlib, "sha256", return_value=mock.Mock(hexdigest=lambda: digest)):
            self.assertTrue(desktop.known(elf))
            self.assertRegex(desktop.entries(elf), r"\A([0-9a-f]+\n){200,}\Z")
        with tempfile.TemporaryDirectory() as temp:  # only a build without the list translates code while the game runs
            slot = Path(temp)
            self.assertEqual(desktop.environment(slot, "clang++")["PS2_EE_LIVE"], "0")
            (slot / "game").mkdir()
            for text, live in (("11a6c0\n", "0"), ("", str(slot / "ee"))):
                (slot / "game/entries.txt").write_text(text)
                self.assertEqual(desktop.environment(slot, "clang++")["PS2_EE_LIVE"], live)

    def test_the_game_chooses_between_50_and_60_hz(self):
        """--pal held 50 pictures a second after "Test NTSC(60Hz)" too."""
        command = desktop.runner_command(Path("slot"), {"program": "SLES_531.91"}, "disc.iso")
        self.assertFalse({"--pal", "--ntsc"} & set(command))


class Player(unittest.TestCase):
    def test_every_packaged_script_starts_with_an_isolated_python(self):
        """The portable Python for Windows does not look for modules beside a script; -I does the same here."""
        from package import TOOLS
        # The helpers that only print their help belong here too: --help must work without other programs.
        for name in [*(n for n in TOOLS if n.endswith(".py")), "package.py", "check_artifacts.py", "check_package.py", "check_profile.py", "icons.py", "launcher_zip.py"]:
            with self.subTest(name):
                subprocess.run([sys.executable, "-I", "-B", ROOT / "tools" / name, "--help"], check=True, stdout=subprocess.DEVNULL, env=dict(os.environ, PATH=""))

    def test_every_launcher_argument_is_known_to_both_entry_points(self):
        options = subprocess.check_output([sys.executable, "-B", ROOT / "tools/desktop.py", "--help"], text=True)
        windows = (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8")
        profile = json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))
        lists = [profile["prepare"]["args"], profile["start"]["args"], *(c["args"] for s in profile["settings"] for c in s["choices"])]
        for flag in {a for args in lists for a in args if a.startswith("--")}:
            self.assertIn(flag, options)
            self.assertIn(flag, windows)

    def test_every_choice_of_the_start_window_is_an_option(self):
        import shlex
        lists = re.findall(r"new StartWindow\.Setting\((.*?)\)[,)]", (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8"), re.S)
        self.assertEqual(len(lists), 7)
        for setting in lists:
            choices = [(c + "|").split("|")[:2] for c in re.findall(r'"([^"]*)"', setting)[2:]]
            self.assertEqual([options for _, options in choices].count(""), 1, setting)
            self.assertEqual(choices[0][1], "", "the first choice is the one of a new player")
            for name, options in choices:
                with mock.patch.object(sys, "argv", ["desktop.py", "--inspect-disc", "--disc", "nothing.iso", *shlex.split(options)]), contextlib.redirect_stderr(io.StringIO()) as said:
                    try:  # a wrong option ends with 2, a missing image does not
                        code = desktop.main()
                    except SystemExit as end:
                        code = end.code
                    except OSError:
                        code = 1
                self.assertNotEqual(code, 2, f"{name}: {said.getvalue()}")

    def test_the_version_stands_in_one_place(self):
        import package
        for name in ("Launcher.cs", "appdata.xml"):
            source, result = (ROOT / "packaging" / name).read_text(encoding="utf-8"), package.stamped(name).decode()
            self.assertTrue("@NUMBER@" in source and package.NEXT not in source, f"{name} has a version of its own")
            self.assertFalse(re.findall("@[A-Z]+@", result), name)
        self.assertTrue((ROOT / f"docs/RELEASE-{package.NEXT}.md").is_file())

        def version(wanted):
            code = "import sys; sys.path.insert(0, 'tools'); import package; print(package.VERSION)"
            return subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT, env=dict(os.environ, RELEASE_VERSION=wanted), capture_output=True, text=True)
        self.assertEqual(version("").stdout.strip(), package.NEXT + "-dev")
        self.assertEqual(version(package.NEXT).stdout.strip(), package.NEXT)
        self.assertNotEqual(version("9.9.9").returncode, 0)

    def test_icons_are_whole_and_alike(self):
        import icons
        png, ico, icns = ((ROOT / f"packaging/icon.{kind}").read_bytes() for kind in ("png", "ico", "icns"))
        self.assertEqual(icons.check(png, ico, icns)["png"], [512])
        self.assertIn("MIT", (ROOT / "packaging/ICON.md").read_text(encoding="utf-8"))
        other = icns.replace(icons.read_icns(icns)[0][1], icons.read_icns(icns)[0][1][:-1] + b"\0")
        for damaged in (icns[:-1], icns.replace(b"ic07", b"ic08"), other):
            with self.assertRaises(ValueError):
                icons.check(png, ico, damaged)

        def plain(size):  # a grey picture instead of the real one
            chunk = lambda kind, body: struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
            return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)) +
                    chunk(b"IDAT", zlib.compress((b"\0" + b"\x80" * 3 * size) * size)) + chunk(b"IEND", b""))
        with self.assertRaisesRegex(ValueError, "another picture"):
            icons.check(plain(512), ico, icns)

    def test_support_files_are_found_before_a_large_icon(self):
        import launcher_zip
        inner, outer = io.BytesIO(), io.BytesIO()
        with zipfile.ZipFile(inner, "w") as archive:
            archive.writestr("CMakeLists.txt", "inner")
        with zipfile.ZipFile(outer, "w") as archive:
            archive.writestr("VERSION", "1")
            archive.writestr("runtime.zip", inner.getvalue())
        with tempfile.TemporaryDirectory() as temp:
            program = Path(temp) / "program.exe"
            program.write_bytes(b"MZ" + bytes(5000) + outer.getvalue() + (ROOT / "packaging/icon.ico").read_bytes() + bytes(500))
            with launcher_zip.open_zip(program) as archive:
                self.assertEqual(archive.namelist(), ["VERSION", "runtime.zip"])
                self.assertEqual(archive.read("runtime.zip"), inner.getvalue())

    def test_the_check_of_the_packages_expects_files_that_exist(self):
        import check_artifacts
        for name in check_artifacts.COMMON - {"VERSION", "runtime.zip"}:
            self.assertTrue((ROOT / name).is_file(), name)

    def test_little_memory_means_fewer_compile_jobs(self):
        real = desktop.available_memory, desktop.os.cpu_count
        try:
            desktop.os.cpu_count = lambda: 16
            for free, jobs in ((None, 6), (12 << 30, 6), (2 << 30, 4), (100 << 20, 1)):
                desktop.available_memory = lambda: free
                self.assertEqual(desktop.compile_jobs(), jobs)
        finally:
            desktop.available_memory, desktop.os.cpu_count = real

    def test_a_failed_setup_leaves_a_log(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "logs/setup.log"
            with contextlib.redirect_stdout(io.StringIO()) as out, self.assertRaises(RuntimeError):
                with desktop.Log(path):
                    print("a step")
                    raise RuntimeError("a reason")
            text = path.read_text(encoding="utf-8")
            self.assertTrue("a step" in text and "Error: a reason" in text and str(path) in out.getvalue(), text)
            self.assertNotIn(str(Path.home()), text)

    def test_a_card_that_cannot_be_prepared_does_not_stop_the_setup(self):
        with tempfile.TemporaryDirectory() as temp:
            for command in ([str(Path(temp) / "missing")], [sys.executable, "-c", "raise SystemExit(3)"], [sys.executable, "-c", "print('no card')"]):
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    desktop.warm_card(Path(temp), command, "clang++")
                self.assertIn("was not prepared", out.getvalue())
            for text, answer in (("[gpu] using the software renderer", "The processor will draw"), ("[gpu] a card on Vulkan\nstopped after 2 frames", "card ready"),
                                 ("[gpu] a card on Vulkan\n[gpu] program FAILED\nstopped after 2 frames", "was not prepared")):
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    desktop.warm_card(Path(temp), [sys.executable, "-c", f"print({text!r})"], "clang++")
                self.assertIn(answer, out.getvalue())

    def test_options_alone_take_the_disc_of_the_last_time(self):
        with tempfile.TemporaryDirectory(prefix="data [test] ") as temp:
            data, image = Path(temp), Path(temp) / "other game.iso"
            image.write_bytes(b"".join(sectors(b"SLES_000.01")))
            start = lambda *more: subprocess.run([sys.executable, "-B", ROOT / "tools/desktop.py", "--data-dir", data, "--widescreen", *more], capture_output=True, text=True)
            self.assertIn("no disc image known yet", start("--prepare").stderr)
            (data / "disc.txt").write_text(f"{image}\n")
            self.assertIn("found SLES-00001", start("--prepare").stderr)
            self.assertIn("no disc image known yet", start("--inspect-disc").stderr)
            image.unlink()
            self.assertIn("no disc image known yet", start("--prepare").stderr)

    def test_no_part_of_the_setup_outlives_it(self):
        part = "import subprocess,sys,time;subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)'],start_new_session=True);print('up',flush=True);time.sleep(60)"
        setup = f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together;together.run([sys.executable,'-c',{part!r}])"
        with subprocess.Popen([sys.executable, "-c", setup], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL) as process:
            self.assertEqual(process.stdout.readline().strip(), b"up")
            process.kill()  # nothing in the setup can answer to this
            start = time.monotonic()
            process.stdout.read()  # ends when the last program that holds the pipe is gone
            self.assertLess(time.monotonic() - start, 20)
        setup = f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\nwith together.started([sys.executable,'-c','raise SystemExit(5)']) as p: p.wait()\nsys.exit(p.returncode+2)"
        self.assertEqual(subprocess.run([sys.executable, "-c", setup]).returncode, 7)

    def test_the_setup_shows_how_many_vector_programs_are_done(self):
        """A stand-in for the runner compiles two files, makes a library of them and goes on with the next one."""
        runner = """if True:
            import pathlib, shutil, sys, time
            work = pathlib.Path(sys.argv[1]) / "vu/work-1/src"
            if sys.argv[sys.argv.index("--frames") + 1] == "1":
                print("[vu-live +0.0s] loaded 5 compiled vector programs from 2 files in vu")
                print("[ee] stopped after 1 frames, 5 cycles: frame limit reached")
                raise SystemExit
            def make(name, programs):
                (work / f"vu1_{name}.cpp").write_text("void vu1_x(Vu0Regs &r, std::uint8_t *mem) {\\n}\\n" * programs)
                (work / f"vu1_{name}.o").write_text("")
                time.sleep(2.2)
            work.mkdir(parents=True)
            make("000", 2)
            make("001", 1)
            shutil.rmtree(work.parent)
            print("[vu-live +9.1s] 4 new vector programs compiled in 9.0 s (3 with jump targets; generate 0.4, compile 8.1, link 0.5), switched in", flush=True)
            work.mkdir(parents=True)
            make("000", 2)
            shutil.rmtree(work.parent)  # for a moment nothing says that these two are done
            pictures = pathlib.Path(sys.argv[sys.argv.index("--frames-dir") + 1])
            (pictures / "frame_00050.ppm").write_text("")
            time.sleep(2.2)
            print("[vu-live +12.1s] 2 new vector programs compiled in 3.0 s (2 with jump targets; generate 0.1, compile 2.4, link 0.5), switched in", flush=True)
            for number in (100, 200, 6500):
                (pictures / f"frame_{number:06d}.ppm").write_text("")
                if number != 100:
                    time.sleep(2.2)
            print(f"[ee] stopped after {sys.argv[sys.argv.index('--frames') + 1]} frames, 5 cycles: frame limit reached")
            """
        images = [(f"0_{n:04X}.bin", b"") for n in range(6)]
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said, mock.patch("vectors.images", return_value=images), mock.patch.object(desktop, "QUIET", 0):
            desktop.warm(Path(temp), [sys.executable, "-c", runner, temp], "clang++", b"")
        self.assertEqual(re.findall(r"progress ([\d.]+) Preparing the vector programs, (\d of \d)", said.getvalue()), [("0.79", "2 of 6"), ("0.81", "3 of 6"), ("0.84", "5 of 6")])
        self.assertEqual(re.findall(r"progress ([\d.]+) Playing the start of a race unseen, picture (\d+ of \d+)", said.getvalue()), [("0.84", "50 of 7600"), ("0.84", "200 of 7600"), ("0.94", "6500 of 7600")])
        self.assertIn("5 vector programs ready; 1 places left out", said.getvalue())

    def test_the_setup_says_which_steps_of_the_compiler_are_done(self):
        lines = ["[1/40] a\n", "[2/40] b\n", "900 units, 0 unsupported-instruction stops\n", "[0/1] Re-running CMake...\n", "[1/1000] c\n", "[10/1000] d\n", "[11/1000] e\n", "[12/1000] f\n"]
        clock = iter((0, 1, 7, 7, 8, 9, 9, 10, 15, 15))  # start; every step looks once and once more when it is reported
        with contextlib.redirect_stdout(io.StringIO()) as said, mock.patch.object(desktop.time, "monotonic", lambda: next(clock)):
            desktop.compiling(lines)
        self.assertEqual(said.getvalue().splitlines(), ["progress 0.04 Building the translator, 2 of 40", "900 units, 0 unsupported-instruction stops",
                                                        "progress 0.06 Compiling the game, 10 of 1000", "progress 0.06 Compiling the game, 12 of 1000"])
        self.assertIn("unsupported-instruction stops\", flush=True)", (ROOT / "tools/build.py").read_text())  # held back, it would come after the last step

    def test_an_unseen_run_that_never_ends_is_stopped(self):
        with tempfile.TemporaryDirectory() as temp, (Path(temp) / "log").open("wb") as log:
            start = time.monotonic()
            with self.assertRaises(subprocess.TimeoutExpired):
                desktop.watch([sys.executable, "-c", "import time; time.sleep(60)"], None, log, lambda: None, timeout=1)
            self.assertLess(time.monotonic() - start, 20)

    def test_a_slow_computer_gets_as_long_as_it_needs(self):
        """The unseen race as a made-up program with a made-up clock: a picture, a vector program or a log line every 100 seconds."""
        class Computer:
            pid = 0

            def __init__(self, life, last, sleeps=0):
                self.life, self.last, self.sleeps, self.clock, self.worked = life, last, sleeps, 0, 0

            @contextlib.contextmanager
            def started(self, command, stdout, **_):
                self.command, self.stream, self.returncode, self.worked = command, stdout, None, 0
                self.temp = Path(command[command.index("--game-dir") + 1])
                yield self

            def poll(self):
                return self.returncode

            def wait(self, seconds):
                self.clock += seconds
                self.worked += seconds
                if self.sleeps and self.worked == 50:  # the lid is closed for a night
                    self.clock += self.sleeps
                if "--frames-dir" not in self.command:  # the second start, which only loads
                    return self.end("[vu-live +0.0s] loaded 1 compiled vector programs from 1 files in vu", 1)
                step, left = divmod(self.worked, 100)
                if step > self.last or left:
                    raise subprocess.TimeoutExpired(self.command, seconds)
                if self.life == "picture":
                    (self.temp / f"frame_{100 * step:06d}.ppm").write_text("")
                elif self.life == "program":
                    work = self.temp.parent / "vu/work-1/src"
                    work.mkdir(parents=True, exist_ok=True)
                    (work / f"vu1_{step:03d}.cpp").write_text("void vu1_x(Vu0Regs &r, std::uint8_t *mem) {\n}\n")
                    (work / f"vu1_{step:03d}.o").write_text("")
                else:
                    self.say("a line")
                if step == 76:
                    return self.end("[vu-live +9.1s] 1 new vector programs compiled in 9.0 s (1 with jump targets; generate 0.4, compile 8.1, link 0.5), switched in", 7600)
                raise subprocess.TimeoutExpired(self.command, seconds)

            def say(self, line):
                self.stream.write(f"{line}\n".encode())
                self.stream.flush()

            def end(self, line, frames):
                self.say(f"{line}\n[ee] stopped after {frames} frames, 5 cycles: frame limit reached")
                self.returncode = 0
                return 0

        def setup(computer):
            with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said, mock.patch("vectors.images", return_value=[("0_0000.bin", b"")]), \
                    mock.patch.object(desktop.together, "started", computer.started), mock.patch.object(desktop.time, "monotonic", lambda: computer.clock):
                desktop.warm(Path(temp), ["game"], "clang++", b"")
            return said.getvalue()
        for life in ("picture", "program", "line"):
            with self.subTest(life=life):
                self.assertIn("1 vector programs ready", setup(Computer(life, 76)))  # 7,600 seconds
                stuck = Computer(life, 10)
                with self.assertRaises(subprocess.TimeoutExpired):
                    setup(stuck)
                self.assertEqual(stuck.worked, 1000 + 3600)  # an hour after the last sign of life
        self.assertIn("1 vector programs ready", setup(Computer("picture", 76, sleeps=8 * 3600)))

    @unittest.skipUnless(os.name == "nt", "Linux and macOS end only the parts of the setup")
    def test_an_editor_opened_after_a_setup_stays_open(self):
        for free in (False, True):
            code = (f"import subprocess,sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\ntogether.run([sys.executable,'-c','pass'])\n"
                    + "together.let_go()\n" * free + "print(subprocess.Popen([sys.executable,'-c','import time;time.sleep(4);print(1)']).pid,flush=True)")
            with self.subTest(free=free):  # the editor writes a line when nobody ends it
                said = subprocess.run([sys.executable, "-c", code], stdin=subprocess.DEVNULL, capture_output=True, text=True).stdout.split()
                self.assertEqual(said[1:], ["1"] if free else [])

    def test_a_disk_image_that_does_not_open_at_once_is_tried_again(self):
        import package

        def refuse(times):
            return mock.patch.object(package, "run", side_effect=[subprocess.CalledProcessError(1, "hdiutil")] * times + [None])
        for times in (0, 2):
            with refuse(times) as run, contextlib.redirect_stderr(io.StringIO()):
                package.attach("a.dmg", "mount", pause=0)
                self.assertEqual(run.call_count, times + 1)
        with refuse(3), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(subprocess.CalledProcessError):
            package.attach("a.dmg", "mount", pause=0)

    def test_both_picture_formats_are_given_to_the_runner(self):
        import view
        self.assertEqual(view.both().splitlines(), [f"3 {p:x} 4 3f800000" for p in view.PLACES] + [f"4 {p:x} 4 3f400000" for p in view.PLACES])  # place 3 counts at 4:3, place 4 at 16:9

    def test_a_part_that_ends_by_the_broken_pipe_leaves_nothing_either(self):
        part = ("import subprocess,sys,time;subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)'],start_new_session=True,stdout=subprocess.DEVNULL)\n"
                "while True: print('line',flush=True);time.sleep(0.01)")  # as Ninja with a compiler of its own process group
        setup = (f"import subprocess,sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\n"
                 f"with together.started([sys.executable,'-c',{part!r}],stdout=subprocess.PIPE) as p:\n for line in p.stdout: print('up',flush=True)")
        with subprocess.Popen([sys.executable, "-c", setup], stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL) as process:
            self.assertEqual(process.stdout.readline().strip(), b"up")
            process.kill()
            start = time.monotonic()
            process.stderr.read()  # ends when the last program that holds the pipe is gone
            self.assertLess(time.monotonic() - start, 20)

    def test_a_second_start_is_refused_while_the_game_runs(self):
        with tempfile.TemporaryDirectory() as temp:
            setup, data = Path(temp) / "setup", Path(temp)
            code = (f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import desktop,pathlib\nwith desktop.locked(pathlib.Path({str(setup)!r}),pathlib.Path({temp!r})):\n"
                    f" with desktop.playing(pathlib.Path({temp!r}),None): print('up',flush=True);sys.stdin.read()")
            with subprocess.Popen([sys.executable, "-c", code], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as game:
                self.assertEqual(game.stdout.readline().strip(), b"up")
                start = time.monotonic()
                with self.assertRaises(desktop.Running), desktop.locked(setup, data):
                    pass
                with self.assertRaises(desktop.Running), desktop.locked(Path(temp) / "other", data), desktop.playing(data, None):
                    pass
                self.assertLess(time.monotonic() - start, 10)
                game.kill()  # a crash leaves both files behind, but no lock
                game.wait()
            self.assertTrue((data / "game.lock").exists())
            with desktop.locked(setup, data), desktop.playing(data, data / desktop.CARD):
                pass

    def test_a_second_start_waits_for_a_setup(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
            code = (f"import sys,time;sys.path.insert(0,{str(ROOT / 'tools')!r});import desktop,pathlib\nwith desktop.locked(pathlib.Path({temp!r}),pathlib.Path({temp!r})):\n"
                    " print('up',flush=True);time.sleep(4)")
            with subprocess.Popen([sys.executable, "-c", code], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE) as other:
                self.assertEqual(other.stdout.readline().strip(), b"up")
                with desktop.locked(Path(temp), Path(temp)):
                    pass
            self.assertEqual(said.getvalue(), "Another start is still at work; waiting for it to end\n")

    def test_a_game_without_its_start_program_still_counts(self):
        with tempfile.TemporaryDirectory() as temp:
            data, card = Path(temp), Path(temp) / desktop.CARD
            lock = Path(f"{card}.lock")
            if os.name == "nt":  # as the runtime does
                import ctypes
                kernel = ctypes.WinDLL("kernel32")
                kernel.CreateFileW.restype, kernel.CloseHandle.argtypes = ctypes.c_void_p, [ctypes.c_void_p]
                game = kernel.CreateFileW(str(lock), 0xC0000000, 0, None, 4, 0x04000080, None)
                self.assertNotIn(game, (None, ctypes.c_void_p(-1).value))
                close = lambda: kernel.CloseHandle(game)
            else:
                game = lock.open("w")
                self.assertTrue(desktop.grab(game))
                close = game.close
            try:
                with self.assertRaises(desktop.Running), desktop.playing(data, card):
                    pass
                with desktop.playing(data, None):  # such a start needs no card
                    pass
            finally:
                close()
            with desktop.playing(data, card):
                pass

    def test_the_60_hz_switch_changes_only_its_places(self):
        import sixty
        size = 0x36EF68 - 0x17BE00
        data = bytearray(size)
        for address, (old, _) in sixty.PLACES.items():
            struct.pack_into("<I", data, address - 0x17BE00, old)
        elf = struct.pack("<16sHHIIIIIHHHHHH", b"\x7fELF", 2, 8, 1, 0x17BE00, 52, 0, 0, 52, 32, 1, 0, 0, 0) + struct.pack("<8I", 1, 84, 0x17BE00, 0, size, size, 5, 4) + data
        new = sixty.edited(elf)
        changed = {(n - 84 & ~3) + 0x17BE00 for n in range(len(elf)) if elf[n] != new[n]}
        self.assertEqual(changed, set(sixty.PLACES))
        self.assertEqual(sixty.words(), "0 36ef60 4 0\n0 36ef64 4 0\n")
        with self.assertRaisesRegex(ValueError, "another one"):
            sixty.edited(new)

    def test_the_60_hz_switch_is_off_by_default_and_reaches_the_game(self):
        with tempfile.TemporaryDirectory() as temp:
            slot = Path(temp)
            (slot / "game").mkdir()
            (slot / "game/TEST.ELF").write_bytes(b"made up")
            shown = [sys.executable, "-I", "-c", "import os, sys; print('choice', os.environ.get('PS2_START_60'), 'file', '--sixty' in sys.argv)"]
            for entries, choice, wanted in (("100000\n", None, "choice None file True"), ("100000\n", "off", "choice 0 file True"), ("100000\n", "on", "choice 1 file True"), ("", "on", "choice None file False")):
                with self.subTest(choice=choice, known=bool(entries)):
                    (slot / "game/entries.txt").write_text(entries)
                    args = argparse.Namespace(data_dir=slot / f"data {choice} {bool(entries)}", api="auto", controls="classic", size=None, presentation="standard", vsync=None,
                                              scale=None, fullscreen=False, widescreen=False, no_card=True, frames=None, start_60hz=choice)
                    with mock.patch.object(desktop, "runner_command", return_value=shown), mock.patch.dict(os.environ, PS2_START_60="1"), contextlib.redirect_stdout(io.StringIO()):
                        desktop.play(args, slot, {"program": "TEST.ELF"}, "disc.iso", sys.executable)
                    self.assertIn(wanted, next((args.data_dir / "logs").iterdir()).read_text())

    def test_the_package_takes_sources_and_misses_no_include(self):
        import package
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder)
            (source / "runtime").mkdir()
            (source / "tests").mkdir()
            for name, content in (("CMakeLists.txt", ""), ("LICENSE", ""), ("README.md", ""), ("runtime/a.cpp", '#include "b.h"\n#include "far.h"\n'),
                                  ("runtime/b.h", ""), ("runtime/NOTICE", ""), ("runtime/notes.txt", ""), ("tests/check.py", "")):
                (source / name).write_text(content)
            names = [f.relative_to(source).as_posix() for f in package.runtime_files(source)]
            self.assertEqual(names, ["CMakeLists.txt", "LICENSE", "runtime/NOTICE", "runtime/a.cpp", "runtime/b.h"])
            self.assertFalse(any(map(package.wanted, ("tests/check.py", "runtime/../a.cpp", "other/a.cpp", "a.cpp"))))
            (source / "runtime/c.hpp").write_text('#include "table.tab"\n')
            (source / "runtime/table.tab").write_text("")
            with self.assertRaisesRegex(RuntimeError, "runtime/table.tab"):
                package.runtime_files(source)

    def test_the_setup_counts_the_vector_programs_that_were_made(self):
        """The runner names the places it was asked for and, in brackets, the programs made: the generator leaves some places to the interpreter."""
        runner = ("import sys; n = sys.argv[sys.argv.index('--frames') + 1]; "
                  "print('[vu-live +0.0s] loaded %d compiled vector programs from 2 files in vu' if n == '1' else "
                  "'[vu-live +9.1s] 24 new vector programs compiled in 9.0 s (22 with jump targets; generate 0.4, compile 8.1, link 0.5), switched in\\n"
                  "[vu-live +12.1s] 2 new vector programs compiled in 3.0 s (2 with jump targets; generate 0.1, compile 2.4, link 0.5), switched in'); "
                  "print(f'[ps2run] stopped after {n} frames: frame limit reached')")
        for loaded, right in ((24, True), (26, False), (22, False)):
            with self.subTest(loaded), tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
                command = [sys.executable, "-c", runner % loaded]
                if right:
                    desktop.warm(Path(temp), command, "clang++", b"")
                    self.assertIn("24 vector programs ready; 2 places left out", said.getvalue())
                else:
                    with self.assertRaisesRegex(RuntimeError, f"24 vector programs were compiled, but the next start loaded {loaded}"):
                        desktop.warm(Path(temp), command, "clang++", b"")

    def test_vector_programs_that_cannot_be_prepared_do_not_stop_the_setup(self):
        # A stand-in for the runner: it fails in every long run and passes the short one, or fails there too.
        for short, passes in (("print('[ee] stopped after 1 frames, 1 cycles: frame limit reached')", True), ("raise SystemExit(1)", False)):
            with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
                command = [sys.executable, "-c", f"import sys\nif sys.argv[sys.argv.index('--frames') + 1] == '1': {short}\nelse: raise SystemExit(1)"]
                if passes:
                    desktop.warm_or_say(Path(temp), command, "clang++", b"")
                    self.assertIn("were not all prepared", said.getvalue())
                else:
                    with self.assertRaises(subprocess.CalledProcessError):
                        desktop.warm_or_say(Path(temp), command, "clang++", b"")

    def test_the_package_holds_every_tool_that_the_setup_loads(self):
        import package
        with tempfile.TemporaryDirectory() as temp:
            for name in package.TOOLS:
                (Path(temp) / name).write_bytes((ROOT / "tools" / name).read_bytes())
            subprocess.run([sys.executable, "-B", "-c", "import desktop, build"], cwd=temp, env={**os.environ, "PYTHONPATH": temp}, check=True)

    def test_vector_programs_are_found_in_the_boot_program(self):
        import vectors
        idle, end, jump, call, back, branch, stop = (struct.pack("<II", low, 0x2FF | up) for low, up in (
            (0x8000033C, 0), (0x8000033C, 1 << 30), (0x20 << 25, 0), (0x21 << 25, 0), (0x24 << 25, 0), (0x28 << 25, 0), (0x8000033C, 1 << 28)))
        number = struct.pack("<II", 0x21 << 25, 0x2FF | 1 << 31)  # the lower half is a number, not a call
        code = bytearray(idle * 300)
        for place, one in ((2, end), (10, jump), (20, call), (30, back), (40, branch), (50, number), (60, stop), (299, end)):
            code[place * 8:place * 8 + 8] = one
        first = struct.pack("<I", 0x4A000000) + code[:2048] + bytes(4)  # 256 instructions at most in one command
        second = struct.pack("<I", 0x4A000000 | 44 << 16 | 256) + code[2048:]
        noise = struct.pack("<I", 0x4A000000 | 4 << 16) + bytes(range(1, 33))  # looks like a command, but holds no code
        program = bytes(4) + first + second + bytes(4) + noise + bytes(64)
        self.assertEqual(list(vectors.modules(program)), [(0, bytes(code))])
        found = dict(vectors.images(program))
        self.assertEqual(sorted(found), ["0_0000.bin", "0_0020.bin", "0_0060.bin", "0_00B0.bin", "0_0100.bin", "0_01E8.bin"])
        self.assertEqual(set(found.values()), {bytes(code).ljust(16384, b"\0")})
        self.assertEqual(list(vectors.images(b"")), [])
        for more in range(8):  # a program of any length, also one that ends within a command
            self.assertEqual(list(vectors.modules(program + bytes(more))), [(0, bytes(code))])


if __name__ == "__main__":
    unittest.main()
