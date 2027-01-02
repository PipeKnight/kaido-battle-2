# Acceptance

The current version is 1.0.5. Items ticked with an earlier version were not all repeated with it; STATUS.md says which build a result is from.

Every item is open until STATUS.md names the evidence. Track Japan and Europe separately.
A test by hand is welcome, but not needed for the first release.
Ticks below are for Europe, software renderer, headless Linux runner. Japan has no disc and no ticks.

- [x] Disc recognized by contents; unrelated games rejected (seven other PS2 discs and a file without a disc, STATUS.md)
- [x] EE program translated: every entry point I supplied accepted, no run met untranslated code (details in STATUS.md)
- [x] Title screen and main menu
- [x] Daytime event driven to its result, prize money paid
- [x] Part bought and fitted
- [x] Night rival battle won and paid out (`tests/night-battle-win.inputs`)
- [x] Save, full restart and reload: upgrade, money and result preserved
- [ ] Movies, music, engine and effects in sync
- [x] Speed above 50 frames a second in one night battle (limits in STATUS.md)
- [x] 60 Hz mode: the race aims at 60 pictures a second, and the pacing holds 60 and 50 against the system clock within 1% (a made-up program, STATUS.md)
- [ ] A race in a window timed at full speed
- [x] 60 Hz mode from a cold boot into the first race
- [x] Start in 60 Hz: from a cold boot into the first race, the line in the F1 menu, and the first menu as before when it is off (runner, software renderer)
- [x] Start in 60 Hz in the finished files of 1.0.3, with the option that RecompLauncher's setting passes (Linux)
- [x] Analog pressure: partial and full accelerator and brake measured in the game
- [ ] Classic pad, racing triggers and wheel with real devices
- [x] Roadside foliage and rails: no triangle crosses the camera plane, no draw guard needed (Hakone by day and night)
- [x] Windows, Linux and macOS packages built and compared (workflow run 51643626600 on commit 2a65486)
- [ ] The cover art as icon in all finished packages (Linux checked)
- [x] Player setup from the Linux package with a disc, start with every launcher setting (no screen)
- [x] Update from 0.1.0 to 0.1.1 on Linux: card, keys, settings and quick saves stay and work
- [x] Setup on Linux with only SteamOS's programs in reach, and a start in a window (not on a real SteamOS)
- [ ] A real SteamOS and an AMD Radeon card
- [x] Update from 0.1.1 to 0.1.2 on Linux: card, keys and quick saves stay, a career and a quick save of 0.1.1 load
- [x] Update from 0.1.2 to 0.1.3 on Linux: card, keys and quick saves stay, a career and a quick save load
- [x] Update from 0.1.3 to 1.0.0 on Linux: card and quick saves stay, a career and a quick save load, untouched keys become the new ones
- [x] Update from 1.0.0 to 1.0.1 on Linux, finished files: card, keys and quick saves stay, the career loads; quick saves of 1.0.0 run at 50 and 60 Hz
- [x] Update from 1.0.1 to 1.0.2 on Linux, finished files: card, keys and quick saves stay, the career loads
- [x] Update from 1.0.2 to 1.0.3 on Linux, finished files: card, keys and quick saves stay, the career loads
- [x] Update from 1.0.3 to 1.0.4 on Linux: card, keys and quick saves stay, a career and quick saves load (files of a3e1827)
- [x] 1.0.4: a daytime event won in 60 Hz, a whole night battle won with the cycles and sound of 1.0.3, a career saved and loaded (files of a3e1827)
- [x] The finished files of 1.0.4: the update, the same drives and a night battle won with the same pictures and sound, a start on an NVIDIA card
- [x] 1.0.4: the display settings of the F1 menu in a window on an NVIDIA card (files of a3e1827)
- [x] The EXE of 1.0.4 under Wine: the whole setup, two starts (files of a3e1827)
- [x] 1.0.5 on Linux: a whole setup with 178 vector programs, the opening film and a recorded drive with a slow disk, a night battle won, a career saved and loaded (files of 18f967b, no graphics card)
- [ ] The finished files of 1.0.5: a whole setup, the same battle, saving and loading, a start with every setting
- [ ] Update from 1.0.4 to 1.0.5: card, keys, remembered disc and quick saves stay, a career loads
- [ ] The EXE of 1.0.5 on Windows: accepts the disc as `.iso` and `.bin`, refuses others, the whole setup and a start from the start window
- [ ] 1.0.5 on a graphics card in a window, and "Auto" while vector programs are still being compiled
- [x] The finished files of 1.0.3: a daytime event won in 60 Hz, part of a night battle as in 1.0.2, a second start refused
- [x] The finished EXE of 1.0.3 under Wine: accepts the disc, refuses others and a cut copy, begins the setup
- [x] The finished files of 1.0.2: a night battle against a rival with the same pictures and sound as 1.0.1, a career saved and loaded
- [x] The Windows program hands on a usable input, however it is started (GitHub's Windows, a made-up program)
- [ ] The game itself started from RecompLauncher on a Windows PC
- [x] The finished EXE of 1.0.2 under Wine: accepts the disc, refuses others and a cut copy, begins the setup
- [x] The finished EXE of 1.0.0 under Wine: accepts the disc, refuses others, begins the setup
- [x] The finished EXE of 1.0.1 under Wine: accepts the disc, refuses others and a cut copy, begins the setup
- [x] Moving things shown once, lettering complete: window pictures by day and at night in Hakone
- [ ] The same watched in motion on a screen
- [x] 16:9 view: nothing missing at the edges in one race by day and one at night (Hakone, two cameras)
- [ ] 16:9 on other courses and in replays
- [x] The Windows files of 0.1.0 set up and started with a disc under Wine, without the EXE's own first steps
- [x] The EXE itself under Wine: accepts the disc, refuses others, runs the whole setup with the build tools in place
- [x] The finished EXE of 0.1.3 under Wine: accepts the disc, refuses others, begins the setup
- [ ] The Windows and macOS packages set up and started with a disc on a real PC and a Mac
- [ ] A test by hand; the list is in [HAND-TEST.md](HAND-TEST.md)
- [x] Play starts straight into the game: one window on Linux, no console beside it on Windows (Wine, a made-up game)
- [ ] RecompLauncher's page shows 4 of 4 features (3 of 4 on 2026-12-26; Straight to Game is in the profile from 1.0.0)
