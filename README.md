# Kaido Racer / Kaido Battle 2: Chain Reaction

An independent port of Genki's 2004 mountain racer for PlayStation 2. It compiles the game on your computer from your own disc and runs
it in a window. It works with the European disc `SLES-53191` only; version 1.02 is the one I tested.
The original title is 街道バトル2 CHAIN REACTION (Kaidō Battle 2: Chain Reaction).

The current version is [1.0.5](https://github.com/PipeKnight/kaido-battle-2/releases/tag/v1.0.5). On Windows it starts with a window for the disc image and the settings.
The number is no promise: nobody has played it by hand yet.

No game data is included. You need an image of your own disc. The only game art here is the icon.

| Edition | Boot ID | Video | State |
| --- | --- | --- | --- |
| Kaido Racer (Europe) | SLES-53191 | PAL | works as described below |
| Kaido Battle 2: Chain Reaction (Japan) | SLPM-65514 | NTSC | not accepted; I have no disc to test |

## What works, and what nobody has tested

Everything was tested with programs that press the buttons, on Linux and without a screen.

| | |
| --- | --- |
| Seen working | Moving things shown once and small lettering complete, in window pictures by day and at night. Menus and career start at 50 and 60 Hz, a daytime event won, a part bought and fitted, a night battle in the rain won, save and full restart, partial pressure on accelerator and brake |
| Setup | From the finished Linux package with a real disc, also over setups of 0.1.0 to 0.1.3 with their saves, and a start with each setting for RecompLauncher |
| Not tested by hand | Screen, sound and films, a real controller. Nobody has played it by hand |
| Not tested with a disc | A real Windows PC and a Mac. Under Wine the Windows program sets the game up from a real disc, and the files of 0.1.0 played the first minutes like the Linux ones |
| Not seen | Courses other than Hakone, languages other than English, slower graphics cards |

[Status](docs/STATUS.md) names the evidence, [acceptance](docs/ACCEPTANCE.md) what is open, and the [test by hand](docs/HAND-TEST.md) what a
player with a disc could help to find out.

## Download and play

| System | File | Needed first |
| --- | --- | --- |
| Windows x64 | `KaidoRacer-Windows-x64.exe`, or `KaidoRacer-Easy-Setup-Windows-x64.zip` for RecompLauncher | nothing; the first start downloads the build tools |
| Linux x64 | `KaidoRacer-Linux-x64.AppImage` or `.tar.gz` | Python 3.10+ and curl; the first start downloads the build tools if the system lacks them |
| macOS 15 or later, Apple Silicon | `KaidoRacer-macOS-arm64.dmg` | Python 3.10+, Clang, CMake, Ninja, SDL2, for example `brew install cmake ninja sdl2` and Xcode's command line tools |

The game needs a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal. On Windows, Intel graphics of the 4th Core generation (2013, such as
HD Graphics 4400) and older have neither. There the processor has to draw the picture, and that is too slow to play.

The [packaging workflow](.github/workflows/packages.yml) builds these files. Start the file and choose your disc image. The first start
builds the game, which took 11 minutes on four slow processor cores. Later starts go straight to the game; the first start of a new version
builds it once more and keeps your data.

A Linux system without Clang, CMake, Ninja and the SDL2 development files, such as SteamOS, downloads 320 MB of build tools into the data
folder. They take 1.5 GB there and change nothing in the system. If the path of the data folder has characters such as a colon in it, they lie
in `~/.local/share/game-build-tools`.

If something fails, the newest file in the folder `logs` says why.

**The data folder** holds everything of the game: memory card, keys, quick saves, logs, the compiler and the compiled game. The setup needs 2.5 GB
free on Windows; afterwards about 0.5 GB stay, because what only the setup needed is deleted. An update downloads about 115 MB of build tools again.
Deleting the folder removes the game.

- **Windows, from 1.0.5 on:** started by a double-click, the program shows a window with your disc image, full screen, picture format,
  start in 60 Hz, resolution, VSync, controls and graphics interface. It remembers them in `start.txt` in the data folder. "As set in the F1 menu" leaves
  a choice to the game's own menu. You can switch the window off; hold Ctrl at the start or use `--settings` to see it again. Starts from RecompLauncher
  and with options do not show it.
- **Windows, from 1.0.4 on:** the first start asks for the folder, shows the free space of the drive and suggests `KaidoRacerRecomp` beside the
  program. If you have played an older version, its folder stays in use: `%LOCALAPPDATA%\KaidoRacerRecomp`. To move it, hold Shift while you
  start the program, or start it with `--move`. A small file `KaidoRacerRecomp.txt` in `%LOCALAPPDATA%` only notes the folder, so that a newer
  program finds it. `--where` lists where everything is.
- **Linux:** `~/.local/share/KaidoRacerRecomp`. **macOS:** `~/Library/Application Support/KaidoRacerRecomp`.
- **RecompLauncher** keeps it inside the game's folder.

On Linux and macOS, `KAIDO_RACER_DATA` or `--data-dir` names another folder. Graphics drivers keep their own stores of finished graphics programs
elsewhere.

- **Choose 60 Hz.** At 50 Hz the European version runs 17 % slower than intended. Switch on "Start in 60 Hz" under F1 or in RecompLauncher (from
  1.0.3, off by default), or start with `--start-60hz on`: from the next start the game comes up in 60 Hz and skips the choice on its first menu.
  Without it, take "Test NTSC(60Hz)" on that menu and press Start within ten seconds.
- **F1**, or Select and Start together, opens the menu: quick saves, picture, picture format, resolution, display settings, keys, quit.
- **Keys:** W accelerates, S brakes, A and D or the left and right arrow steer, Space is the handbrake, C changes the view, B looks back, Escape
  pauses. In the menus the arrows move, Enter or W chooses, Backspace goes back. F1, Change keys changes them. If you changed a key in an
  earlier version, all your keys stay as they were.
- Most controllers are known by their model, also through the community's list. Any other joins when you press a button on it; if its buttons
  are in the wrong places, F1, Change keys swaps them.
- **Widescreen:** F1, Picture format (from 1.0.4) switches between 4:3 and 16:9 while you play and remembers the choice. `--widescreen`, or Picture
  format in RecompLauncher, starts with 16:9 whatever you chose there. 16:9 shows a third more at the sides. The race display and the menus
  keep their shape. Films, full-screen pictures and the backgrounds of the menus are stretched, because the game has them for 4:3 only. The
  default stays 4:3 as on the PS2.
- **Display settings** in F1 (from 1.0.4) holds full screen, window size, VSync, less input lag and the pictures a second. A change counts at once
  and is kept in `keys.ini`. With VSync off the picture may tear. Less input lag lets no picture wait to be drawn, so a press shows sooner; it
  can cost speed on slow PCs. Until you choose, the game runs as before. `--vsync on` or `off` and `--size` win over the menu, which then says so.
- `--controls racing-triggers` puts accelerator and brake on the triggers and leaves the buttons free.
- **Resolution:** 2x or 3x under F1. 4x needs a strong graphics card.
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

- The build tools for Linux systems without any come from [conda-forge](https://conda-forge.org) and are installed with
  [micromamba](https://github.com/mamba-org/mamba). They are downloaded to the player's computer and are not part of this project's files;
  each package keeps its own licence.
- [Kaido-Decomp-Racer](https://github.com/ShawnDarr96/Kaido-Decomp-Racer) by ShawnDarr96, a decompilation of the same edition. It has no
  licence, so only findings were used and no code: the checksums of the disc and the fixed time step of the car update.
- [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp) (MIT up to 17 December 2026): the backend, and from a later revision
  the `XGKICK` fix ae0af58a (`patches/vu-xgkick-delay.patch`) and three speed-ups, 99c285a, 30b9aaf and 89ac149 (`patches/upstream-*.patch`),
  all by ripsnort. Three more `upstream-*.patch` files make the vector programs faster, by exoteric33 and ripsnort; each names its commits.
- The places in memory for the 16:9 view come from the patch by val in [pcsx2_patches](https://github.com/PCSX2/pcsx2_patches) (commit
  `57e7089511430020ad9a8b22c6d27a593057d50a`, taken on 27 December 2026). What the start in 60 Hz changes (`tools/sixty.py`) comes from
  "Autoboot in PAL60" by Silent in the same file (last changed in commit 835dc05, taken on 28 December 2026). That project had no licence file
  on either day.
- [SDL_GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB) at commit `70f82c2`, unchanged, under the
  [zlib licence](third_party/gamecontrollerdb/LICENSE): the button layouts of controllers that SDL does not know.
- [gt4-staticrecomp](https://github.com/moesuito/gt4-staticrecomp) by João Alano (own code MIT): the findings behind the check for incomplete disc images
  (commit 516e58a) and behind `patches/alarm-cancel.patch` (3254ddb) and `patches/sound-device-back.patch` (32001af).
- The rule for the places of the smaller texture levels (`patches/mip-addresses.patch`) was measured on a console by TellowKrinkle, F0bes and
  refractionpcsx2 in a [PCSX2 discussion](https://github.com/PCSX2/pcsx2/discussions/5604). Findings only, no code.
- The packaging, the player setup, `tools/vectors.py` and most of `patches/` are shared with my other PS2 ports. `patches/auto-compiling.patch` is from
  my TOCA Race Driver 3 port (61414bf) by way of WRC II Extreme.

The icon is the game's official cover art. It belongs to its owners, Genki and Konami, and is
[not covered by the MIT licence](packaging/ICON.md).
