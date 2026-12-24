# Kaido Racer / Kaido Battle 2: Chain Reaction

An early, unreleased port of the 2004 Genki mountain racer for PS2. Supply your
own DVD image. The Emotion Engine program is translated on your computer and
linked with [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp),
pinned by revision and SHA-256 in `tools/backend.py`, plus the patches in
`patches/order.txt`.

Read [what has been observed](docs/STATUS.md) and [what is still open](docs/ACCEPTANCE.md)
before drawing conclusions. There is no download yet.

| Edition | Boot ID | Video |
| --- | --- | --- |
| Kaido Battle 2: Chain Reaction (Japan) | SLPM-65514 | NTSC |
| Kaido Racer (Europe) | SLES-53191 | PAL |

These IDs are candidates for recognition. They do not certify an edition.

## Build and test (Linux x64)

```sh
python3 tools/backend.py local/backend
python3 tools/inspect_disc.py game.iso --details
bash local/backend/scripts/port.sh kaido2 game.iso --native-only
python3 tools/probe.py local/backend/build/native-kaido2/ps2run game.iso \
    local/backend/games/kaido2 local/runs/boot --frames 3600 --every 300
```

Everything derived from the disc stays in the ignored `local/` directory.

## Other people's work

- [Kaido-Decomp-Racer](https://github.com/ShawnDarr96/Kaido-Decomp-Racer) by ShawnDarr96, a decompilation of the same edition. It has no
  licence, so only findings were used and no code: the checksums of the disc and the fixed time step of the car update.
- [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp) (MIT up to 17 December 2026): the backend, and from a later revision
  the `XGKICK` fix ae0af58a by ripsnort (`patches/vu-xgkick-delay.patch`).
