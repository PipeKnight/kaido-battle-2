# Status, 2 January 2027

The current version is 1.0.5. The European edition boots, and a test driver wins the first daytime event and a night battle with pad input only.
Buying a part, saving and reloading after a full restart work. **No person has played it.** Every result below comes from Linux, most of them without
a window, on SLES-53191.

## New in 1.0.5

What is still open for this version stands in [ACCEPTANCE.md](ACCEPTANCE.md). The checks below ran with commit 18f967b; the code of the game and its setup has not changed since.

- **Start window on Windows:** started without options, the program shows one window instead of the choice of a file: disc image, full screen, picture
  format, start in 60 Hz, resolution, VSync, controls and graphics interface. It can be switched off; Ctrl held at the start or `--settings` brings it back.
  An image that is missing or is another game is named in the window, which stays open. `packaging/StartWindow.cs` comes from my WRC II Extreme port; new
  here is only that "Browse..." also shows `.bin`. `tests/windows_folder.py` uses the window as a player would, and `tests/test_tools.py` checks that the
  program knows every option it can give. On GitHub's Windows the window is built, and
  the checks with a made-up game pass; its picture shows no text cut off. The finished EXE, marked as downloaded, starts the
  setup of a made-up disc after a click on "Start the game". A start from there with the real game has not been tried.
- **Auto resolution:** pictures during which vector programs are still being compiled no longer count (`patches/auto-compiling.patch`, from my TOCA Race
  Driver 3 port; test `ps2autoscaletest`). Auto could take the compiling for a slow graphics card, go from 2x to 1x and stay there until the game was closed.
  The limit, 200 slow calls a picture, was measured in TOCA Race Driver 3 only. The test passes on Windows, Linux and macOS. **Not tried in this game yet.**
- **Slow seconds:** below "[video] slow second" the log now names what that second waited for: the disc, the screen, the card or the game itself
  (`patches/slow-second-parts.patch`, from my older racing ports; test `ps2secondpartstest`). With the slow disk below, the log names the disc: 1,115 ms of a
  second that took 1.32 s.
- **Vector programs:** the setup prepares 178 places where one can start instead of 157: also those behind a stop with the D or T bit (found with
  Tokyo Xtreme Racer Zero) and those whose address the code puts into a register for a jump (found in Bomberman Kart). No recorded drive of Kaido needed
  one of them. The 21 new ones all compile, in 45 s with two jobs on a busy server. A whole setup from a
  Linux package of commit 18f967b made all 178 in 19 minutes with four jobs, and the next starts loaded all 178. No run above had to compile one later.
- **Slow computers:** preparing the vector programs no longer ends after an hour in all. It ends only after an hour without a new picture, program or line
  in the log, and hours in which the computer sleeps do not count (found in Tourist Trophy). Tested with a made-up program and clock on
  Windows, Linux and macOS; the whole setup above went through with it, but was far too quick to reach the limit.
- **Slow disks:** the disc image is read by a thread of its own, which stays up to 4 MB ahead where the game reads on in a row
  (`patches/disc-beside.patch`, the common form of my racing ports; test `ps2discbesidetest`). Checked on 2 January 2027 with the program that the setup
  of commit 18f967b made, on Linux, drawn by the processor. The slow disk is made up: every tenth read takes 0.4 s longer.

| Check | Result |
| --- | --- |
| From power-on through the whole opening film to the title, 8,600 frames without a window | With the slow disk 43 pictures, the sound and all 573 checkpoints as without the thread and with a fast disk; the last pictures show the end of the film and "Press Start Button" |
| Loading a career and driving, 3,301 frames, with the slow disk | 66 pictures and the sound the same as in 1.0.4 |
| A night battle against a rival, from five seconds after its start to "YOU WIN" and back to the parking area, 4,881 frames | 244 pictures and the sound the same as in 1.0.4. From power-on, 222 pictures up to frame 22,200, shortly before the battle, are the same too; the 1,420 frames between were not compared |
| Saving the career in the game's menu, a restart and loading it | 105 pictures and both sounds the same as in 1.0.4 |
| The same start in a window, 4,000 frames, which end in the film, with the slow disk | All 266 checkpoints of the recording as without the slow disk. The game waited 4.9 s for the disc in all. An earlier form waited 4.7 s in 5,600 frames, and 47.4 s without the thread |

  A disk that stops for longer than the lead, or at a read in a new place, still holds the picture. Not tried with a real hard disk that sleeps.

## Disc

| | |
| --- | --- |
| Edition | Kaido Racer (Europe), SLES-53191, version 1.02, PAL, five languages |
| Image | 2,952,003,584 bytes, SHA-256 `68156547d415fdb48c3237d3b8c7de5a7e269af15caca0aa5b90411f7428be38` |
| Boot program | `SLES_531.91`, 2,552,240 bytes, SHA-256 `1338416f75356e455a2add4e0712753695eb125f8fd8b7495a5dc8c32ad06094` |
| Contents | 123 files; `BUILD.DAT` with `BUILD.TOC`, PSS movies, 14 IOP modules, no second EE program, no debug symbols |

The image matches the CRC in its archive. Image and boot program also match the SHA-1 sums that
[Kaido-Decomp-Racer](https://github.com/ShawnDarr96/Kaido-Decomp-Racer) publishes for this edition.
The packaged disc check accepts this image. It refuses seven other PS2 games (SLES-51302, SLPM-65268, SLPM-65897, PBPX-95201, SLUS-21449,
SLPS-20185, SCES-51684) and names the serial it found; a file of zeros is refused because it holds no disc file system.
An image that ends before the last of the game's files is refused with a clear message (after a finding by João Alano in moesuito/gt4-staticrecomp,
commit 516e58a; no code taken). Without that the game starts and then waits for ever for the first film or course behind the cut. My disc and its
padded and raw forms are accepted, copies of it that lack the last 256 MB or more than 1 GB are refused.
**Japan (SLPM-65514): untested, no disc.** `inspect_disc.py` accepts its ID by design only.

## Translation

- 144 units, 55,665 entries, 521,112 instructions. 262 extra seeds from `tools/scan_entries.py`, all accepted.
- The translator also reports 4,868 rejected candidates. They are data words between the two code blocks, not seeds I gave it.
- The only unsupported instructions are two `TLBWI` in the SDK kernel patch, which the runtime replaces. No run reached them.
- 205 static constructors sit in a second code block behind the data. Without the scan the game stops on frame 0 at 0x00368580.
- No run since then met untranslated code.

## Observed (software renderer, fixed clock, scripted pad)

Language menu, 50/60 Hz menu, logos, legal screens, opening movie, title, main menu, new Conquest game, account name,
story, home menu, new car dealer, purchase of a Daihatsu Mira (1,800,000 to 510,000 CP), course movie, garage, course select,
Turbo Festa entry (Hakone downhill, 1.3 km), grid and countdown. Inputs: `tests/grid.inputs`.
The guest clock runs at 5.9 million cycles a frame, which is the PAL rate.

| Check | Result |
| --- | --- |
| Turbo Festa won | 1st, 6,370 points of 3,500 needed, prize 50,000 CP, balance 510,000 to 560,000 CP. The event ends as soon as the target is reached, here after two of seven corners; a second win ended the same way, and two runs below the target drove the whole course |
| Replay of the win | `tests/turbo-festa-win.inputs` from a cold boot, no driver program: the result picture is identical |
| Turbo Festa, whole course | 5th, 530 points, 2,000 CP: `tests/turbo-festa.inputs`. Replayed from a cold boot in one go: the last picture is identical |
| Save and full restart, after the win | New process, card copied: 560,000 CP, Monday of day 1, 5 fans, car mileage 0.291 km. The event list shows Turbo Festa with its 1st place mark |
| Part | Engine S Level 1 for 200,000 CP: 64 to 86 PS, 10.1 to 13.3 kgm, 700 to 702 kg. After save and full restart: 86 PS, "S Level 1" under Equipment, 312,000 CP. On the road, same driver program: 19.3 instead of 17.9 m/s at the same point of the first straight, highest reading 20.4 instead of 19.4 m/s |
| Night battle | Rival Taichi Yumoto (Sepia Bullet) challenged in the Hakone parking area for 70,000 CP. Driven in the rain for 24.8 s until the gauge was empty: "YOU LOSE", the bet is taken, back to the parking menu. Road, rain, headlights and both cars look right in 14 pictures (software). `tests/night-battle.inputs` plays all of it from a cold boot, 25,836 frames, with an identical result picture |
| Night battle won | Compact Giant, downhill in the rain, 50.562 s: "YOU WIN" stays on the result screen, the game pays the bet of 7,000 CP (17,000 to 24,000 CP) and the sound source Guitar05, then returns to the parking area. The car had Engine S Level 1, wet tyres Level 3 front and rear and weight reduction Level 1. One of eight drives with different settings of the driver program won (`--wait --rival --course hakone-night --top 60 --grip 15 --hairpin 10 --brake 8 --cut 2.5 --gain 2`). `tests/night-battle-win.inputs` plays all of it from a cold boot without the driver program, 28,500 frames: 37 of 37 pictures from the battle to the result are identical |
| Graphics card against software | Showroom: no pixel differs by more than 2 levels. Start line: 4 pixels do |

Points come from drifting. "Collision bonus" pays 1,000 and 2,000 points in the winning run; nobody has compared that with a console.

**50 Hz speed:** the event countdown loses one second per 60 frames while the disc runs at 50 frames a second, so the game is about 17%
slow in 50 Hz mode. This is the game's own doing: its car update passes a fixed 1/60 s per frame (read in Kaido-Decomp-Racer).

**60 Hz mode:** "Test NTSC(60Hz)" on the first menu, then Start within ten seconds; Cross cancels the test. From a cold boot the game keeps
the mode through the career start into Turbo Festa, and the car drives (software renderer, 9,900 frames, 49 pictures viewed). The guest
runs 4.91 million cycles per frame there against 5.90 million in 50 Hz mode, which is 60 frames a second. With the fixed step of 1/60 s the
game therefore plays at its intended speed only in this mode. See the comparison below.

**60 Hz had no effect in the packages up to 1.0.0.** The measurement above used the runner without its option `--pal`. The setup and the start of
the packages passed that option, and it holds the runner at 50 pictures a second whatever video mode the game sets. So the game took the choice,
showed the 60 Hz picture and went on 17% slow. Now neither `--pal` nor `--ntsc` is passed, and the game's own video mode sets the rate. With the
players' command: 60 Hz chosen, 4.915 million cycles for every picture from the choice into the race
(1.0.0: 5.898); 50 Hz chosen, 5.898 million as before. The game asks for 60 Hz twice at the start, then for 50 Hz, whatever the player does, so only
its last request counts. These are all requests from power-on into the first race, by picture: 60 Hz chosen, 0: 60, 17: 60, 21: 50, 263: 60;
"Start Game" without a choice, 0: 60, 17: 60, 21: 50. The same without any button, and with a choice of the language only. "Test NTSC(60Hz)" that
nobody confirms goes back to 50 Hz after ten seconds.
A quick save holds the rate too, and those of 1.0.0 hold 50 in both modes. `patches/rate-after-load.patch` takes the rate from the video mode that
the save also holds: a save made with 60 Hz chosen ran at 5.898 million cycles
before the patch and runs at 4.915 million with it, one made at 50 Hz stays at 5.898. Its test needs no game data: `ninja ps2stateratetest`.

In the window of a package built for 1.0.1, updated over a home of 1.0.0, quick saves that the program of 1.0.0 had made shortly before a race loaded
with F8: 4.91 million cycles a picture for the one with 60 Hz chosen, 5.89 million for the one at 50 Hz. The start countdown shows thousandths of a
second and goes down by 1/60 s with every picture.
The game asks for the mode at every start, also with a memory card.

**50 and 60 Hz compared (after 1.0.2).** The speed of this game hangs on the picture rate: every picture moves it on by 1/60 s in both modes. So 60 Hz is its right speed, and
50 Hz is slow. Software renderer, presses exact to the picture:

| What | Result |
| --- | --- |
| Turbo Festa, the same recorded drive after "Test NTSC(60Hz)" | The same speed, points and place in all 21 pictures compared from the start light to the goal, 73 pictures apart. 1st with 6,370 points in both modes. The drive takes 1.2 times as long at 50 Hz |
| Night battle in the rain | Won in 50.562 s of the race clock in both. Here the runner held 60 pictures a second over a quick save made at 50 Hz; the battle was not reached from the 60 Hz menu |
| Sound from power-on through 87 s with the opening film | Same pitch and length: pieces of two seconds are found again with a likeness of 1.00 |
| Opening film, picture against sound | Between 0.14 s earlier and 0.31 s later at 60 Hz than at 50 Hz. It does not run away: the game brings both together again after about 55 s |
| Career | Saved at 50 and loaded at 60, and the other way round: same car, same money |

Fades and sparks also go by pictures, so at 50 Hz they are slow like the rest. Not tried at 60 Hz: ghosts and replays made in the other mode, rumble, the ending, other courses.
Engine and music overlap in a race, so its sound was compared only roughly: the music keeps its tempo.

**Picture format in the F1 menu (for 1.0.4).** `patches/picture-format.patch`, from my Enthusia port (0d604de), joined by hand with the line for 60 Hz. The runner gets the four widths of the view for both
formats and writes those of the shown one before every picture. The choice stands in `keys.ini`; `--widescreen` goes before it. Seen in windows of 960 x 720 and 1280 x 720 on an NVIDIA card: a race by day
switched to 16:9, started again in 16:9 and switched back, a night battle and the first menus with `--widescreen`. The window changes its shape with the picture. The test of pad and menu (212 checks) covers
the line and the file.

**Race display and menus at 16:9 (for 1.0.4).** Kaido draws the 3D view or the background of a menu into one buffer, copies it to the shown one in strips and puts dials, lettering and buttons on top,
see-through and at depth 0 or 1. With `patches/keep-shapes.patch` the runner draws those shapes at three quarters of their width, towards the middle, as long as 16:9 is shown. Long bars still reach the
edge, the map is narrowed together with its window, and the mirror, which has the new width already, stays. The rules stand in `runtime/src/gs/flat_layer.hpp` and know no address of the game; their test is
`ps2flatlayertest`. A recorded drive from power-on through the career start and the first event, 12,400 pictures, one of 300 looked at: at 4:3 all 41 are the same as without the patch; at 16:9 the race
display, the menus, the messages and the results have the shape they have at 4:3. Still stretched: films, full-screen pictures such as the legal notes, the loading picture and the backgrounds of the menus.
With an NVIDIA card the first 8,800 pictures of that drive are practically the same (29 looked at). Switched with F1 in the middle of a race by day and of a night battle, seen in windows with the software
renderer, and back to 4:3 on the card. In a battle the frame around the two SP bars still reaches the edges, so a full bar ends before its frame does. The patch takes 0.75 % more processor instructions.

**Display settings in the F1 menu (for 1.0.4).** `patches/f1-display-settings.patch`, from my Battle Gear 3 port (88f03f4), joined by hand with the lines for picture format and 60 Hz: full screen, window
size, VSync, less input lag and the pictures a second. New here is `patches/window-size-format.patch`: a chosen window size follows the switch between 4:3 and 16:9 and opens in the right shape at the next
start; a window pulled to a size of its own stays. Tried with real key presses in the middle of a race, in windows on an NVIDIA card and through SDL: every line counts at once and after a new start, what the
start was given is locked, and sizes went 960 x 720, 1280 x 960, 1706 x 960 and back. Quick save and load, full screen, a hidden window and quitting do not hang, with and without less input lag. Without a
choice 400 pictures of a race end in the same state as without the patch, and the 8 pictures compared are the same. Not tried: how much sooner a press shows, and Windows and macOS with the game.

**The folder of the game's files and the clean-up (for 1.0.4).** `packaging/GameFolder.cs`, `tools/tidy.py` with its list of the build tools, and their tests come from my ports of The Fast and the Furious and
Racing Battle: C1 Grand Prix (6abdd6f). On Windows the first start asks for the folder, `--move` or Shift moves an installation, and `--where` lists it. New here: the folder of another port of mine, known by
its memory card, is refused. After a finished setup the files of the build go, on Windows also CMake, Ninja, the downloads and the parts of the compiler for other systems; a build that broke off goes with the
next finished one. On Windows 11, with a stand-in for the build tools and the game: 55 checks of the folder and eight of the start program passed.

**A setup that was broken off, in a folder with square brackets (for 1.0.4).** There every start of the Windows program runs a copy of CMake of its own, and the build folder names the one it was made with. `forget_old_places()`
in `tools/build.py` makes the build files anew when that is not the CMake that runs now, and keeps the compiled objects. From my Rumble Racing port (559d0dd), with its tests.

**Waiting threads on a Mac (for 1.0.4).** `patches/mac-wake.patch` and `patches/queue-stress-stopped-thread.patch`, from my Racing Battle: C1 Grand Prix port (91f3246), unchanged. The package check now
runs `ps2queuestresstest` on all three systems, which looks for lost wake-ups. The time won in the game is not measured.

**The downloaded program on Windows (for 1.0.4).** `tests/windows_first_setup.py` starts the finished EXE with the mark that Windows gives to downloads, once as RecompLauncher does and once without options, up
to the first step of the compiler. GitHub's Windows did both on 30 December 2026 (commit 8c3ccf6, run 52711381376): in the first case it loaded and unpacked the four build tools, in the second it found
them in place, and both times the compiler began. The disc is a made-up one, so this shows nothing about the game itself, and nobody clicks through the warning that Windows shows for such a file. In other ports of mine such a file could not load its own check of the tools. The start program here has no such step; the job keeps it so. On Linux the same way works with
the AppImage.

**Start in 60 Hz (for 1.0.3).** Off by default. A line in the F1 menu, `start_60hz` in `keys.ini`, `--start-60hz on|off` and a setting in RecompLauncher; the last two win
over the menu's choice. How it works: two places of the program read a word from unused bytes before they are translated ([tools/sixty.py](../tools/sixty.py)), the video mode
at the start and the first menu. The words say "as on the disc" until the runner writes others (`patches/start-sixty.patch`). Only for version 1.02; with another version the
line in the menu says that it is not for this disc. A quick save keeps the mode it was made in. Seen with the software renderer:

| Check | Result |
| --- | --- |
| Off, "Test NTSC(60Hz)" on the first menu, 2,600 pictures from power-on | All 52 pictures and the clock cycles are the same as with the program without the switch |
| Off, "Start Game" on the first menu | The menu comes, the game goes on at 50 Hz |
| On, from power-on through the career start into Turbo Festa, 9,670 pictures | The language menu comes, the menu with the video modes does not. 4.915 million cycles a picture, which is 60 a second, and the car drives. The recorded drive did not fit here, because this start is nine pictures off from what I had reckoned; with 60 Hz chosen on the game's menu it does |
| The F1 menu, in a window without a graphics card | "off", then "on, at the next start"; the next start comes up with a target of 60 and says "on". With the choice of a launcher the line says "set at the start" and cannot be changed |
| On, a quick save made at 50 Hz with an older version | Loads and goes on at 50 Hz |

The disc's program is changed in ten words, checked one by one first. Not seen: this setting in the finished files, on Windows and on macOS.

**The clock of 1.0.1, in three parts,** because the test computer (load 55 to 80 on 20 threads) never held full speed in a race: 22 to 33 pictures a second in a
window, 10 to 20 without drawing.

| Part | Result |
| --- | --- |
| Start countdown against pictures, runner built from the finished files, both quick saves of 1.0.0 | 60 pictures for a counted second in both modes. 60 Hz: 2.900 in picture 8,500, 1.900 in 8,560. 50 Hz: 2.950 in 7,110, 1.950 in 7,170. So a counted second lasts 1.2 real seconds at 50 Hz, as the fixed step says |
| Target in the race, from the window title of the packages | Save made with 60 Hz chosen: 60 in 1.0.1, 50 in 1.0.0. Save made at 50 Hz: 50 in 1.0.1 |
| Pacing against the system clock, same runner, 27.7 s each without a slow second | 60.59 and 50.50 pictures a second. Control: the runner of 1.0.0 with its `--pal` made 50.40 at 60 Hz |

In the last part a made-up program stood in for the game. It sets the video mode, shows black and sleeps. The game and this program take the same way: their
video mode request sets the rate (`runtime/src/hw.cpp`), and the one pacing routine (`pace()` in `host/window.cpp`) reads it. That routine may run up to 1%
faster or slower to follow the sound; without any sound it runs 1% fast, and that is what the figures show. Nobody has timed a race in a window at full speed.

## Fixed: distant fences drawn from the wrong part of a texture (for 1.0.4)

The game lets the chip work out where the smaller copies of a texture lie, and names other places itself for some of them. The runner worked them out again at every draw and ignored the game's own.
`patches/mip-addresses.patch`, from my Tokyo Xtreme Racer ports, does it when the texture is chosen, as the console does. Compared with and without it:

- Two recorded drives with the software renderer, a picture every 60 frames: 113 of 463 pictures differ in the drive to the night battle, stopped by a time limit before the battle's end, and 23 of 147 in
  the daytime event, which ends in the same state.
- Three saved moments on an NVIDIA card at 3x, 600 frames each: all 30 night pictures and 3 of 15 by day differ, and each run ends in the same state.
- The differences looked at are far fences, by day and at night: posts and mesh where there was noise or nothing. Nothing looked worse. Lamps showed no change.

## Fixed: compilers that went on after the game was closed (for 1.0.4)

The game translates vector programs that the setup did not meet while it is played. On Linux and macOS those compilers went on after the end of the game. `patches/compilers-end.patch`, shared with my other
PS2 ports, stops them. The real game was ended while it was compiling, in a window with the log file on, on Linux with software drawing, a second later no compiler was left; without the patch one to three were:

- window closed, with WebGPU and with SDL, end after a set number of pictures, a run without a window but with its three threads, SIGKILL, and a crash (SIGSEGV).
- The end takes as long as before, and nothing hangs. The test without a disc, `ps2exitcompilerstest`, runs with the packages, there also on macOS. Not tried: the game itself on macOS.

## Fewer pieces for the graphics card at night (for 1.0.4)

The night battle uses memory of the depth buffer for textures too. The runner ended the batch of triangles each time, because the depth might have been written over the texture, about 370 times a picture.
`patches/depth-pages.patch`, from my Racing Battle: C1 Grand Prix port (5651024), remembers which pages the depth of the batch really touches and ends it only for those. `PS2_DEPTH_PAGES=0` is the old way.
Checked with one runner, both ways, on software Vulkan. Clock cycles are the same too where a run reached its end, at 1x:

| Part | Pictures the same | Batches a picture, middle and most, before | After |
| --- | --- | --- | --- |
| Night battle at 1x, 600 pictures, every 10th compared | 60 of 60 | 452, 520 | 81, 111 |
| Night battle at 3x, the first 90 pictures or so, until a time limit | 9 of 9 | 465, 520 | 77, 102 |
| Daytime event at 1x, 200 pictures | 20 of 20 | 30, 37 | 30, 37 |

Its test, `ps2depthpagestest`, compares the whole graphics memory byte for byte at 1x to 4x and runs with the packages. On an NVIDIA card at 3x, with the finished files, 28 of 28 pictures of the
night battle are the same too.

**Time per picture,** both ways side by side at the same moment, 240 pictures of the night battle in a window with no speed limit, on slow cores of a computer that was busy with other work (90 to 120 ms a picture, so these
are no speeds of the game): at 3x the new way was shorter on average in all three rounds, by 4 to 8 %; at 1x it was longer in both, by 2 and 6 %, while the whole runs took the same time. The number of instructions does not depend on
the other work: 13 to 21 % fewer at 3x, 15 % fewer at 1x. How much faster a player's computer gets is not known.

## Letters in a folder's name (for 1.0.3)

On Windows the setup of 1.0.2 and earlier stops when the path of the data folder, for example the user's name, has certain letters. Python reads and prints in the old code page there, and the translator
names its files in UTF-8. It hits every letter that the code page lacks, and some that it has: Á, Í and Ý on a Western Windows, Ł, Ę, Ń and Ř on a Central European one, the capital И on a Russian one. Now
every Python of the setup uses UTF-8. Found and first repaired in my Rumble Racing port (0f781df), where GitHub's Windows shows the fault and the repair; the lines are the same here. The package test now
builds in a folder with such letters.

## The finished files of 1.0.4

Published on 31 December 2026 as [v1.0.4](https://github.com/PipeKnight/kaido-battle-2/releases/tag/v1.0.4), tag on 36e02e4. The sums that GitHub shows for the six files are those of the files checked here, the text of the page is
that of `RELEASE-1.0.4.md` in 1547475, and all its links open.

The signed files are those of commit 36e02e4 (workflow run 52985283225), checked on 31 December 2026, all six against `SHA256SUMS`. Against the files of a3e1827, whose check follows below, only these differ: the runner's `gpu.cpp`,
`gpu.hpp` and `CMakeLists.txt`, the new test `depth_pages.cpp`, the names of version and commit, and the Mac app's start program and signature. Checked again with the signed files:

| Check | Result |
| --- | --- |
| Update over 1.0.3 on Linux, with the disc | 9 minutes with four jobs; card, keys, remembered disc and three quick saves unchanged, one build left, 157 vector programs, starts afterwards |
| Turbo Festa in 60 Hz, from power-on | Won with 6,370 points; 134 of 134 pictures, sound and cycles as with a3e1827 |
| Career saved in the game's menu and loaded | Same card, 105 of 105 pictures and the sound as with a3e1827 |
| Night battle from power-on | The first 178 of 285 pictures as with a3e1827, up to the menus before the battle; there a time limit ended the run |
| Night battle from a saved moment in its fifth second to the result | "YOU WIN" after 50.562 s on the race clock; 244 of 244 pictures, sound and cycles as with a3e1827 |
| The same battle through the graphics card's path on software Vulkan, two later places, old way against new | 200 pictures of the race and 120 of the result: 32 of 32 compared pictures the same; in the race 474 batches a picture before, 92 after |
| In a window on an NVIDIA card | A quick save by day and one at night load and the race goes on; both windows close with code 0 in under a second |

Not repeated with the signed files, because nothing they depend on changed: the setup with the EXE under Wine, the F1 menu's settings, the launcher's settings, the second start, the clean-up.

This is the check of a3e1827, on 31 December 2026: Linux and Windows files of commit a3e1827 (workflow run 52923453890), all six files against `SHA256SUMS`.

| Check | Result |
| --- | --- |
| Contents | Only the expected changes since 1.0.3, the EXE in the Easy Setup ZIP is the portable one |
| Update over 1.0.3 | 16 minutes; card, keys, remembered disc and three quick saves unchanged, one build left, 157 vector programs, starts afterwards |
| First setup, ended by force while it tidied up | The next start finishes it, nothing is left over, the game starts |
| Night battle against a rival, from power-on to "YOU WIN", 28,501 pictures | Same cycles and sound as 1.0.3. 216 of 285 pictures identical; the others differ in the distant fences, none for the worse |
| Turbo Festa in 60 Hz, from power-on | Won with 6,370 points, no program compiled late |
| Career saved in the game's menu and loaded | Card, sound and 105 of 105 pictures as with 1.0.3 |
| Launcher settings | All 16 choices start |
| Second start while the game runs | Refused in half a second with code 3 |
| Closed while nothing compiles | Three of three times gone in 0.6 s or less |
| In a window on an NVIDIA card | Quick saves from before the update load by day and at night; 2x to 3x during the race; window size, VSync, shown speed and 16:9 from the F1 menu count at once and are there at the next start; with the launcher's choice the VSync line is locked; a new quick save loads; every window closes with code 0 |
| The whole setup with the EXE under Wine | 28 minutes, starts twice afterwards, 75 MB for the build. The step for the graphics card fails there, as with 1.0.3 |
| Build tools on Windows, tidied under Wine | 920 MB before, 375 MB after; the compiler that stays still builds a program and a library |

Not repeated, because nothing it depends on changed: the disc check with other games and cut copies, SteamOS's programs. Not checked: a real Windows PC, a Mac, a Steam Deck, and the game played by hand.

## The finished files of 1.0.3

Published on 31 December 2026. The files are those of commit 0df00d2, checked on 30 December 2026. Against the files of bd908d3, whose check follows below, only `tools/desktop.py`, the Windows start program, the release date and the
Mac app's signature differ. Checked again with the new files:

| Check | Result |
| --- | --- |
| Update over 1.0.2 on Linux | 22 minutes with three jobs; card, keys, remembered disc and three quick saves unchanged, one build left, 157 vector programs, starts afterwards |
| The whole setup with the EXE under Wine, in a folder "José Ł Ж", with its output in a pipe | Finishes in 30 minutes with two jobs, 157 vector programs; starts afterwards and runs 100 pictures with the software renderer. The step for the graphics card fails there, because Wine's own shader compiler is unfinished; the setup says so and goes on |
| The package test in a folder with Ł and И | Part of the packages' workflow on GitHub's Windows, Linux and macOS |

This is the check of the files before the repair above. The game's sources and patches did not change with it.

Checked on 30 December 2026: Linux and Windows files of commit bd908d3 (workflow run 52635757708), all six files against `SHA256SUMS`. Points marked * ran with the files of 326daa5; between the two only
one line of `tools/build.py`, a test, a test tool and texts changed, and both setups compiled the same sources and the same translated code.

| Check | Result |
| --- | --- |
| Contents | AppImage and tarball hold the same files, patches and tools are those of the commit, the EXE in the Easy Setup ZIP is the portable one |
| Update over 1.0.2 | Card, keys, remembered disc and three quick saves unchanged, one build left, 157 vector programs, starts afterwards. The display names every step and never goes back; longest silence 16 s |
| Start in 60 Hz * | From power-on through the career start into Turbo Festa, a recorded drive wins it with 6,370 points; no program compiled late |
| Night battle against a rival, 600 pictures * | Same cycles and sound as 1.0.2; at most 518 of 286,720 pixels in a picture clearly different |
| Saved career * | Loads. 29 of 33 pictures the same as with 1.0.2, at most 6 pixels clearly different; the first menu offers 50 and 60 Hz |
| Launcher settings * | All 12 choices start; card and saves unchanged |
| Second start while the game runs * | Refused after about 2 s with code 3, also with `--prepare`; the first game goes on. 1.0.2 says nothing for 15 s |
| In a window on an NVIDIA card * | A quick save of 1.0.2 loads, the scale changes from 2x to 3x during the race, the launcher's 60 Hz setting shows as "set at the start" |
| The EXE under Wine | Accepts the disc as `.iso` and `.bin`, refuses two other games, an empty file and a cut copy, begins to compile |

Left out, because nothing it depends on changed since 1.0.2: a folder with other characters, 16:9 in a race, SteamOS's programs, a new save in the game's own menu. Not checked: a real Windows PC, a Mac, a
Steam Deck, and the game played by hand.

## The finished files of 1.0.2

Built from commit 2620eb3 (workflow run 52467896015), checked on Linux with the disc:

- Checksums, tarball and launcher profile agree; patches and tools are those of the commit.
- On GitHub's Windows the program of the package hands on a usable input in all four kinds of start.
- The night battle against Compact Giant from a cold boot to the result, 28,501 pictures long, side by side with 1.0.1: won in 50.562 s, 114 of 114 pictures, the
  sound and the number of cycles are identical.
- A career saved through END GAME and loaded after a new start: 39 and 57 pictures identical with 1.0.1, and both wrote the same card. The saved car, money and day are there.
- Update over a home of 1.0.1: 23 minutes on a busy computer, 157 vector programs prepared, the old build removed. Memory card, keys, remembered disc and three quick saves
  unchanged; the saved career shows the same five pictures. Every launcher setting starts.
- A first setup in a folder with spaces and special characters: 31 of 31 pictures identical.
- In a window on an NVIDIA card: F8 loads an older quick save, and a race by day at 4:3 and 16:9. The computer was too busy for full speed.
- The EXE under Wine accepts the disc, also with raw sectors, refuses two other games, a file of zeros and a cut copy, and begins the setup.
- Not run: the macOS files, and the game itself started from RecompLauncher on a Windows PC.

## The finished files of 1.0.1

Built from commit 2cd9de9 (workflow run 52350857562), checked on Linux with the disc:

- Checksums, tarball and launcher profile agree; patches and tools are those of the commit.
- Update over a home of 1.0.0: 17 minutes on a busy computer, 157 vector programs prepared, the old build removed. Memory card, keys, remembered disc and three
  quick saves unchanged; the saved career shows the same five pictures. Every launcher setting starts.
- A first setup in a folder with spaces and special characters: 31 of 31 pictures identical. In the window only its language menu was looked at.
- In a window on an NVIDIA card: a race by day at 4:3 and 16:9.
- The EXE under Wine accepts the disc, also with raw sectors, refuses two other games, a file of zeros and a copy cut to 1,258 MB, and begins the setup.
- Not run: the macOS files, and the choice of 50 or 60 Hz from power-on, which was tested before with the same code.

## Fixed: trees stretched over the road

The vector programs write the last vertex of a strip in the instruction after `XGKICK`. The backend read the packet too early and
drew triangles that the game had rejected. `patches/vu-xgkick-delay.patch`, the backend project's own later fix by ripsnort (MIT), reads
the packet one instruction later. Software renderer, compiled and interpreted vector code give identical pictures:

- Start line at Hakone: clean road. Showroom: whole car. 16 pictures through the winning race, 16 through the night battle.
- Against no patch, 108 pixels change in the showroom (frame 4000), all in a thin line along the car's shadow: a jagged sliver without the
  patch, a clean edge with it. The patched picture is very likely right; no console picture confirms it.
- Whole Turbo Festa course, in-car view: 54 pictures, one every 100 frames, no stretched polygons.

Two earlier versions were replaced. `vu-deferred-kick.patch` (83eabbf) held every packet until the next kick: one program rewrites the first
word of its packet nine pairs after the kick, so the car in the showroom lost body panels. `vu-kick-store.patch` (c3233b3) waited only for a
store in the next instruction; its pictures equal those of the current patch. Other courses and cameras are unchecked.

## Fixed: dotted lines on the graphics card

The bottom edge of the small map's frame was dotted on the graphics card and solid in software. The shader rounded half pixels to the even
number, so a line starting on half a pixel hit every other pixel twice and left the ones between out. `patches/exact-lines.patch`, from my
Racing Battle port, computes lines in whole sixteenths of a pixel in both renderers. Its test lights 515,963 pixels without a hole or a
difference between them. Start line, pixels that differ from software by more than 2 levels: 476 before, 4 after. The pictures of the
software renderer at the start line and in the showroom are unchanged.

## Shared fixes

Taken from the sibling projects: held textures, controllers after loading a state, state versions, vector levels, texel rounding, keyboard
driving keys and focus loss. From a cold boot through the race, guest cycles, sound and machine state are unchanged. One of four pictures
changes, in 10 pixels (texel rounding). The pad test passes its 78 checks. SSE4.1 and SSE2 builds: the choice is tested
(`tests/simd_choice.sh`), a whole game built that way is not.

Second round: packets unpacked in place, the notice for old quick loads and the table of shared texture decodes (its own test: 121,134
set-ups, 0 differences). Software renderer, 8,801 frames from a cold boot and the showroom: 29 of 29 pictures and the machine state are
identical. Path 3 order, palette history, the IOP loader's stack, a quiet exit without a window and calls in delay slots: the same 29
pictures are identical, the guest runs 83 cycles shorter over 8,801 frames. The game was not seen to need any of these.

**A setup that keeps talking, second start, closed setup (for 1.0.3).** All three from my Battle Gear 3 port (`018888b`, `85302f4`).

- The setup counts the finished vector programs and the pictures of its unseen race, and reports every finished step of the compiler after five seconds without news.
- A second start while the game runs ends at once with "The game is already running" and code 3, also with `--prepare`; before, it waited for the lock of the setup, on
  Windows up to 30 minutes. A second start during a setup still waits, and says so. The refusal comes from the TOCA Race Driver projects (8f30352).
- When the setup is ended by force, its compilers end too on Linux and macOS (`tools/together.py`, from the WRC project, e7a758f). On Windows, ending only the EXE is not covered.
- With the real game on Linux: a second start ends after about two seconds with code 3 (also with `--prepare`), where 1.0.2 waits without a word; the first game goes on. The setup
  was never silent for more than 16 seconds. Closing the setup by force ran only with small programs here. Battle Gear 3 tried it with its real game, and the locks on Windows 11.
- The line with which the translator ends has to leave `tools/build.py` at once. Held back until the end, it left the display at "Building the translator" and 4 % while the game
  compiled; the check of the finished files showed that before the release.
- `tools/probe.py` names the prepared program since then. Without a name the runner takes the program from the disc, whose empty words mean "start in 60 Hz".

**No sound driver.** 0.1.1 does not start when SDL finds no usable sound driver, for example with an `SDL_AUDIODRIVER` setting it does not know. With
`patches/sound-driver.patch`, from my Battle Gear 3 port, it starts without sound and says so in the log.

**Clock without sound.** `patches/silent-clock.patch`, also from there, keeps menus from running too fast without a sound device. In this game I did not see
that fault: 1,200 pictures of the language menu at 50 Hz ran at 49.9 and 50.0 a second in 0.1.1 and at 50.0 twice with the patch, without a sound driver at
50.0 as well. SDL's dummy device gives 50.4 with both. The 60 Hz mode was not timed.

**Full screen without a window manager (Linux, X11).** 0.1.1 shows a cut-off part of the picture there. With `patches/fullscreen-guard.patch`, from my Enthusia
port, the language menu fills the height of a 1920x1080 screen and nothing is missing. Its test (`ps2fullscreentest`) passes with and without a window
manager (openbox), and finds the fault when the guard is off.

**Slow uploads (Linux, NVIDIA).** In some starts of my other ports the driver lets the upload to the graphics card fall to about 2 MB/s, and the
game to 0.3 pictures a second until it is restarted. `patches/host-uploads.patch`, from my Racing Battle port, notices this and sends the data through
ordinary memory instead. The form for 0.1.2, extended in my Battle Gear 3 port, also notices smaller slow uploads, and the textures that the game image
uploads change over as well: left behind, they held a race of Battle Gear 3 at 8 to 12 pictures a second.

I have not seen the fault in this game, so I imitated it. Compared byte for byte with the build before: eight scenes at 1x and 2x, 110 of 110 pictures are
the same. A day and a night race at 1x and 2x with uploads slowed on purpose: 48 of 48 the same. With all uploads slowed, all four runs changed over. With
only the textures slowed, one of four did; the others are so short that they stayed below the limit. How fast this game runs after a changeover was
not measured. The patch's own test (`ps2uploadtest`) is part of the package check.

**Cancelled alarms (from 1.0.2).** `patches/alarm-cancel.patch`, in the common form of my R: Racing Evolution port (`8d5850f`), after a finding by João Alano in
moesuito/gt4-staticrecomp (commit 3254ddb, MIT; the correction there is his too). The runtime kept every cancelled alarm of the PS2's I/O processor for ever.
Its test needs no game data (`ninja ps2alarmtest`): 10,000 alarms set and cancelled left 202,160 bytes in a quick save and made the call slower from 0.012 to
0.16 ms; with the patch 140 bytes and 0.0001 ms. This game gains nothing visible: a quick save after 9,000 pictures is as large as before, and all 194 pictures compared
are identical (start of a race at 50 and 60 Hz, and from power-on into the race).

**The game did not start on Windows: "[WinError 50] The request is not supported" (from 1.0.2).** RecompLauncher starts the finished game with `--direct`. The EXE then
closes its own empty console, but the number of that console's input stayed behind and went on to Python. Python copies the input for every program whose output it
redirects, and Windows refuses a number that no longer belongs to an input. A player reported it for two of my other ports; the setup had finished there. Now the EXE hands on an empty input, and every
start in the tools names one as well. On GitHub's Windows Server 2022 and 2025, without game data:

| How the EXE is started | Input that Python gets from the EXE of 1.0.1 | Now |
| --- | --- | --- |
| Start of the game, nothing redirected, a console of its own | cannot be copied, error 50 | usable |
| Setup, nothing redirected, a console of its own | usable | usable |
| Start of the game or setup, with an input number that belongs to nothing | cannot be copied, error 6 | usable |

The four kinds of start in the tools (version of the compiler, choice of the processor, parts of the setup, the game) all fail with error 50 in the old tools and all work in the new ones when the
input is such a number. Both tests run with every build of the packages. A double-click does not close the console and was not affected by the first case. The real launcher
was not run on Windows.

**The sound comes back after its device was lost (after 1.0.2).** Up to 1.0.2 the game stays silent until its next start when the sound server is restarted, or when there is
none at the start. `patches/sound-device-back.patch`, after a report and a correction by João Alano in moesuito/gt4-staticrecomp (commit 32001af, MIT; no code
taken, that program does not use SDL for its sound). The game goes on by its clock, and a thread of its own opens the sound again. Its test needs no game data and no
device (`ninja ps2sounddevicetest`). Seen in a race on Linux with a sound server of its own, whose streams were counted every second:

| What happens to the sound server | Without the patch | With the patch |
| --- | --- | --- |
| Killed, a new one 5 s later | silent to the end (SDL2 on SDL3) | sound 1 to 2 s after the new one is there |
| None at the start, one appears later | silent to the end (SDL2 on SDL3) | sound within 2 s |
| Frozen for 5 s | not run here | goes on by itself |
| Its device is removed, another is there | not run here | moves over at once |

The runs with the patch were made with SDL 2.30 and with SDL 2.32 on SDL3 (sdl2-compat), which the setup installs where the system has none. SDL3 does not say that the default
device is lost, so the first version of the patch did nothing there; the R: Racing Evolution port found that. The game itself ran the same in all runs: 8,600 pictures, the same
number of cycles. The first form
(eacab98, in no release) could crash at the end: without a device an attempt to open one can take longer than the second for which the game waits, and SDL was then taken down under it.
My R: Racing Evolution port found and corrected that (`9df4135`): its Windows files crashed under Wine in 11 of 12 closings before and in none after. Here, with a stand-in for a driver that
needs four seconds, SDL was taken down under a running attempt in 4 of 6 closings with the first form and in none with this one. Not tested: a real Windows, macOS, and real headphones that are switched off or unplugged.

**Less work for the vector unit (after 1.0.2).** Five patches at the end of `patches/order.txt`, collected by my Racing Battle port (`80c466e`) and fitted to this
runtime by my Initial D port. The vector programs now round toward zero, as the console does, and the processor itself cleans up tiny numbers, so most checks around each
result are gone. Three are later changes of ps2-native-recomp by exoteric33 and ripsnort (MIT), two come from my ports of The Fast and the Furious and WRC 3.

| Million instructions a picture, whole game without drawing | Before | With the patches | |
| --- | --- | --- | --- |
| Turbo Festa by day | 71.15 | 70.08 | -1.5 % |
| Night battle in the rain | 112.77 | 110.49 | -2.0 % |

- Counted with `perf stat` on efficiency cores over 600 pictures, two rounds that agree to 0.001 %. No speed was measured, and nobody will notice this gain alone.
- Two whole races from a cold boot, the night battle won and Turbo Festa driven to the end: the same number of cycles and the same sound. 237 of 401 pictures are
  identical. In the others single pixels differ, mostly in blossom, leaves and road markings; at worst 910 of 286,720 differ clearly. All 157 vector programs are ready after the
  setup; none was compiled later.
- Against the exact interpreter it is closer than before: in 40 pictures of four races 2,334 instead of 4,146 pixels differ clearly. In 50 pictures in a row of the night battle
  one patch of spray lies elsewhere, before it was four.
- After the update the setup compiles all vector programs again. The package check runs the two tests of the new arithmetic; they passed on Windows, Linux and
  macOS (workflow run 52446175141), and on Linux also when built for SSE2 only.

**A build guided by a profile, tried and left out (after 1.0.2).** Clang can arrange a program by a record of what it does most. Processor cycles a picture against the build
without a profile, in a window, 300 pictures, two rounds on a busy computer:

| | Two efficiency cores | Four efficiency cores |
| --- | --- | --- |
| Turbo Festa by day (also used to make the profile) | -4.6 and +37.5 % | -6.0 and -9.5 % |
| Night battle in the rain | -1.9 and +2.3 % | -2.8 and -7.9 % |

The +37.5 % is most likely a disturbed round. On two cores, for which this was meant, no gain is shown. The profile would also fit one compiler version only and hold names and
counts of functions made from the game's code, which stay out of this repository.

## Speed

A night battle in the rain on the version that became 0.1.1, measured on 25 December 2026 while nothing else ran on the server: 569 pictures a run, a
window on the graphics card, no frame limit. Each figure is in pictures a second; the slowest 1 % is the average of those pictures. The cores are
efficiency cores of a recent processor, much slower than its fast ones; the card is an NVIDIA RTX 4000 SFF Ada.

| Resolution | 2 cores: average, slowest 1 % | 4 cores | 8 cores | The card alone, ms a picture |
| --- | --- | --- | --- | --- |
| 1x | 125, 73 | 139, 109 | 143, 112 | 5.1 |
| 2x | 100, 60 | 106, 81 | 108, 87 | 7.3 |
| 3x | 75, 46 | 78, 62 | 79, 65 | 10.1 |
| 4x | 53, 35 | 57, 47 | 57, 48 | 13.6 |

The game should be played at 60 Hz, which leaves 16.7 ms for a picture. Four such cores hold that up to 3x and two up to 2x. **4x is too much at 60 Hz**
on this machine, also with eight cores.

Limits: one scene, recorded at 50 Hz and run without a frame limit; the 60 Hz mode itself was not timed. The window was made tiny, because the test screen has
no graphics card behind it; the last step to a 1920x1080 window took the card another 0.6 ms at 3x. No sound device. A slower card was not tried.

**Six drawing patches (from 1.0.0).** Left out of 0.1.3, because their gain was lost in the noise of a busy computer. Counted in instructions it is
clear, but small; see "Less work for drawing" below.

**Black window at the first start.** The graphics driver has to compile the shaders once, and the window stays black meanwhile. Measured on
25 December 2026 with the installed game, one copy at a time, on an NVIDIA RTX 4000 SFF Ada under Linux, while other work kept the
processor busy (load 63 to 67 on 12 cores), so a player's PC should be faster:

| Start | First picture after | Processor time until then | Runs |
| --- | --- | --- | --- |
| First, empty shader cache | 14.6 to 21.1 s | 19 to 29 s | 3 |
| First, with `--scale auto` | 12.7 and 13.0 s | 14 to 15 s | 2 |
| Every later start | 4.4 to 4.6 s | 0.5 to 0.6 s | 5 |

A normal start also prepares the other resolutions for the F1 menu; `--scale auto` does not. That is only the smaller part of the wait.

From 0.1.2 the setup does this work at its end: it runs two pictures without a window, and the driver keeps the shaders. Same card, busy server, two
runs each, every run with an empty shader cache:

| First start | First picture after | Compiling, for each of four resolutions |
| --- | --- | --- |
| Without the step | 17.6 and 18.6 s | 2.3 to 3.8 s |
| After the step, which took 11.8 and 13.2 s | 6.0 and 6.3 s | 0.03 to 0.05 s |

Without a usable card the setup says so and still finishes. Seen only on Linux with an NVIDIA card; whether other drivers and Windows keep the shaders is not
tested. The wait comes back when the driver is updated or its cache is emptied.

## Pedals

The game reads how hard Cross and Square are pressed. `tools/pedals.py` held constant pressures from the start of Turbo Festa with the stick
centred. Speed in m/s after 159 driven frames on Cross, and 85 frames after the brake was pressed at 14.5 m/s:

| Pressure (of 255) | 4 | 8 | 14 | 20 | 32 | 50 | 52 and more |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Cross | 0 | 0.4 | 0.4 | 1.7 | 3.3 | 5.0 | 5.2 |
| Square | 14.1 | 13.2 | 11.3 | 9.3 | 6.8 | 6.0 | 6.0 |

Without a correction three quarters of a trigger's travel would do nothing. The racing trigger and wheel layouts therefore spread their
travel over the pressures 8 to 52 (`patches/pad-pedal-range.patch`). Buttons, keys and the classic layout keep their pressures. The pad test
covers partial, full and released triggers together with buttons. Nobody has driven with real triggers yet.

## Packages and player setup

`tools/desktop.py` is what players start: it checks the disc, compiles the game, compiles the vector programs that it finds in the
boot program, plays the first race unseen,
and starts the game. `tools/package.py` makes the packages; they hold no game data. On Linux, with the unpacked package and my disc:

- The package's own test passes: a made-up program runs at 50 Hz and in a window (SDL's dummy screen), and the controller test passes for
  the classic, racing trigger and wheel layouts.
- The setup finishes in 12 to 16 minutes on four slow shared cores, uses 310 MB and prepares 157 vector programs.
- The check of the vector programs at the end of the setup compares the programs made with those the next start loads (from 1.0.2, from my Battle Gear 3 port,
  62633fa). It used to count the places asked for, and would have reported a failure where the generator makes no program at one of them. This game has no
  such place: 157 asked, 157 made.
- **No vector program is compiled while playing (after 1.0.0).** Up to 1.0.0 the setup prepared only the 49 programs of the first race. In a career
  from a fresh setup the game then compiled 14 more: 1 in the day race, none in garage and shops, 1 on entering the parking area, 12 between the
  challenge and the first seconds of the night battle. That can cost stutters on slow processors. The vector code lies unpacked in the boot program,
  so `tools/vectors.py` now lists all 157 places where a program can start (all 62 recorded ones are among them) and the setup compiles them during
  its unseen race. The same career then compiled none; its 57 pictures (every 500th) and its cycle count are the same as before. The step takes 171
  seconds instead of 154 with four compile jobs, two runs of each in turns. Other courses and events were not driven; their programs come from the
  same six modules. How much smoother it feels on a slow computer was not measured.
- Checked against the interpreter in 500 pictures each of the day race and the night battle (34,600 and 58,800 sampled calls): registers and memory
  the same in every compared call; in 184 and 957 calls the arithmetic flags differ that are left when a program has ended. The programs of 1.0.0 do
  the same: with all of them compiled the night battle gives the same 957. A call that goes on into another program is not compared by this check.
- If the vector programs cannot all be prepared, for example on a very slow computer, the setup now says so and goes on. Up to 1.0.0 it failed.
- `tools/check_profile.py` plays the launcher's part: a wrong file is refused, the game starts with each of the seven setting choices, and
  the memory card and `keys.ini` are where the profile says.

| RecompLauncher feature | Covered by `recomplauncher.json` |
| --- | --- |
| Easy Setup | yes |
| Settings in the Launcher | yes: display, picture format (from 1.0.0), resolution, controller layout |
| Save Backups | yes: memory card and key settings, not quick saves |
| Setup Step | yes |
| Checks the Player's Copy | yes: serial SLES-53191 |
| Straight to Game | yes from 1.0.0: Play shows the game and no window of ours |
| Mods | no |

`tools/check_profile.py` runs the profile's own commands with the Linux package. It gives a wrong file and expects a refusal, runs the setup step,
starts the game with each of the seven setting choices, and finds the save files at the paths in the profile. The packaging workflow checks that the
profile lies at the top of the Windows and macOS ZIPs, the AppImage and the tarball, where RecompLauncher reads it. RecompLauncher's page counted four
features on 26 December 2026 and showed three of them for this game; the fourth is Straight to Game.

The workflow
builds all three packages: run 51638100418 on commit 8405e23 passed for Windows, Linux and macOS, with the runtime compiled and run from the
unpacked package on each system. All packages hold the same files, and each has its icon. On Windows the test used the Python that players
get. None of them has been set up with a disc on a real Windows PC or a Mac.

The files of the 0.1.0 trial build (run 51643626600) were tested on Linux with a disc: the AppImage's setup from an empty data folder, a
start with each setting, and the save files, all through the commands of the launcher profile.

**Release 0.1.1.** Published on 25 December 2026 from commit ef6fed0 (workflow run 51779683579). The Linux files of that run were tested with a disc:
the setup in an empty home folder, a start with every launcher setting, and a start in a window on the graphics card.

**Update from 0.1.0.** Checked on Linux with the released files of both versions. 0.1.0 set the game up in an empty home folder, which then got a
memory card, quick saves and a changed resolution in `keys.ini`. The setup of 0.1.1 over it built the game once more and removed the former
build. Card, keys, quick saves and the remembered disc were unchanged, and the changed resolution was used. A career that 0.1.0 saved loads in 0.1.1
with the same five pictures. F8 loads two quick saves of 0.1.0 in the window and shows the same screens as in 0.1.0.

**Release 0.1.2.** Published on 26 December 2026 from commit 64f2c00 (workflow run 51886457416). The Linux files of that run were tested with a
disc before: the setup in an empty home folder, a start with every launcher setting, and a start in a window on the graphics card with an
empty shader cache, after the setup's graphics card step. The first picture came after 4.8 seconds. The Windows and macOS files were not set
up with a disc.

**Update from 0.1.1.** Checked on Linux with the released files of 0.1.1 and the finished files of 0.1.2. The setup of 0.1.2 over a home folder of
0.1.1 built the game once more and removed the former build. Card, keys, three quick saves and the remembered disc were unchanged. A career
that 0.1.1 saved shows the same five pictures in 0.1.2, and F8 loads a quick save of 0.1.1 in the window.

**Linux without build tools (from 0.1.3).** Up to 0.1.2 the setup stopped at once on SteamOS and other systems without Clang, and left no log.
`tools/linux_tools.py`, shared with my Initial D: Special Stage port, now fetches a locked set of packages from conda-forge when Clang, CMake,
Ninja, `ar` or the SDL2 development files are missing. I ran the whole setup of this game on a Linux server with only the programs of a
published SteamOS package list in reach, and beside it one with the server's own tools:

- Both finished with 49 vector programs. In the first the compiler read no header of the server, and the tools take 1.5 GB.
- Both builds ran the same number of cycles and gave the same 31 pictures over 3,101 frames from power-on.
- The setup with the server's own tools fetched nothing.
- The first build started in a window on an NVIDIA card, with SteamOS's programs only, once with the system's SDL2 and once with that of the set.
- One compiler process took at most 334 MB. With little free memory the setup compiles fewer files at once.

CMake does not work from a folder with characters such as `:`, `,` or `[` in its path, so for such data folders the tools lie in
`~/.local/share/game-build-tools`. The Initial D port ran its whole setup that way.

The packages came from a copy on the server. The full download of the same set was tested in the Initial D port. Not tested: a real SteamOS, its Gaming
Mode, a Radeon card. The setup now also writes a log into the folder `logs`.

**Release 0.1.3.** Published on 26 December 2026 from commit 82966f6 (workflow run 51941158328). Tested before with the finished files of that run and
a disc:

- Windows, the EXE itself under Wine: it accepts the disc as `.iso`, with raw sectors and through its file dialog, refuses two other games and a file
  without a disc, and begins the setup. I stopped it while it was compiling. The build tools were already in place.
- Linux, the setup over a home folder of 0.1.2: card, keys, three quick saves and the remembered disc were unchanged, a saved career shows the same
  five pictures, every launcher setting starts, and in a window on the graphics card F8 loads the old quick save.
- Linux, the setup with only SteamOS's programs in reach, in a folder with a colon, brackets and a comma in its name: the same 31 pictures over 3,101
  frames as the build with the server's own tools, and a start in a window. The first picture took 32 seconds there, with an empty shader cache.

The macOS files were not set up with a disc.

**Folders with other characters (for 1.0.0).** Up to 0.1.3 the setup stops on Linux if the path of the data folder has an apostrophe, a round bracket
or an ampersand in it, because CMake hands such paths to the shell without protecting them. `patches/any-folder.patch`, from my Initial D: Special
Stage port, changes that. I ran the setup from the sources in a folder with all of these in its name: 0.1.3 stopped after 43 seconds with a shell
error, and with the patch the setup finished in 12 minutes and the game drew the same 31 pictures over 3,101 frames as the build in a plain folder.
The finished packages have not been tried there yet. A `#` in the path still stops CMake 3.28; the downloaded build tools bring a newer CMake, which
works there.

**Memory card writes (for 1.0.0).** After a save the runner copied the whole card, 8 MB, within one picture, about a second later. The new form of
`ps2-native-recomp-z-card-write.patch`, from my WRC: Rally Evolved port (`fb5f1d4`), copies it in 32 parts over the quiet pictures before. There I
measured the longest of these pictures at 0.2 ms instead of 5 to 10; I did not measure it in this game. `tests/card_snapshot.py`, given the patched
backend, tests interrupted saves, a slow disk, failed writes and ending the game. In the game: a career saved through END GAME gives the same 39
pictures and the same card, byte for byte, with the runner before and after the change, also when the game ends 61, 111 or 211 pictures after the save
is confirmed, and the saved career loads.

**Controllers without a known layout (for 1.0.0).** The runner ignored controllers for which SDL has no layout, for example an 8BitDo pad in its
D-input mode on Windows; a player of my Initial D: Special Stage port reported it. `patches/pad-layout.patch` from that port (`c4c85e4`) gives such a
pad the usual layout for its shape and lets it join at its first button. The controller test plugs in six such shapes and passes in the classic and
racing trigger layouts; the test of the wheel layout still passes. In a race here, in a window on the graphics card, a virtual pad with 6 axes, 24
buttons and a hat shows both messages, its first press only lets it join, and then the same button accelerates the standing car. No real pad was
tried; on some models buttons can be in other places.

**What Play in RecompLauncher shows (for 1.0.0).** On Linux the finished AppImage of 0.1.3, started with the profile's arguments, opens one window,
that of the game, and its first picture came after 4.5 seconds. On Windows the EXE is a console program, so an empty console stood beside the game as
long as it ran; my Wangan Midnight port showed that. The EXE now lets go of a console that nobody else uses when it is started with `--direct`, and
passes messages and the exit code on. Tested under Wine with a starter without a console, the real EXE and its Python, and a made-up program as the
game: with 0.1.3 the console stays beside the game, now it is seen for 0.2 seconds, gone before the game appears. The setup, a double-click and a
start from a terminal keep their console. So the profile now says `"opens": "game"`. RecompLauncher itself was not used for this.

**The community's list of controllers (for 1.0.0).** The packages carry `gamecontrollerdb.txt` of SDL_GameControllerDB, unchanged.
`patches/pad-list.patch`, from my Initial D: Special Stage and Bomberman Kart ports (`eb7936a`), looks up only controllers for which SDL has no
layout; one that is not in the list either gets the usual layout for its shape. The controller test tries every button, stick and trigger of the
8BitDo entries for Windows and two controllers of one model together: 153 checks, 0 failed; the classic layout still passes with 155. In a race here a
virtual controller whose cross button only a made-up list knows accelerates the car, two of that model connected in the same picture become players 1
and 2, and with the list file missing an unknown controller joins as before. No real controller was tried.

**A controller that gets lost and comes back (for 1.0.0).** `patches/pad-ports.patch`, from my Rumble Racing port with a switch from my Wangan
Midnight port (`a9f7999`), gives it its old port again, and messages on the picture say that it is gone or back. The controller test passes with 180
checks in the classic layout, 182 with racing triggers and 22 with the wheel. The patch can also show the game an empty port for a moment, so that a
game that pauses by itself does so. This game does not pause, not in 30 empty pictures and not in 300: the car just rolls to a stop. With a controller
that is back after 80 pictures and accelerates 20 pictures later, the car picks up speed about 0.2 seconds later than without the empty moment. So the
start leaves it out (`PS2_PAD_EMPTY=0`). All with virtual controllers; no real one was tried.

**Less work for drawing (for 1.0.0).** Three speed-ups from the backend project by ripsnort (MIT; `patches/upstream-tile-spans.patch`,
`upstream-shape-append.patch`, `upstream-packed-triplets.patch`) do the same drawing with fewer steps. Counted in instructions per picture over 400
pictures of the night battle in the rain at 2x, two runs each: the graphics thread 23.4 to 21.2 million, the tile threads 11.9 to 10.1, everything
together 113.1 to 109.8. The two busiest threads, game code and vector unit 1, are unchanged, so no higher picture rate is shown. 31 pictures from
five race scenes are the same at 1x and at 2x.

**Triangle strips in blocks (for 1.0.0).** `patches/strip-blocks.patch`, `draw-shortcuts.patch` and `setup-pixels.patch`, shared with my WRC 3 port,
set up eight triangles of a strip at a time and leave out repeated work. In the race scenes above 69 to 90 % of the shapes go through the blocks. The
graphics thread needs 18.6 million instructions per picture instead of 21.2, everything together 107.9. What the graphics card gets is the same, by a
hash of all shape data over 62 pictures in each of ten runs, and so are the pictures. `ps2drawsetuptest` compares 18 million triangles with the plain
arithmetic; it is part of the package check now. `PS2_STRIP_BLOCKS=0` turns the blocks off.

**Other versions of the disc (for 1.0.0).** Up to 0.1.3 the setup refused every SLES-53191 whose program is not that of version 1.02, only because my
list of extra places where code begins is made for it. Now it names the version it found and goes on without the list; the runner translates the code
that it then does not know when the game first needs it. The idea is from my WRC ports. I do not know whether another version was ever sold. Tested
with a made-up one, my disc with one changed text in the program: the whole setup passes, the runner translated three pieces of code on the way in 1
to 5 seconds each and keeps them, and 30 pictures of a recorded race over 9,000 frames are the same as with the real disc. A version whose code lies
at other addresses was not available, so that is not shown. The checks for a wrong game are the same as before.

**16:9 (for 1.0.0).** The game has no such option: its Game Config lists view, vibration, course pictures, course guide, ghost and gears.
`--widescreen` used to stretch the picture only. Now it also writes 0.75 instead of 1.0 to four values that say how much the view, reflections, the
mirror and the weather are squeezed sideways (`tools/view.py`), so a third more is seen to the sides. The four places come from the 16:9 patch by val
in [pcsx2_patches](https://github.com/PCSX2/pcsx2_patches); the form is that of my Enthusia port. The race display and the menus are stretched. The
values were 1.0 in twelve saved states from menus to races, and writing 1.0 changes none of 101 race pictures; the program does that without the
option, so that a quick save made in one format takes on the other. With another version of the disc nothing is written.

Nothing is missing at the edges: `tools/check_wide.py` compares the 16:9 picture with the middle of a view that is half as wide again, where anything
left out too early would still be there. Turbo Festa by day and the night battle in the rain, both in Hakone, seen from the car (28 and 71 pictures)
and from behind it (53 and 140); I looked at the eight of each that differ most. Both races end the same at every width. Other courses, replays and
other cameras were not looked at.

**A computer without a usable graphics card (for 1.0.0).** `patches/no-software-card.patch`, from my Enthusia Professional Racing port in the form
corrected in my Wangan Midnight port. A player of Enthusia with an Intel HD Graphics of 2013 saw the runner crash in Microsoft's software imitation of
a card. The runner now passes over such drivers, draws with the processor and says so over the picture for 12 seconds. The crash itself was not
reproduced, and nobody reported it for this game.

Checked on Linux in a window, in the day race: no driver at all, a software driver, the same asked for by name (the processor draws each time), and
the same allowed with `PS2_GPU_SOFTWARE_ADAPTER=1` (it draws). Watched for 39 seconds without a driver, the note was there at 11.6 s and gone from
17.8 s on. On the graphics card 62 of 62 pictures are the same as before. `tools/check_package.py` now also starts the runner without choosing how to
draw, as a player does. The setup says when no card can be used, and on a Mac it now prepares the card without a window; before, that step could not
work there. Not seen on such a Windows computer or on a Mac.

In the night battle the processor alone needs about 900 million cycles for a picture (E-cores of an i5-13500, over 200 pictures). Two cores at 1.7 GHz
have 3,400 million a second in all, so at best 4 pictures a second instead of 50. This is counted in cycles, not measured on such a computer.

**A line in the log for each slow second (for 1.0.0).** `patches/slow-seconds.patch`, from my Enthusia Professional Racing port, without its part for
a patch that this game does not use. A second below 95 % of the speed writes the load of the processor, and how often and how long the program waited
for values that the game reads back from the card. At most 600 lines.

Seen in the camera sweep before the day race, where the game reads such values in 12 pictures: at 4x the lines count 6 and 6 waits in those two
seconds (159 and 187 ms) and none in the 34 others. At 1x no second was slow and no line was written. The game uses these values at once, so the wait
cannot be moved to a later place as in Enthusia.

**Options without a disc (for 1.0.0).** Up to 0.1.3 the AppImage and the Windows EXE stopped when they were started with options but without `--disc`,
although a start without options remembers the image. Now they take that one, and say what to do when there is none. RecompLauncher always names the
disc and was not affected. Tested with made-up discs, the EXE under Wine; `tools/package.py` repeats the test on Windows.

**A hint at the start (from 1.0.0).** `patches/start-hint.patch`, from my WRC: Rally Evolved port (`19a9c44`): "F1: menu and quit" stands at the top
of the window for five seconds, beginning after the first 50 pictures, once per start. Looked at in a window at 4:3 and 16:9: it lies over the black
picture before the choice of language and is gone before that screen is bright, so it covers no text. The controller test checks when it appears;
`PS2_START_HINT=0` leaves it out.

**Keys for driving (from 1.0.0).** Up to 0.1.3 Space accelerated and B or the left mouse button braked. `patches/driving-keys.patch`, whose general
part is from my WRC: Rally Evolved port (`e4bf165`), puts accelerating on W, braking on S, steering on A, D and the left and right arrow, the
handbrake on Space, the view on C and looking back on B. A key file that still has exactly the old defaults gets the new ones; a file with any change
stays as it is, byte for byte. This game accelerates and chooses with the same button, so the up arrow, which moves in the menus, cannot accelerate.
Tested in a race in a window with keys pressed by a program: each of these keys did its work, Escape paused, and in the pause menu the arrows moved
and W and Enter chose. Q and E are L1 and R1; I did not try them with manual gears. Nobody has tried the keys by hand.

**What the graphics card needs at each resolution (for 1.0.0).** In 0.1.3 a night battle at 4x was too slow. The drawing time of the card alone, for
one picture of that battle on an NVIDIA RTX 4000 SFF Ada that other programs were using too: 12 to 15 ms at 1x, 15 to 16 at 2x, 19 to 23 at 3x and 22
to 26 at 4x. At 60 Hz a picture has 16.7 ms. On the quiet computer 4x took 13.6 ms. No single setting explains the time at 4x: what the settings add
is at most half a millisecond. So nothing was changed, and the release text recommends 2x or 3x.

**The parts of the setup end with it (from 0.1.3).** I found in my WRC 3 port that a program without a terminal that ends only the first process of
the setup leaves the unseen game of the preparation running until its last frame. `tools/together.py` from that port ties the compiler, the
preparation and the graphics card step to the setup: a small watcher on Linux and macOS, a job object on Windows. A test in
`tests/test_tools.py` kills a made-up setup and waits until everything it started has ended. Two full setups of this game have run with the change,
both to their end. A launcher that ends only the Windows EXE still leaves the setup below it running.

**Release build.** A manual start of the workflow with a version builds the files without "-dev", collects them with their checksums, attests
where they come from and verifies that. It publishes nothing. The version stands in `tools/package.py` only. Shared with my Racing Battle port.

**Icon.** All packages carry the official European cover; [ICON.md](../packaging/ICON.md) names the owners and the source. The Windows icon is
larger than the 64 KB in which Python looks for the end of an archive, so the checks read the EXE with `tools/launcher_zip.py`, shared with my
Bomberman Kart port. Players are not affected: the EXE reads its own files.

## The Windows program under Wine

Wine 9.0 on Linux, a fresh prefix, the files from the Windows package. The portable Clang, CMake, Ninja and Python that the package names were
unpacked by a script, with the package's own checksums. The setup from my disc finished in 11 minutes: 144 units, 49 vector programs.

- The guest runs the same 44,826,906,114 cycles over the first 7,600 frames as on Linux. Of 38 pictures 37 are identical; of 154 from the
  first 3,100 frames 151 are. The others differ in 8 to 24 pixels; the one I measured differs by one brightness level.
- The game starts with every display, resolution and controller choice of the launcher profile. Card and key file are in their places.

That test left out the EXE's own code. Later I ran the published EXE of 0.1.2 itself, with Wine Mono in place of .NET: it accepts the European disc as
`.iso` and with raw sectors, also when chosen in its file dialog, unpacks its files and begins the setup, and it refuses two other games and a
file without a disc.

The EXE looks at the disc with code of its own. Up to 0.1.2 it searched the first 1,024 sectors for the serial; on this disc `SYSTEM.CNF` lies at
sector 440. My Battle Gear 3 and WRC ports refused the right disc that way, so from 0.1.3 the EXE reads the disc's directory and names the disc it
found. The package build on Windows tests this with made-up discs. The EXE of 0.1.2 fails that test, the new one passes it and accepts the real disc.
I compiled the new one under Wine and ran the whole setup through it, with the build tools already in place: 16 minutes on four cores, 144 units,
49 vector programs. The game was not started after it.

Not covered: the download of the build tools through PowerShell, which Wine does not have, Windows graphics drivers, sound and speed, and a real
Windows PC.

## Roadside objects need no guard

My Tokyo Xtreme Racer Drift 2 port has to leave out roadside triangles that cross the camera plane and stretch over the road. Here a counter
looked at every textured triangle in 63 pictures and their neighbours, through the winning race by day and a night battle in the rain: none
crosses the camera plane. The large ones are road and verge close to the car; without them the road has holes. Hakone only.

## Half the lines per picture

The game shows 224 lines per picture and draws every second picture half a line higher, as interlaced PS2 games do. A TV puts the lines of
one between those of the other. Up to 0.1.0 the window mixed both at the same height: thin lines, gauge marks and small digits looked
frayed, and everything that moves was double. Four patches from my other ports change that, and the player setup switches them on:

- `patches/field-lines.patch` (`PS2_FIELD_LINES`, from Battle Gear 3) moves the picture that is drawn higher down by half a line.
- `patches/field-motion.patch` (`PS2_FIELD_MOTION`, from Battle Gear 3) mixes two pictures only where nothing moves. Moving things come from
  the newest one.
- `patches/field-motion-text.patch` (part of `PS2_FIELD_MOTION`, from Wangan Midnight) keeps fixed lettering over a moving picture complete.
  What has not changed for 44 pictures, about 0.9 seconds, counts as fixed.
- `patches/field-motion-both.patch` (`PS2_FIELD_MOTION=2`, from Battle Gear 3) counts it as fixed only if both kinds of picture have stood
  still that long. Without it the running time held parts of the digit before.

Checked standing still: the two pictures lie 0.2 to 0.9 of a line apart, mostly 0.3 to 0.5 and always in the same direction, in 39 of 41
saved situations (menus, shop, races by day and night) and at 15 points of the start. The other two are a screen wipe, where the pictures
differ anyway, and a screen without anything to measure. Window pictures at the start line and in the parts shop were compared by eye with
field lines off and on: with the software renderer, and with the graphics card at 3x both through SDL and straight through WebGPU. Still
text does not shake.

Checked while driving: the same frames at 67 and 59 km/h by day and at 90 and 108 km/h at night in the rain, without a setting, with field
lines alone and with both, with the software renderer and with the graphics card at 3x (through SDL). Signs, trees and running digits are
double without a setting and with field lines alone. With both they are single, but dial numbers in front of the moving road lost half
their lines (160 looked like 1k0).

The last two patches were counted over 123 pictures in a row of a night race at about 100 km/h, with the software renderer:

| | `field-motion` alone | with `-text` | with `-text` and `-both` |
| --- | --- | --- | --- |
| Pictures in which the hundredths digit of the time is mixed with the one before | 0 of 119 | 119 of 119 | 0 of 119 |
| Dial lettering shown from one picture only, so with half its lines | 15.9 % | 3.3 % | 5.5 % |

The way players normally get, straight through WebGPU at 3x, was compared by eye at 67 and 59 km/h by day and at 108 and 118 km/h at night in
a 1920x1440 window, and at 59 and 108 km/h in a 1280x960 window. With all four patches the needles, signs and times are single, also where
two pictures had been dropped just before, and the dial numbers are complete apart from a few edges. Nobody has watched the change on a screen
yet. The backend's own test of the rules (`ps2fieldmotiontest`) is part of the package check.

Known limits: digits that change more often than about once a second have only half their lines while they run. Lettering can miss a line
for moments when something bright appears behind it, and new lettering needs 0.9 seconds to become complete over a moving picture. Battle
Gear 3 found a faint line under a running "1" in every sixth picture; in the 119 pictures counted here it did not show at the hundredths
digit. A single picture written with `--frames-dir` still holds only every second line.

## Open: one frame of "YOU WIN"

When a lost battle's result screen appears, its first frame says "YOU WIN" and every later one "YOU LOSE". Drawing every frame gives the
same, with compiled vector code and the software renderer. Whether the console also shows that frame is unknown. The loss itself is handled
as a loss: the bet is taken.

## Not observed

Sound judged by a listener, other languages, other courses,
Windows, macOS, and a window with live input. "Current Video Mode:" shows no value on the 50/60 Hz menu; whether the console
prints one there is unknown.

## The check of the finished files of 1.0.0

Version 1.0.0 was published on 27 December 2026 (UTC) from commit c56d278, workflow run 52169928203. The published files have the checksums of the
files checked here.

- [x] The three packages built by the workflow from the released commit, with their checksums
- [x] The finished Windows EXE under Wine: accepts the real disc and begins the setup (stopped while it compiled), refuses two other games and
  a file of zeros
- [x] The finished Linux AppImage: update over an installed 0.1.3 in 21 minutes; card and quick saves stay, untouched keys become the new ones,
  the saved career shows the same five pictures, each launcher setting starts
- [x] The finished Linux files in a folder with an apostrophe, brackets and an ampersand: the same 31 pictures, and a start in a window
- [x] A race at 16:9 in a window of the finished AppImage on the graphics card, started with `--widescreen` and no disc named
- [ ] RecompLauncher's page shows 4 of 4 features

Not needed for the release, and open for longer: see [ACCEPTANCE.md](ACCEPTANCE.md).

## Next

1. A test by hand; the list is in HAND-TEST.md.
2. The Windows and macOS packages with a disc.
