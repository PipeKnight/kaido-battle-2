# Kaido Racer / Kaido Battle 2: Chain Reaction

An independent port of Genki's 2004 mountain racer for PlayStation 2. It compiles the game on your computer from your own disc and runs
it in a window. It works with the European disc `SLES-53191` (version 1.02) only.

**There is no release yet.** On Linux, a daytime race was won, a part was bought and a night battle was driven to its result, all with
scripted controllers and no screen. Nobody has played it by hand, and Windows and macOS are untested. See
[status](docs/STATUS.md) for what has been observed and [acceptance](docs/ACCEPTANCE.md) for what is open.

No game data is included. You need an image of your own disc.

| Edition | Boot ID | Video | State |
| --- | --- | --- | --- |
| Kaido Racer (Europe) | SLES-53191 | PAL | works as described above |
| Kaido Battle 2: Chain Reaction (Japan) | SLPM-65514 | NTSC | not accepted; I have no disc to test |

## Playing

| System | File | Needed first |
| --- | --- | --- |
| Windows x64 | `KaidoRacer-Windows-x64.exe`, or the Easy Setup ZIP for RecompLauncher | nothing; the first start downloads the build tools |
| Linux x64 | `KaidoRacer-Linux-x64.AppImage` or `.tar.gz` | Python 3.10+, Clang, CMake, Ninja, curl, SDL2 development files |
| macOS 15, Apple Silicon | `KaidoRacer-macOS-arm64.dmg` | the same, for example `brew install cmake ninja sdl2` and Xcode's command line tools |

These files come from the [packaging workflow](.github/workflows/packages.yml); none is published yet. Start the file and choose your disc
image. The first start builds the game, which takes several minutes. Later starts go straight to the game. Memory card, keys, quick saves
and logs are kept in the data folder: `%LOCALAPPDATA%\KaidoRacerRecomp`, `~/.local/share/KaidoRacerRecomp` or
`~/Library/Application Support/KaidoRacerRecomp`.

- **F1**, or Select and Start together, opens the menu: quick saves, picture, resolution, keys, quit.
- `--controls racing-triggers` puts accelerator and brake on the triggers and leaves the buttons free.
- `--help` lists every option.

## Developing (Linux x64)

```sh
python3 tools/backend.py local/backend
python3 tools/inspect_disc.py game.iso --details
bash local/backend/scripts/port.sh kaido2 game.iso --native-only
python3 tools/probe.py local/backend/build/native-kaido2/ps2run game.iso \
    local/backend/games/kaido2 local/runs/boot --frames 3600 --every 300
python3 -m unittest discover -s tests
python3 tools/package.py    # packages for this system, in local/packages
```

For the Windows package see [docs/WINDOWS-PACKAGE.md](docs/WINDOWS-PACKAGE.md). Everything derived from the disc stays in the ignored
`local/` directory.

## Other people's work

- [Kaido-Decomp-Racer](https://github.com/ShawnDarr96/Kaido-Decomp-Racer) by ShawnDarr96, a decompilation of the same edition. It has no
  licence, so only findings were used and no code: the checksums of the disc and the fixed time step of the car update.
- [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp) (MIT up to 17 December 2026): the backend, and from a later revision
  the `XGKICK` fix ae0af58a by ripsnort (`patches/vu-xgkick-delay.patch`).
- The packaging, the player setup and most of `patches/` are shared with my other PS2 ports.
