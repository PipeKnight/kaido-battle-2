**Happy New Year!** 🎄

This is version 1.0.0 of my independent port of Kaido Racer, one of the New Year releases of all my racing ports. Thank you to everyone who played, sent logs and told me what was broken. Many of the fixes in these games started with your reports.

1.0.0 doesn't mean finished. It's a new starting point, and I'll keep improving the games in the new year. Have a great 2027, and drive carefully, at least outside the game!

### Changes since 0.1.3

- **Keyboard made for driving:** W accelerates, S brakes, A and D or the arrow keys steer, Space is the handbrake. Until now Space accelerated and
  B or the left mouse button braked. If you never changed a key, you get the new keys by themselves; if you changed one, all your keys stay as they
  are.
- **A wider picture:** 16:9 with a third more to see at the sides, as Picture format in RecompLauncher or with `--widescreen`. The race display and
  the menus are stretched, because the game has them for 4:3 only. The default stays 4:3.
- **More controllers work:** the game knows the button layouts of about 2,300 controllers from the community's list SDL_GameControllerDB. Any other
  joins when you press a button on it, for example an 8BitDo pad in D-input mode. Wrong buttons can be swapped under F1, Change keys.
- **A controller that was unplugged or ran out of battery** gets its player back when it is connected again, and messages say so. The game does not
  pause by itself then: F1 on the keyboard stops it.
- **Leaving the game:** a short note at the start says that F1 opens the menu, where you can also quit.
- **Start on old graphics chips:** on a Windows computer whose graphics chip has neither Direct3D 12 nor Vulkan, such as the Intel HD Graphics 4400
  of 2013, the start could crash. Now the processor draws, and a note says what is missing. Without such a card the game is still too slow to play.
- **European discs with another version of the program** are no longer refused. The setup says that this version was not tested and goes on.
- **Folders:** on Linux the game can be set up in a folder whose path has an apostrophe, a round bracket or an ampersand in it.
- **Options without a disc:** a start with options such as `--widescreen` takes the disc image of the last start without options.
- **Windows:** no empty console window stands beside the game any more when RecompLauncher starts it.
- **Speed:** drawing takes a little less processor time, and saving to the memory card no longer causes a small hitch about a second later. A second
  that runs too slowly leaves a line in the log that helps me find the reason.

**Coming from an earlier version:** the first start sets the game up once more, which takes as long as the first time, so keep the disc image at
hand. Your memory card, settings and quick saves stay.

### Your disc

The port needs your own **European PS2 disc image of Kaido Racer (SLES-53191)**, as `.iso` or as `.bin` with raw sectors. Version 1.02 is the one I
tested. The Japanese disc (Kaido Battle 2: Chain Reaction, SLPM-65514) is not accepted, because I have none to test with. No game files or BIOS are
included.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/kaido-battle-2/releases/download/v1.0.0/KaidoRacer-Windows-x64.exe),
  run it and select the disc image. The
  [Easy Setup ZIP](https://github.com/PipeKnight/kaido-battle-2/releases/download/v1.0.0/KaidoRacer-Easy-Setup-Windows-x64.zip) contains that same
  EXE and the RecompLauncher profile.
- **Linux x64:** run the
  [AppImage](https://github.com/PipeKnight/kaido-battle-2/releases/download/v1.0.0/KaidoRacer-Linux-x64.AppImage), or extract the
  [tarball](https://github.com/PipeKnight/kaido-battle-2/releases/download/v1.0.0/KaidoRacer-Linux-x64.tar.gz) and run `KaidoRacer/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/kaido-battle-2/releases/download/v1.0.0/KaidoRacer-macOS-arm64.dmg)
  and copy KaidoRacer to Applications. The app is ad-hoc signed. The
  [macOS ZIP](https://github.com/PipeKnight/kaido-battle-2/releases/download/v1.0.0/KaidoRacer-macOS-arm64.zip) contains the same app for
  RecompLauncher.

You need a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal. Windows downloads its build tools on first use, more than 260 MB, and so
does Linux if the system lacks them, 320 MB; Linux needs Python 3.10+ and curl. macOS needs
[build tools](https://github.com/PipeKnight/kaido-battle-2/blob/v1.0.0/README.md#download-and-play). Setup compiles the game on your computer and
prepares the first race. That took 11 minutes on four slow processor cores. Keep the disc image available for play.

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

- **The finished files,** before they go online: a whole setup with my disc in an empty folder, an update over 0.1.3 with its saves, and a start with
  each setting of RecompLauncher.
- **A race at 16:9** on an NVIDIA card, driven with the new keys. Nothing is missing at the sides in a race by day and one at night.
- **SteamOS:** with version 0.1.3 I ran the whole setup with only the programs of a published SteamOS package list in reach.
- **The Windows program**, under Wine on Linux: it accepts my disc as `.iso` and as `.bin`, refuses two other games and a file without a disc, and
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
- New vector programs are compiled while you play for the first time, which can cause short stutters.
- Speed is measured in one night race on one computer, with slow processor cores and an NVIDIA RTX 4000 SFF Ada: 3x was just quick enough for
  60 Hz with four cores, 2x with two, and 4x was too much. A weaker graphics card was not tried. Try 1x if the game is slow.
- Digits that change faster than about once a second have only half their lines while they run. Dial numbers can miss a line for moments.
- After a lost battle the result screen says "YOU WIN" for one picture before "YOU LOSE". It counts as a loss.

The icon is the game's official cover art. It belongs to its owners, Genki and Konami, and is not covered by the MIT licence.

For reports, your system, your graphics card and the newest file from the `logs` folder help. Please do not post disc data.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/kaido-battle-2/blob/v1.0.0/README.md) ·
[Tested routes](https://github.com/PipeKnight/kaido-battle-2/blob/v1.0.0/docs/STATUS.md) ·
[Checks and limitations](https://github.com/PipeKnight/kaido-battle-2/blob/v1.0.0/docs/ACCEPTANCE.md)
