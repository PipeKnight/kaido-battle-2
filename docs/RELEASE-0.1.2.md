Draft. This version is not released.

### Changed since 0.1.1

- The game now also starts on a computer without a usable sound driver, without sound.
- On Linux without a window manager, full screen shows the whole picture instead of a cut-off part.
- On Linux with an NVIDIA card, some starts send pictures to the card very slowly. The game notices this in more cases and takes another way.
- The setup now also prepares the graphics card, so the window stays black for less time at the first start: 6 instead of 18 seconds on my busy test computer
  (Linux, NVIDIA). Other systems and cards are not tested.
