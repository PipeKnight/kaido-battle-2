This update makes the picture calm while you drive. The port needs your own **European PS2 disc image of Kaido Racer (SLES-53191, version
1.02)**, as `.iso` or as `.bin` with raw sectors. The Japanese disc (Kaido Battle 2: Chain Reaction, SLPM-65514) is not accepted, because I
have none to test with. No game files or BIOS are included.

I tested this build with programs that press the buttons, on Linux. **Nobody has played it by hand yet.**

### What is new

- Signs, trees and the running digits of the time no longer show double while you drive.
- Thin lines, gauge marks, dial numbers and other small lettering are complete instead of frayed.

The game draws every second picture half a line higher, as many PS2 games do. 0.1.0 laid the two pictures over each other at the same height
and everywhere, also where things move.

**Coming from 0.1.0:** the first start sets the game up once more, which takes as long as the first time, so keep the disc image at hand. Your
memory card, keys, settings and quick saves stay. They worked in 0.1.1 when I updated a Linux setup.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/kaido-battle-2/releases/download/v0.1.1/KaidoRacer-Windows-x64.exe),
  run it and select the disc image. The
  [Easy Setup ZIP](https://github.com/PipeKnight/kaido-battle-2/releases/download/v0.1.1/KaidoRacer-Easy-Setup-Windows-x64.zip) contains that same
  EXE and the RecompLauncher profile.
- **Linux x64:** run the
  [AppImage](https://github.com/PipeKnight/kaido-battle-2/releases/download/v0.1.1/KaidoRacer-Linux-x64.AppImage), or extract the
  [tarball](https://github.com/PipeKnight/kaido-battle-2/releases/download/v0.1.1/KaidoRacer-Linux-x64.tar.gz) and run `KaidoRacer/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/kaido-battle-2/releases/download/v0.1.1/KaidoRacer-macOS-arm64.dmg)
  and copy KaidoRacer to Applications. The app is ad-hoc signed. The
  [macOS ZIP](https://github.com/PipeKnight/kaido-battle-2/releases/download/v0.1.1/KaidoRacer-macOS-arm64.zip) contains the same app for
  RecompLauncher.

Linux and macOS need [build tools](https://github.com/PipeKnight/kaido-battle-2/blob/v0.1.1/README.md#download-and-play). Windows downloads its
tools on first use, more than 260 MB. Setup compiles the game on your computer and prepares the first race. That took 11 minutes on four slow
processor cores. Keep the disc image available for play.

**Choose 60 Hz.** On the game's first menu take "Test NTSC(60Hz)" and press Start (Escape) within ten seconds. At 50 Hz the game runs about
17% slow. That comes from the game, not from this port.

### Controls

Classic controls are the default. Use Space to accelerate, B to brake, A/D to steer, Escape for Start and F1 for the quick menu with quick saves,
resolution and keys. For analog triggers, launch with `--controls racing-triggers`; for a wheel, with `--controls wheel` and F6 to calibrate.
`--help` lists every option.

### What I tested

- **The new picture:** window pictures by day at 59 and 67 km/h and at night in the rain at 108 and 118 km/h, on an NVIDIA card at 3x, compared by
  eye. In 123 pictures in a row of a night race no running digit was mixed with the one before.
- **The game**, with scripted controllers on Linux: from power-on through the career start into Hakone at 50 and 60 Hz, a daytime event and a
  night battle won, an engine part bought and fitted, and money, car, part and results found again after saving and restarting. Partial pressure
  on accelerator and brake works in the game. Most of these runs were made with 0.1.0 or the versions before it.
- **The package:** set up from the finished Linux files with my disc, in an empty folder and over a setup of 0.1.0.

### Known limits

- Not tested by hand: a real controller or wheel, the picture in full screen, and whether sound and films are clean and in step. Nobody has
  watched the new picture in motion on a screen yet.
- Not tested with a disc: a real Windows PC and a Mac. The packages are tested with a made-up program there. Under Wine, the Windows files of
  0.1.0 set the game up from my disc and played the first minutes like the Linux ones.
- Not seen: courses other than Hakone, languages other than English, slower graphics cards, Steam Deck.
- At the very first start the window stays black while the graphics driver prepares itself: 13 to 21 seconds on my busy test computer. Later
  starts took under five seconds there.
- New vector programs are compiled while you play for the first time, which can cause short stutters.
- I have not measured what the new picture costs on a slow graphics card. Try 1x if the game is slow.
- Digits that change faster than about once a second have only half their lines while they run. Dial numbers can miss a line for moments.
- After a lost battle the result screen says "YOU WIN" for one picture before "YOU LOSE". It counts as a loss.

The icon is the game's official cover art. It belongs to its owners, Genki and Konami, and is not covered by the MIT licence.

For reports, the newest file from the `logs` folder helps. Please do not post disc data.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/kaido-battle-2/blob/v0.1.1/README.md) ·
[Tested routes](https://github.com/PipeKnight/kaido-battle-2/blob/v0.1.1/docs/STATUS.md) ·
[Checks and limitations](https://github.com/PipeKnight/kaido-battle-2/blob/v0.1.1/docs/ACCEPTANCE.md)
