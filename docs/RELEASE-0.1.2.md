This update makes the first start quicker and lets the game start on more computers. The port needs your own **European PS2 disc image of
Kaido Racer (SLES-53191, version 1.02)**, as `.iso` or as `.bin` with raw sectors. The Japanese disc (Kaido Battle 2: Chain Reaction,
SLPM-65514) is not accepted, because I have none to test with. No game files or BIOS are included.

I tested this build with programs that press the buttons, on Linux. **Nobody has played it by hand yet.**

### What is new

- The setup now prepares the graphics card, so the window stays black for less time at the first start: about 6 instead of 18 seconds on my busy
  test computer with Linux and an NVIDIA card. I could not test other systems and cards.
- The game also starts on a computer without a usable sound driver, just without sound.
- On Linux without a window manager, full screen shows the whole picture instead of a cut-off part.
- On Linux with an NVIDIA card, the way pictures reach the card is very slow in some starts. The game now notices that in more cases and takes
  another way. I know this fault from my other ports and have not met it in this game.

Driving and the picture itself are the same as in 0.1.1.

**Coming from 0.1.1 or 0.1.0:** the first start sets the game up once more, which takes as long as the first time, so keep the disc image at
hand. Your memory card, keys, settings and quick saves stay.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/kaido-battle-2/releases/download/v0.1.2/KaidoRacer-Windows-x64.exe),
  run it and select the disc image. The
  [Easy Setup ZIP](https://github.com/PipeKnight/kaido-battle-2/releases/download/v0.1.2/KaidoRacer-Easy-Setup-Windows-x64.zip) contains that same
  EXE and the RecompLauncher profile.
- **Linux x64:** run the
  [AppImage](https://github.com/PipeKnight/kaido-battle-2/releases/download/v0.1.2/KaidoRacer-Linux-x64.AppImage), or extract the
  [tarball](https://github.com/PipeKnight/kaido-battle-2/releases/download/v0.1.2/KaidoRacer-Linux-x64.tar.gz) and run `KaidoRacer/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/kaido-battle-2/releases/download/v0.1.2/KaidoRacer-macOS-arm64.dmg)
  and copy KaidoRacer to Applications. The app is ad-hoc signed. The
  [macOS ZIP](https://github.com/PipeKnight/kaido-battle-2/releases/download/v0.1.2/KaidoRacer-macOS-arm64.zip) contains the same app for
  RecompLauncher.

Linux and macOS need [build tools](https://github.com/PipeKnight/kaido-battle-2/blob/v0.1.2/README.md#download-and-play). Windows downloads its
tools on first use, more than 260 MB. Setup compiles the game on your computer and prepares the first race. That took 11 minutes on four slow
processor cores. Keep the disc image available for play.

**Choose 60 Hz.** On the game's first menu take "Test NTSC(60Hz)" and press Start (Escape) within ten seconds. At 50 Hz the game runs about
17% slow. That comes from the game, not from this port.

### Controls

Classic controls are the default. Use Space to accelerate, B to brake, A/D to steer, Escape for Start and F1 for the quick menu with quick saves,
resolution and keys. For analog triggers, launch with `--controls racing-triggers`; for a wheel, with `--controls wheel` and F6 to calibrate.
`--help` lists every option.

### What I tested

- **The changes of this version**, on Linux: first starts with and without the new step, a start without a usable sound driver, and full screen
  without a window manager. 110 pictures from eight scenes are the same as before the change to slow transfers, and so are pictures from races
  in which I slowed them down on purpose.
- **The game**, with scripted controllers on Linux and mostly with earlier versions: from power-on through the career start into Hakone at 50
  and 60 Hz, a daytime event and a night battle won, an engine part bought and fitted, and money, car, part and results found again after saving
  and restarting. Partial pressure on accelerator and brake works in the game.
- **The package:** before a version goes online, I set up its finished Linux files with my disc, in an empty folder and over the version before
  with its saves.

### Known limits

- Not tested by hand: a real controller or wheel, the picture in full screen, and whether sound and films are clean and in step. Nobody has
  watched the game in motion on a screen yet.
- Not tested with a disc: a real Windows PC and a Mac. The packages are tested with a made-up program there. Under Wine, the Windows files of
  0.1.0 set the game up from my disc and played the first minutes like the Linux ones.
- Not seen: courses other than Hakone, languages other than English, slower graphics cards, Steam Deck.
- After an update of the graphics driver, the window can stay black for longer once more at the next start.
- New vector programs are compiled while you play for the first time, which can cause short stutters.
- Speed is measured in one night race on one computer, with slow processor cores and an NVIDIA RTX 4000 SFF Ada: 3x was just quick enough for
  60 Hz with four cores, 2x with two, and 4x was too much. Try 1x if the game is slow.
- Digits that change faster than about once a second have only half their lines while they run. Dial numbers can miss a line for moments.
- After a lost battle the result screen says "YOU WIN" for one picture before "YOU LOSE". It counts as a loss.

The icon is the game's official cover art. It belongs to its owners, Genki and Konami, and is not covered by the MIT licence.

For reports, the newest file from the `logs` folder helps. Please do not post disc data.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/kaido-battle-2/blob/v0.1.2/README.md) ·
[Tested routes](https://github.com/PipeKnight/kaido-battle-2/blob/v0.1.2/docs/STATUS.md) ·
[Checks and limitations](https://github.com/PipeKnight/kaido-battle-2/blob/v0.1.2/docs/ACCEPTANCE.md)
