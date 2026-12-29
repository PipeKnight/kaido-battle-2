This update fixes a **Windows start error**: with 1.0.1 the game may not start from RecompLauncher and say "[WinError 50] The request is not supported". If you
play Kaido Racer on Windows, please take it.

### Changes since 1.0.1

- **Windows:** the game starts from RecompLauncher again, also when it said "[WinError 50] The request is not supported" or "[WinError 6] The handle is invalid" after a finished
  setup. The mistake was in my own start program. I'm sorry about that.

**After the update the first start sets the game up once more,** which takes as long as the first time. Keep the disc image at hand. Your memory card, keys, settings and
quick saves stay.

If you come from 1.0.0 or earlier: since 1.0.1 the 60 Hz choice on the game's first menu works, so the game runs at its proper speed there. 60 Hz needs a fifth more
pictures in the same time; if the game gets slow, choose a lower resolution under F1.

### Your disc

The port needs your own **European PS2 disc image of Kaido Racer (SLES-53191)**, as `.iso` or as `.bin` with raw sectors. Version 1.02 is the one I
tested. The Japanese disc (Kaido Battle 2: Chain Reaction, SLPM-65514) is not accepted, because I have none to test with. No game files or BIOS are
included.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/kaido-battle-2/releases/download/v1.0.2/KaidoRacer-Windows-x64.exe),
  run it and select the disc image. The
  [Easy Setup ZIP](https://github.com/PipeKnight/kaido-battle-2/releases/download/v1.0.2/KaidoRacer-Easy-Setup-Windows-x64.zip) contains that same
  EXE and the RecompLauncher profile.
- **Linux x64:** run the
  [AppImage](https://github.com/PipeKnight/kaido-battle-2/releases/download/v1.0.2/KaidoRacer-Linux-x64.AppImage), or extract the
  [tarball](https://github.com/PipeKnight/kaido-battle-2/releases/download/v1.0.2/KaidoRacer-Linux-x64.tar.gz) and run `KaidoRacer/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/kaido-battle-2/releases/download/v1.0.2/KaidoRacer-macOS-arm64.dmg)
  and copy KaidoRacer to Applications. The app is ad-hoc signed. The
  [macOS ZIP](https://github.com/PipeKnight/kaido-battle-2/releases/download/v1.0.2/KaidoRacer-macOS-arm64.zip) contains the same app for
  RecompLauncher.

You need a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal. Windows downloads its build tools on first use, more than 260 MB, and so
does Linux if the system lacks them, 320 MB; Linux needs Python 3.10+ and curl. macOS needs
[build tools](https://github.com/PipeKnight/kaido-battle-2/blob/v1.0.2/README.md#download-and-play). Setup compiles the game on your computer and
prepares the first race. That took 12 to 16 minutes on four slow processor cores. Keep the disc image available for play.

**Choose 60 Hz.** On the game's first menu take "Test NTSC(60Hz)" and press Start (Escape) within ten seconds. At 50 Hz the game runs about
17% slow. That comes from the game, not from this port.

**Choose 2x or 3x as the resolution** under F1. 4x needs a strong graphics card.

### Driving

| Key | In a race | In the menus |
| --- | --- | --- |
| W / S | accelerate / brake | choose / back |
| A, D or left and right arrow | steer | move |
| Up and down arrow | | move |
| Space | handbrake | |
| C | change the view | back |
| B | look back | |
| Escape | pause | Start |
| Enter / Backspace | | choose / back |
| F1 | quick saves, picture, resolution, keys, quit | the same |

The game accelerates and chooses with the same button, so the up arrow cannot accelerate. A controller has the layout of the PS2: Cross
accelerates, Square brakes. For analog triggers, launch with `--controls racing-triggers`; for a wheel, with `--controls wheel` and F6 to calibrate.
`--help` lists every option.

### What I tested

**Nobody has played it by hand yet.** I tested with programs that press the buttons, on Linux.

- **The start on Windows,** on two versions of Windows Server, with a made-up program in place of the game: 1.0.1 hands on an input that Windows refuses, this
  version does not. I have not started the game itself from RecompLauncher on a Windows PC.
- **A night battle against a rival** with this version, from power-on to the result: won, and in 114 pictures and all of the sound the same as with 1.0.1.
- **Saving and loading** with this version: a career saved in the game's own menu loads after a new start.
- **An update over 1.0.1:** memory card, keys, remembered disc and quick saves stayed as they were. It took 23 minutes on a busy computer.
- **50 and 60 Hz,** with 1.0.1: from power-on into the first race the game makes 60 pictures in a second of its own time at 60 Hz and 50 at 50 Hz. **Nobody has timed a race in a
  window at full speed.**
- **The disc check:** it accepts my disc and refuses copies of it that end too early.
- **A race at 4:3 and at 16:9** with this version, in a window on an NVIDIA card. Nothing is missing at the sides in a race by day, and with 1.0.0 in one at night.
- **SteamOS:** with version 0.1.3 I ran the whole setup with only the programs of a published SteamOS package list in reach.
- **The Windows program** of this version, under Wine on Linux: it accepts my disc as `.iso` and as `.bin`, refuses two other games and a file without a disc, and
  the setup begins. The whole setup ran through it with an earlier version. The build tools were already in place, because Wine cannot run their
  download.
- **The game**, with scripted controllers on Linux and mostly with earlier versions: from power-on through the career start into Hakone at 50
  and 60 Hz, a daytime event and a night battle won, an engine part bought and fitted, and money, car, part and results found again after saving
  and restarting. Partial pressure on accelerator and brake works in the game.

### Known limits

- **A real SteamOS or Steam Deck, AMD and Intel graphics cards are untested.** If it does not work for you there, please send me the newest file from the
  `logs` folder.
- Not tested by hand: a real keyboard, controller or wheel, the picture in full screen, and whether sound and films are clean and in step. Nobody has
  watched the game in motion on a screen yet.
- Not tested with a disc: a real Windows PC and a Mac. The packages are tested with a made-up program there. Under Wine, the Windows files of
  0.1.0 played the first minutes like the Linux ones.
- Not seen: courses other than Hakone, languages other than English, slower graphics cards.
- After an update of the graphics driver, the window can stay black for longer once more at the next start.
- Speed is measured in one night race on one computer, with slow processor cores and an NVIDIA RTX 4000 SFF Ada: 3x was just quick enough for
  60 Hz with four cores, 2x with two, and 4x was too much. A weaker graphics card was not tried. Try 1x if the game is slow.
- Digits that change faster than about once a second have only half their lines while they run. Dial numbers can miss a line for moments.
- After a lost battle the result screen says "YOU WIN" for one picture before "YOU LOSE". It counts as a loss.

The icon is the game's official cover art. It belongs to its owners, Genki and Konami, and is not covered by the MIT licence.

For reports, your system, your graphics card and the newest file from the `logs` folder help. Please do not post disc data.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/kaido-battle-2/blob/v1.0.2/README.md) ·
[Tested routes](https://github.com/PipeKnight/kaido-battle-2/blob/v1.0.2/docs/STATUS.md) ·
[Checks and limitations](https://github.com/PipeKnight/kaido-battle-2/blob/v1.0.2/docs/ACCEPTANCE.md)
