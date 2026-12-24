# Status, 23 December 2026

Unreleased. The European edition boots, reaches its menus and career, and loads the first daytime event with a correct
picture at the start line. **Nobody has driven it yet.** Every result below comes from the headless Linux runner on SLES-53191.

## Disc

| | |
| --- | --- |
| Edition | Kaido Racer (Europe), SLES-53191, version 1.02, PAL, five languages |
| Image | 2,952,003,584 bytes, SHA-256 `68156547d415fdb48c3237d3b8c7de5a7e269af15caca0aa5b90411f7428be38` |
| Boot program | `SLES_531.91`, 2,552,240 bytes, SHA-256 `1338416f75356e455a2add4e0712753695eb125f8fd8b7495a5dc8c32ad06094` |
| Contents | 123 files; `BUILD.DAT` with `BUILD.TOC`, PSS movies, 14 IOP modules, no second EE program, no debug symbols |

The image matches the CRC in its archive. It has not been compared with a published dump database.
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
Other courses and cameras are unchecked.

## Not observed

Driving, a finished event, prize money, buying a part, night rivals, saving and reloading, sound, 60 Hz mode, other languages,
Windows, macOS, a window with live input, and speed. "Current Video Mode:" shows no value on the 50/60 Hz menu; whether
the console prints one there is unknown.

## Next

1. Find the car positions in memory and drive Turbo Festa to its result with the test driver.
2. Buy and fit a part, challenge a night rival, save, restart and check money, part and result.
