This is the first public build of my independent port of Kaido Racer / Kaido Battle 2: Chain Reaction. It needs your own **European PS2 disc
image (SLES-53191, version 1.02)**, as `.iso` or as `.bin` with raw sectors. The Japanese disc (SLPM-65514) is not accepted, because I have none
to test with. No game files or BIOS are included.

I tested this build with programs that press the buttons, on Linux. **Nobody has played it by hand yet.**

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/kaido-battle-2/releases/download/v0.1.0/KaidoRacer-Windows-x64.exe),
  run it and select the disc image. The Easy Setup ZIP contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the AppImage, or extract the tarball and run `KaidoRacer/AppRun`.
- **Apple Silicon, macOS 15+:** open the DMG and copy KaidoRacer to Applications. The app is ad-hoc signed. The macOS ZIP contains the same
  app for RecompLauncher.

Linux and macOS need [build tools](https://github.com/PipeKnight/kaido-battle-2/blob/v0.1.0/README.md#download-and-play). Windows downloads its
tools on first use, more than 260 MB. Setup compiles the game on your computer and prepares the first race. That took 11 minutes on four slow
processor cores. Keep the disc image available for play.

**Choose 60 Hz.** On the game's first menu take "Test NTSC(60Hz)" and press Start (Escape) within ten seconds. At 50 Hz the game runs about
17% slow. That comes from the game, not from this port.

### Controls

Classic controls are the default. Use Space to accelerate, B to brake, A/D to steer, Escape for Start and F1 for the quick menu with quick saves,
resolution and keys. For analog triggers, launch with `--controls racing-triggers`; for a wheel, with `--controls wheel` and F6 to calibrate.
`--help` lists every option.

### What I tested

With scripted controllers on Linux I went from power-on through the career start into Hakone at 50 and 60 Hz, won a daytime event, bought and
fitted an engine part, and found money, car, part and results again after saving and restarting. Partial pressure on accelerator and brake
works in the game. A night battle in the rain ran at 77 to 134 pictures a second on one computer with a strong graphics card, without a window.
I set the game up from the finished Linux package and started it with each setting that the RecompLauncher profile offers.

### Known limits

- I drove night battles to their result but have not won one. What follows a win at night is untested.
- Not tested by hand: a real controller or wheel, the picture in full screen, and whether sound and films are clean and in step.
- Not tested with a disc: a real Windows PC and a Mac. The packages passed a test with a made-up program there. Under Wine, the Windows
  files set the game up from my disc and played the first minutes like the Linux ones.
- Not seen: courses other than Hakone, languages other than English, slower graphics cards, Steam Deck.
- New vector programs are compiled while you play for the first time, which can cause short stutters. Try 1x if the game is slow.
- The game shows every second line per picture, so thin lines and small digits can shimmer.
- After a lost battle the result screen says "YOU WIN" for one picture before "YOU LOSE". It counts as a loss.

The icon is the game's official cover art. It belongs to its owners, Genki and Konami, and is not covered by the MIT licence.

For reports, the newest file from the `logs` folder helps. Please do not post disc data.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/kaido-battle-2/blob/v0.1.0/README.md) ·
[Tested routes](https://github.com/PipeKnight/kaido-battle-2/blob/v0.1.0/docs/STATUS.md) ·
[Checks and limitations](https://github.com/PipeKnight/kaido-battle-2/blob/v0.1.0/docs/ACCEPTANCE.md)
