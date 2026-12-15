# wkWormsOne

> **Superseded by [wkBallisticHistory](https://github.com/kai-dj/wkBallisticHistory)** (since 2026-12-11).
> This look lives on there as `worms1` – your own Worms 1 (BYO) works there the same way, plus a chimp-mode look-alike for everyone without Worms 1 – next to the other artillery-history looks, and it gets the
> fixes this module won't (e.g. here the fairness announcement in the game chat can stay silent).
> Please use wkBallisticHistory instead and remove wkWormsOne.dll. This repository stays as an archive, without updates.

A just-for-fun WormKit module for **Worms Armageddon 3.8.1**: it draws the game in the look of
**Worms 1** (DOS, 1995). Blocky Worms 1 worms, weapons, rope, labels, font and water, scaled up in
whole blocks, while W:A keeps doing all the game logic underneath.

> **Alpha, made for learning and fun.** Large parts are educated guesses (which Worms 1 frame fits which
> W:A animation). Expect worms that stand a pixel too deep, missing animations and red stand-ins.

## You need your own Worms 1

**Nothing from Team17 is in this repository or in the release.** At game start the module reads the
graphics (`DATA\MARS\WORMS`, `CROSS`, `FONT2`, `DATA\WATER` …) from **your own** Worms 1 / Worms United
installation, for example *Worms* on Steam or *Worms United* on GOG (both often a euro or two on sale).
`worms1-map.txt` only holds rectangle coordinates into those files.

## Install

1. W:A 3.8.1 with WormKit modules enabled (Options → Advanced → *Load WormKit modules*).
2. Unzip the release into the W:A folder: `wkWormsOne.dll`, `wkWormsOne.ini` and the folder `wkWormsOne\`
   (with `worms1-map.txt`).
3. If Worms 1 is not found automatically, set `Worms1Dir=` in `wkWormsOne.ini` to your Worms 1 /
   Worms United folder (the one that contains `DATA\MARS`; for Steam the `Worms` folder itself is fine).
4. Start a game. `wkWormsOne.log` says what was found and hooked.

Turn it off with `Enabled=0` in the ini.

### Other WormKits

wkWormsOne changes the way worms, objects, water and texts are drawn. Other modules that also draw
(zoom/renderer modules, hats, other skins) may fight with it. For a first look, try it with the other
render modules switched off.

## What it does

- **Worms:** each W:A worm sprite is replaced by a Worms 1 frame (from the WORMS sheet). Aiming uses
  Worms 1's three aim bands; weapons without a Worms 1 counterpart use the nearest Worms 1 weapon.
- **Objects:** projectiles, mines, crates, oil drums, explosions and graves come from the Worms 1 sheet.
  W:A-only weapons get the *red trick*: a related Worms 1 sprite, coloured red (sheep → sheep,
  holy hand grenade → grenade, …). Particles with no Worms 1 counterpart are hidden.
- **Ninja rope / bungee:** a line of red and orange blocks, like in Worms 1.
- **Labels and texts:** names, health, damage, fuse timers … in the Worms 1 font, in the team colour.
- **Water:** five Worms 1 wave layers from `DATA\WATER` instead of W:A's smooth waves.
- **Land:** optional block filter (`[Land] Filter=4`). Only the colours change, the outline stays exact.

All of it is switchable in `wkWormsOne.ini`. The mapping W:A sprite → Worms 1 frame is a plain text table,
`worms1-map.txt`. Edit it and restart the game to try a better frame.

## Fair play

wkWormsOne is a fork of [wkMinimal](https://github.com/kai-dj/wkMinimal). It hides some of W:A's
graphics (particles, the weapon icon on the rope …). That is not meant as an advantage, but to keep it
honest it **announces itself**:

- in every online lobby you are in (greentext);
- in the game chat at the start of each online game.

The MIT licence allows you to remove that. Please don't. A copy without the announcement, used in
online games, would be a cheat.

## How it was made

- **Worms 1 files:** Team17's *GSC3* packing was rebuilt from the game's code (`tools/gsc3.py`). The
  sprite sheet is 320 px wide with 16 × 16 cells and an 8-bit palette per theme (`COLTAB1`).
- **Worms 1 code:** `WRMS.EXE` (Watcom, DOS/4G LE) was loaded into Ghidra with
  [ghidra-lx-loader](https://github.com/yetmorecode/ghidra-lx-loader) (yetmorecode). Its
  animation table gives the first/last cell, speed and offset of every worm animation (death, bungee,
  rope, weapons …). Many entries in `worms1-map.txt` come from there.
- **W:A side:** hooks on 3.8.1's sprite, text box, label, polyline (rope) and rectangle (water) drawing,
  all found by byte pattern. The water waves are swapped while `layer.spr` loads.
- Research notes: [docs/research-notes.md](docs/research-notes.md).

## Known issues / not yet

- Many animations are guesses. Missing: jetpack, skip-go/surrender/victory dances, custom graves.
- Wind display, weapon panel and team bars are still W:A's.
- The water is glitchy and not really Worms 1 yet (layers, colours, "just glitchy") – planned for 0.2.0.
  `[Water] Water=normal` gives you W:A's water back.
- Teams other than red/green keep W:A's turn arrow.
- Only tested with W:A 3.8.1 (CD build) under Wine so far.

## Building

```
MINHOOK_DIR=/path/to/minhook ./build.sh
```

The build needs mingw-w64 (i686) and the [MinHook](https://github.com/TsudaKageyu/minhook) sources, and
produces `build/wkWormsOne.dll`.

## Credits

- Worms 1 and Worms Armageddon © Team17. This is an unofficial fan module.
- Byte patterns from rm-rf-worms' WormKits (WTFPL), two offsets from WormForge (MIT). See
  [THIRD_PARTY.md](THIRD_PARTY.md).
- Made by aik with a lot of AI help (Claude). The research was checked by hand in-game.

## License

MIT, see [LICENSE](LICENSE).
