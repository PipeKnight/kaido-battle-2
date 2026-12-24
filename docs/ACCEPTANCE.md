# Acceptance

Every item is open until STATUS.md names the evidence. Track Japan and Europe separately.
Ticks below are for Europe, software renderer, headless Linux runner. Japan has no disc and no ticks.

- [ ] Disc recognized by contents; unrelated game rejected
- [ ] EE program translated without rejected seeds or unsupported instructions
- [x] Title screen and main menu
- [x] Daytime event driven to its result, prize money paid
- [x] Part bought and fitted
- [x] Night rival battle driven to its result (lost; a win is still to be seen)
- [x] Save, full restart and reload: upgrade, money and result preserved
- [ ] Movies, music, engine and effects in sync
- [x] Speed above 50 frames a second in one night battle (limits in STATUS.md)
- [ ] Speed in the 60 Hz mode and in a real window
- [x] 60 Hz mode from a cold boot into the first race
- [x] Analog pressure: partial and full accelerator and brake measured in the game
- [ ] Classic pad, racing triggers and wheel with real devices
- [ ] Roadside foliage and rails: the sibling Drift 2 needed draw guards here
- [x] Windows, Linux and macOS packages built and compared (workflow run 51612378605 on commit adcefda)
- [x] Player setup from the Linux package with a disc, start with every launcher setting (no screen)
- [ ] The Windows and macOS packages set up and started with a disc
- [ ] A test by hand; the list is below
- [ ] RecompLauncher runs the profile; card at 5 of 6 or better

## To try by hand

For the first person with a real screen, sound and controller. Note the system, graphics card and controller, and what you saw.

1. First start: choose the disc image. The setup shows its progress and ends in the game. Start it again: no second setup.
2. Choose a language, then **Test NTSC(60Hz)** on the video menu. Does the picture stay, and does the game feel faster than in 50 Hz?
3. Opening movie, title and menus: picture complete, sound without crackling, music in step with the movie.
4. New Conquest game, buy a car, drive Turbo Festa in Hakone. Engine, tyres and music sound right? Steering and speed feel right?
5. Try half and full accelerator and brake, first with the classic layout, then with `--controls racing-triggers`.
6. Drive a night battle in the rain. Watch roadside trees, rails and lights for flicker or stretched shapes.
7. Save, quit, start again and load: money, car and results are there.
8. F1 menu: change the resolution, make a quick save and load it. Leave the window while accelerating: the car must not keep going.
9. Unplug the controller while driving and plug it in again.
