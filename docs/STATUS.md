# Status, 24 December 2026

Unreleased. The European edition boots, and a test driver wins the first daytime event with pad input only. Buying a part, saving
and reloading after a full restart work. **No person has played it.** Every result below comes from the headless Linux runner on
SLES-53191.

## Disc

| | |
| --- | --- |
| Edition | Kaido Racer (Europe), SLES-53191, version 1.02, PAL, five languages |
| Image | 2,952,003,584 bytes, SHA-256 `68156547d415fdb48c3237d3b8c7de5a7e269af15caca0aa5b90411f7428be38` |
| Boot program | `SLES_531.91`, 2,552,240 bytes, SHA-256 `1338416f75356e455a2add4e0712753695eb125f8fd8b7495a5dc8c32ad06094` |
| Contents | 123 files; `BUILD.DAT` with `BUILD.TOC`, PSS movies, 14 IOP modules, no second EE program, no debug symbols |

The image matches the CRC in its archive. Image and boot program also match the SHA-1 sums that
[Kaido-Decomp-Racer](https://github.com/ShawnDarr96/Kaido-Decomp-Racer) publishes for this edition.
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
| Night battle | Rival Taichi Yumoto (Sepia Bullet) challenged in the Hakone parking area for 70,000 CP. Driven in the rain for 24.8 s until the gauge was empty: "YOU LOSE", the bet is taken, back to the parking menu. A won battle has not been seen. Road, rain, headlights and both cars look right in 14 pictures (software). `tests/night-battle.inputs` plays all of it from a cold boot, 25,836 frames, with an identical result picture |
| Graphics card against software | Showroom: no pixel differs by more than 2 levels. Start line: about 500 pixels do; the visible part is the bottom edge of the small map's white frame, dotted on the card and solid in software. Open defect. (An earlier version of this file also called the right edge missing. That was wrong: enlarged, it is there) |

Points come from drifting. "Collision bonus" pays 1,000 and 2,000 points in the winning run; nobody has compared that with a console.

**50 Hz speed:** the event countdown loses one second per 60 frames while the disc runs at 50 frames a second, so the game is about 17%
slow in 50 Hz mode. This is the game's own doing: its car update passes a fixed 1/60 s per frame (read in Kaido-Decomp-Racer). The 60 Hz
choice on the first menu should therefore play at the intended speed; it has not been tried here.

## Fixed: trees stretched over the road

The vector programs write the last vertex of a strip in the instruction after `XGKICK`. The backend read the packet too early and
drew triangles that the game had rejected. `patches/vu-kick-store.patch` sends the packet after that one instruction when it stores
to vector memory. Compiled and interpreted vector code give identical pictures at both places checked, in software:

- Start line at Hakone, frames 7204 and 7212: clean road.
- Showroom, frame 4000: whole car. **Not identical to the picture without a patch:** 108 pixels differ (60 on frame 3960), all in a
  thin line along the car shadow. Enlarged, the unpatched picture has a jagged sliver there and the patched one has a clean edge. The
  patched picture is very likely right (one more rejected triangle gone); no console picture confirms it.

The first version (`vu-deferred-kick.patch`, 83eabbf to 0bcf714) was wrong. It held every packet until the next kick, repaired the
road and removed body panels from the showroom car. I first took that showroom difference for harmless. Do not use it.

Whole Turbo Festa course, in-car view: 54 pictures, one every 100 frames (`tests/turbo-festa.inputs` from the grid), no stretched
polygons; all 54 equal the ones from the first patch. Other courses and cameras are unchecked.

## Speed

`tools/perf.py` times 900 frames of the night battle at 1x and 2x, on all allowed cores and on two, in under three minutes. No result yet:
the one trial ran beside many other jobs. The disc needs 50 frames a second.

## Not observed

A won night battle, sound judged by a listener, 60 Hz mode, other languages, other courses,
Windows, macOS, a window with live input, and speed. "Current Video Mode:" shows no value on the 50/60 Hz menu; whether the console
prints one there is unknown.

## Next

1. Find the cause of the incomplete map frame on the graphics card.
