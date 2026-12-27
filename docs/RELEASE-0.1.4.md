Draft. This version is not released.

### Changed since 0.1.3

- On Linux the game can be set up in a folder whose path has an apostrophe, a round bracket or an ampersand in it.
- Saving to the memory card no longer costs a small hitch about a second after the save, which weak computers could show.
- Controllers the game does not know by their model are no longer ignored, for example 8BitDo pads in D-input mode. Press a button on the pad and it
  joins; a message says which player it is. Wrong buttons can be swapped under F1, Change keys.
- Windows: no empty console window stands beside the game any more when RecompLauncher starts it.
- The game now knows the button layouts of about 2,300 controllers from the community's list SDL_GameControllerDB, also those that its own library
  does not know.
- A controller that was unplugged or ran out of battery gets its player back when it is connected again, and messages say so. The game does not
  pause by itself then: F1 on the keyboard stops it.
- Drawing takes a little less processor time.
- The setup no longer refuses a European disc with another version of the program. It says that this version was not tested and goes on.
- New: a wider 16:9 view that shows a third more at the sides, as Picture format in RecompLauncher or with `--widescreen`. The race display and the
  menus are stretched, because the game has them for 4:3 only. The default stays 4:3.
- On a Windows computer whose graphics chip has neither Direct3D 12 nor Vulkan, such as the Intel HD Graphics 4400 of 2013, the start could crash.
  Now the processor draws, and a note over the picture says what is missing. Without such a card the game is too slow to play.
- A second that runs too slowly leaves a line in the log that says how busy the processor was and how often the program waited for the graphics
  card. If the game slows down for you, please send the log.
- Options such as `--widescreen` work without `--disc`: the game takes the disc image of the last start without options.
