The game can now be installed on SteamOS and other Linux systems that come without build tools. If 0.1.2 already works for you, you do not need
this version. The port needs your own **European PS2 disc image of Kaido Racer (SLES-53191, version 1.02)**, as `.iso` or as `.bin` with raw
sectors. The Japanese disc (Kaido Battle 2: Chain Reaction, SLPM-65514) is not accepted, because I have none to test with. No game files or
BIOS are included.

I tested this build with programs that press the buttons, on Linux. **Nobody has played it by hand yet.**

### Changes since 0.1.2

- **SteamOS and other Linux systems without build tools:** the setup stopped at once because Clang was missing. It now downloads the build tools
  itself, 320 MB once. They take 1.5 GB in the game's data folder, or in `~/.local/share/game-build-tools` if the path of that folder has
  characters such as a colon in it. Nothing is installed into the system. A broken download goes on where it stopped. Systems that have the
  tools use their own, as before.
- **When a setup fails:** the newest file in the folder `logs` now says why. On Linux, a start without RecompLauncher also shows a window with
  the error, on KDE too, and the disc can be chosen in a KDE window.
- **Little memory:** the setup compiles fewer files at the same time when less than 3 GB of memory is free.
- **When the setup is ended early**, for example by a launcher, the parts it started end with it. Before, the game could go on preparing itself
  unseen.
- **Wrong disc images:** Windows now names the disc that it found. On Linux and macOS, images in other forms, such as `.chd`, get a message that
  says what to do.

Driving, picture and sound are the same as in 0.1.2.

**Coming from an earlier version:** the first start sets the game up once more, which takes as long as the first time, so keep the disc image at
hand. Your memory card, keys, settings and quick saves stay.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/kaido-battle-2/releases/download/v0.1.3/KaidoRacer-Windows-x64.exe),
  run it and select the disc image. The
  [Easy Setup ZIP](https://github.com/PipeKnight/kaido-battle-2/releases/download/v0.1.3/KaidoRacer-Easy-Setup-Windows-x64.zip) contains that same
  EXE and the RecompLauncher profile.
- **Linux x64:** run the
  [AppImage](https://github.com/PipeKnight/kaido-battle-2/releases/download/v0.1.3/KaidoRacer-Linux-x64.AppImage), or extract the
  [tarball](https://github.com/PipeKnight/kaido-battle-2/releases/download/v0.1.3/KaidoRacer-Linux-x64.tar.gz) and run `KaidoRacer/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/kaido-battle-2/releases/download/v0.1.3/KaidoRacer-macOS-arm64.dmg)
  and copy KaidoRacer to Applications. The app is ad-hoc signed. The
  [macOS ZIP](https://github.com/PipeKnight/kaido-battle-2/releases/download/v0.1.3/KaidoRacer-macOS-arm64.zip) contains the same app for
  RecompLauncher.

Windows downloads its build tools on first use, more than 260 MB, and so does Linux if the system lacks them, 320 MB; Linux needs Python 3.10+
and curl. macOS needs [build tools](https://github.com/PipeKnight/kaido-battle-2/blob/v0.1.3/README.md#download-and-play). Setup compiles the
game on your computer and prepares the first race. That took 11 minutes on four slow processor cores. Keep the disc image available for play.

**Choose 60 Hz.** On the game's first menu take "Test NTSC(60Hz)" and press Start (Escape) within ten seconds. At 50 Hz the game runs about
17% slow. That comes from the game, not from this port.

### Controls

Classic controls are the default. Use Space to accelerate, B to brake, A/D to steer, Escape for Start and F1 for the quick menu with quick saves,
resolution and keys. For analog triggers, launch with `--controls racing-triggers`; for a wheel, with `--controls wheel` and F6 to calibrate.
`--help` lists every option.

### What I tested

- **The setup without build tools**, on a Linux server with only the programs of a published SteamOS package list in reach: the whole setup, then
  a start in a window on an NVIDIA card. The build tools came from a copy; I tested their full download with my Initial D: Special Stage port,
  which uses the same ones.
- **A system with its own tools:** nothing was downloaded, and the game drew the same 31 pictures from power-on into the career.
- **The Windows program**, under Wine on Linux: it accepts my disc as `.iso` and as `.bin`, refuses two other games and a file without a disc, and
  the whole setup ran through it. The build tools were already in place there, because Wine cannot run their download.
- **The game**, with scripted controllers on Linux and mostly with earlier versions: from power-on through the career start into Hakone at 50
  and 60 Hz, a daytime event and a night battle won, an engine part bought and fitted, and money, car, part and results found again after saving
  and restarting. Partial pressure on accelerator and brake works in the game.
- **The package:** before a version goes online, I set up its finished Linux files with my disc, in an empty folder and over the version before
  with its saves.

### Known limits

- **A real SteamOS, its Gaming Mode and AMD Radeon cards are untested.** If it does not work for you there, please send me the newest file from the
  `logs` folder.
- Not tested by hand: a real controller or wheel, the picture in full screen, and whether sound and films are clean and in step. Nobody has
  watched the game in motion on a screen yet.
- Not tested with a disc: a real Windows PC and a Mac. The packages are tested with a made-up program there. Under Wine, the Windows files of
  0.1.0 played the first minutes like the Linux ones.
- Not seen: courses other than Hakone, languages other than English, slower graphics cards.
- After an update of the graphics driver, the window can stay black for longer once more at the next start.
- New vector programs are compiled while you play for the first time, which can cause short stutters.
- Speed is measured in one night race on one computer, with slow processor cores and an NVIDIA RTX 4000 SFF Ada: 3x was just quick enough for
  60 Hz with four cores, 2x with two, and 4x was too much. Try 1x if the game is slow.
- Digits that change faster than about once a second have only half their lines while they run. Dial numbers can miss a line for moments.
- After a lost battle the result screen says "YOU WIN" for one picture before "YOU LOSE". It counts as a loss.

The icon is the game's official cover art. It belongs to its owners, Genki and Konami, and is not covered by the MIT licence.

For reports, your system, your graphics card and the newest file from the `logs` folder help. Please do not post disc data.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/kaido-battle-2/blob/v0.1.3/README.md) ·
[Tested routes](https://github.com/PipeKnight/kaido-battle-2/blob/v0.1.3/docs/STATUS.md) ·
[Checks and limitations](https://github.com/PipeKnight/kaido-battle-2/blob/v0.1.3/docs/ACCEPTANCE.md)
