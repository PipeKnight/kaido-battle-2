> **DRAFT, 1 January 2027. Nothing of this is released, and the number 1.0.5 is not fixed. Delete this block before the release.**
>
> What GitHub checked without a disc, up to commit 59c5019: the packages on Windows, Linux and macOS, and the tests of the disc reader and the setup.
> The start window and the change of Auto came after that: the window passes its own checks, and the test of Auto passes on Linux and macOS. A package run that is
> green on all three systems is still needed.
>
> Still to be checked with the real disc. A point that fails or is left out also changes the text below:
>
> 1. **Disc reader, game:** the opening film to the title (8,600 frames) and the recorded drive of 1.0.4, once with a normal and once with a slow disk. Same
>    pictures, sound and checkpoints as with the old reader.
> 2. **Disc reader, window:** a start with a slow disk, and how long the game waits for the disc.
> 3. **Setup:** a whole one from the finished Linux package with all 178 places for vector programs. The next start has to load every program that was made.
> 4. **A race or battle against an opponent** from power-on to the result, with the finished files of exactly this version. Pictures and sound as with 1.0.4.
> 5. **Save and load** in the game's own menu.
> 6. **Update over 1.0.4:** memory card, keys, remembered disc and quick saves stay. A career and a quick save from before load.
> 7. **Every setting** of RecompLauncher, and every choice of the start window: the game starts with it.
> 8. **The log:** the line under "slow second" names the disc when the disk is slow.
> 9. **The EXE, under Wine or on Windows:** the start window takes the disc as `.iso` and as `.bin`, refuses another game, and the setup runs through.
> 10. **A graphics card:** one start in a window, and one with Auto while programs are still being compiled: it stays at 2x, and how many slow calls a picture has
>     then and later. Without a card in the test computer this stays open, and the text has to say so.

**On Windows a start window now has your disc image and the main settings.** Choppy moments because of a slow disk should become fewer, on every system.

### Changes since 1.0.4

- **Start window on Windows:** a double-click now shows your disc image, full screen, picture format, start in 60 Hz, resolution, VSync, controls and the
  graphics interface in one window. It remembers your choices. "As set in the F1 menu" leaves a setting to the game's own menu, as before. If the image
  is missing or is another game, the window says so and stays open. You can switch it off; hold Ctrl while you start the program to see it again. Starts from RecompLauncher
  and with options are as they were.
- **Slow disks:** the disc image is now read beside the game and ahead of it, up to 4 MB where the game reads on in a row, such as in the opening film. A short stop of the disk
  then no longer has to hold the picture. A disk that stops for longer, or just when the game jumps to a new place on the disc, still does.
- **Resolution "Auto"** no longer takes the compiling of parts of the game for a slow graphics card. Until now it could go from 2x to 1x because of that and stay there until you
  closed the game.
- **Setup on slow computers:** preparing the first race no longer ends after an hour in all, but only after an hour in which nothing moved. Time in which the computer sleeps does
  not count. Until now such a setup went on without the rest, and the game could stutter while it compiled that during play.
- **The setup prepares more of the game's vector programs:** 178 places where one can start instead of 157. No drive that I recorded needed one of the new ones. If another
  part of the game does, it no longer has to be compiled while you play.
- **The log says why a second was slow:** it waited for the disc, the screen, the graphics card or the game itself. That helps me with reports.

**After the update the first start sets the game up once more,** which takes as long as the first time. Keep the disc image at hand. Your memory card, keys, settings and
quick saves stay.

### Your disc

The port needs your own **European PS2 disc image of Kaido Racer (SLES-53191)**, as `.iso` or as `.bin` with raw sectors. Version 1.02 is the one I
tested. The Japanese disc (Kaido Battle 2: Chain Reaction, SLPM-65514) is not accepted, because I have none to test with. No game files or BIOS are
included.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/kaido-battle-2/releases/download/v1.0.5/KaidoRacer-Windows-x64.exe),
  run it, select the disc image in the start window and press "Start the game". The
  [Easy Setup ZIP](https://github.com/PipeKnight/kaido-battle-2/releases/download/v1.0.5/KaidoRacer-Easy-Setup-Windows-x64.zip) contains that same
  EXE and the RecompLauncher profile.
- **Linux x64:** run the
  [AppImage](https://github.com/PipeKnight/kaido-battle-2/releases/download/v1.0.5/KaidoRacer-Linux-x64.AppImage), or extract the
  [tarball](https://github.com/PipeKnight/kaido-battle-2/releases/download/v1.0.5/KaidoRacer-Linux-x64.tar.gz) and run `KaidoRacer/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/kaido-battle-2/releases/download/v1.0.5/KaidoRacer-macOS-arm64.dmg)
  and copy KaidoRacer to Applications. The app is ad-hoc signed. The
  [macOS ZIP](https://github.com/PipeKnight/kaido-battle-2/releases/download/v1.0.5/KaidoRacer-macOS-arm64.zip) contains the same app for
  RecompLauncher.

You need a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal. Windows downloads its build tools on first use, more than 260 MB, and so
does Linux if the system lacks them, 320 MB; Linux needs Python 3.10+ and curl. macOS needs
[build tools](https://github.com/PipeKnight/kaido-battle-2/blob/v1.0.5/README.md#download-and-play). Setup compiles the game on your computer and
prepares the first race. That took 12 to 16 minutes on four slow processor cores. Keep the disc image available for play.

**Choose 60 Hz.** Switch on "Start in 60 Hz" in the start window, in RecompLauncher or under F1, where it counts from the next start. Or take "Test NTSC(60Hz)" on the game's first menu and press
Start (Escape) within ten seconds. At 50 Hz the game runs 17 % slow. That comes from the game, not from this port.

**Choose 2x or 3x as the resolution** in the start window or under F1. 4x needs a strong graphics card.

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
accelerates, Square brakes. For analog triggers or a wheel choose "Controls" in the start window, or launch with `--controls racing-triggers` or
`--controls wheel`; F6 calibrates a wheel.
`--help` lists every option.

### What I tested

**Nobody has played it by hand yet.** I tested with programs that press the buttons, on Linux.

New in this version, without the game:

- **The disc reader:** reads in order, late answers, jumps and the end of the image, with a made-up disc, on Windows, Linux and macOS.
- **The setup on a slow computer:** with a made-up program and clock, more than two hours with a sign of life every 100 seconds, and a night in which the computer sleeps.

With 1.0.4 and earlier versions:

- **Picture format in the F1 menu,** in a window on an NVIDIA card: a new start that keeps 16:9, and back to 4:3 during a race. `--widescreen` starts with 16:9 whatever the menu had. The race display and
  the menus were compared from power-on into the first event. The switch to 16:9 in the middle of a race and of a night battle was looked at with the software renderer.
- **Start in 60 Hz:** switched on, the game goes from power-on through the career start into its first event at 60 Hz, and a recorded drive wins it with 6,370 points, as
  it does with 60 Hz chosen in the game's own menu. Switched off, the first menu offers both as before. The line in the F1 menu keeps its choice for the next start.
- **50 against 60 Hz:** a recorded drive wins the first event with the same 6,370 points in both, and a night battle takes the same time on the race
  clock. Careers saved in one mode load in the other. In the first 87 seconds the sound has the same
  pitch and length, and the opening film stays within a third of a second of its sound.
- **The vector programs:** a night battle and a daytime event from power-on to the result, with the same timing and sound as before.
- **The returning sound:** on Linux, with sound servers that were ended, frozen or started late during a race. Not with real headphones, and not on Windows or macOS.
- **A second start** while the game runs is refused in about two seconds, with the real game on Linux. The first game goes on, and the next start after it works.
- **An update from 1.0.3 to 1.0.4:** memory card, keys, remembered disc and quick saves stayed as they were. A quick save and a career from before the update load.
- **All launcher settings:** the game starts with each of them.
- **A whole night battle against a rival,** from power-on to "YOU WIN": the same timing and sound as with 1.0.3. 216 of 285 pictures are identical; the others differ in the fences.
- **A new save in the game's own menu:** the same card, pictures and sound as with 1.0.3, and the career loads.
- **The display settings in the F1 menu,** in a window on an NVIDIA card: window size, VSync, the shown speed and 16:9 count at once and are there again at the next start.
- **Closing the game while it compiles,** on Linux: no compiler is left a second later.
- **The start on Windows,** with 1.0.2, on two versions of Windows Server and with a made-up program in place of the game: usable however it is started. I have not started
  the game itself from RecompLauncher on a Windows PC.
- **50 and 60 Hz,** with 1.0.1: from power-on into the first race the game makes 60 pictures in a second of its own time at 60 Hz and 50 at 50 Hz. **Nobody has timed a race in a
  window at full speed.**
- **The disc check:** it accepts my disc and refuses copies of it that end too early.
- **A race at 4:3 and at 16:9** with 1.0.2, in a window on an NVIDIA card. Nothing is missing at the sides in a race by day, and with 1.0.0 in one at night.
- **SteamOS:** with version 0.1.3 I ran the whole setup with only the programs of a published SteamOS package list in reach.
- **The Windows program,** under Wine on Linux: the whole setup runs through, and the game starts afterwards. The build tools were already in place, because Wine cannot run their
  download. That it accepts my disc as `.iso` and as `.bin` and refuses other games was tested with 1.0.3.
- **The game**, with scripted controllers on Linux and mostly with earlier versions: from power-on through the career start into Hakone at 50
  and 60 Hz, a daytime event and a night battle won, an engine part bought and fitted, and money, car, part and results found again after saving
  and restarting. Partial pressure on accelerator and brake works in the game.

### Known limits

- At 16:9 the frame around the SP bars of a battle is wider than the bars: a full bar ends a little before its frame does.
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

[Setup and controls](https://github.com/PipeKnight/kaido-battle-2/blob/v1.0.5/README.md) ·
[Tested routes](https://github.com/PipeKnight/kaido-battle-2/blob/v1.0.5/docs/STATUS.md) ·
[Checks and limitations](https://github.com/PipeKnight/kaido-battle-2/blob/v1.0.5/docs/ACCEPTANCE.md)
