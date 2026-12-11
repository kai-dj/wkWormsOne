# Research notes

Working notes from development, kept as they were written: dates, dead ends and outdated status lines included (the top part is the pre-research; later sections supersede it). "aik" is the author, quotes are from the author's test sessions.

Idea by aik (2026-12-10), in the direction of [wkMinimal](https://github.com/kai-dj/wkMinimal): a skin module that draws the primitive, blocky worms and weapons of Worms 1 (DOS, 1995) in W:A 3.8.1 – integer-scaled onto the W:A worms, and maybe a pixel filter over the land as well (display only: slopes, collision etc. keep W:A's full resolution). Status: idea + pre-research only, nothing built. Working name wkWormsOne.

# Pre-research Worms 1 (2026-12-10)

Source: `../../archiv/worms-1/installation-worms/` (DOS install, `BIN/WRMS.EXE` = DOS4GW LE executable; also the CD copy and the GOG **Worms United** installer in `archiv/worms-1/`).

## How Worms 1 draws: sprites, not primitives

- All graphics are **8-bit indexed images**, packed with Team17's **GSC3** format, the worms in **one sprite sheet** 320 px wide: `DATA/MARS/WORMS` (250,880 bytes unpacked = 320 × 784). Cells are 16 × 16 px, 20 per row; rows = animations (walking, aiming at angles, jumping, weapons, dynamite, parachute, crate, digits, PAUSED/DEMO …). Picture: (picture of the sheet: not published, Team17 graphics) (palette `MARS/COLTAB1`).
- Other GSC3 files: `ICONS` (30,720), `FRONTFNT`, `CROSS`, `SCORB*`, `WLOGO`, `WATER`, `SNOT`, `LAYER2/3`, `MLAYER2/3` (82,944 each), per theme `LAND1` (64,000 = 320 × 200, theme textures) and `BACK1/2`. Not GSC3: `COLTAB1` / `FCOLTAB` (palettes), `FONT1/2`, `LAND2`, `LOGO3.WRW/.WCT`, `CUSTOM/GFX/*.PCX/.BK1/.BK2/.INF` (custom landscape kit, own tool `GFXCON.EXE`).
- **Palette** `COLTAB1`: 256 × 4 bytes `0, R, G, B` (8-bit values).
- **GSC3** (rebuilt from WRMS.EXE, LE object 1: loader 0x165C5 / 0x16658, unpack 0x1614B, helpers 0x160A9 / 0x160ED, checksum 0x16122; compressed input must fit the 0xA000-byte depack buffer):
  - header `"GSC3"`, u32 checksum, u32 unpacked size, then the stream.
  - token byte `b`: bit 7 = copy from output (else literals), bits 5–6 = number of extra bytes (big-endian) for the count, count = value + 1.
  - copy: offset byte `o`: bits 6–7 = extra bytes, distance = value + 1 back from the end of the output.
  - checksum: `h = rol(h, 1) xor byte` over the unpacked data.
  - [tools/gsc3.py](../tools/gsc3.py): unpacks every GSC3 file of the install, all checksums ok. [tools/le.py](../tools/le.py): cuts the LE objects out of WRMS.EXE (for objdump; Ghidra has no LE loader built in).

## Sizes: does Worms 1 map onto W:A with an integer scale?

| worm               | Worms 1 (bbox) | W:A                                   |
|--------------------|----------------|---------------------------------------|
| standing / looking | 5–7 × 9–11 px  | 22 × 26 (`wbrth1`), 18 × 27 (`wwalk`) |
| collision mask     | –              | 9 × 16 (`masks.img`)                  |

- **×2**: 10–14 × 18–22 → about the W:A hitbox plus a bit; the worm looks smaller and more "toy-like" than a W:A worm.
- **×3**: 15–21 × 27–33 → about the visible size of a W:A worm (a little taller).
- So: both work; ×3 for "same size as before", ×2 if the pixels should match a ×2 land filter. To be decided by eye.
- Pixel filter for the land: draw the land image downsampled (2 × 2 or 3 × 3 blocks, colour = e.g. the top-left or majority pixel) – display only, W:A's land mask stays as it is.

## How far wkMinimal already prepares this

Usable as is (see [wkMinimal](https://github.com/kai-dj/wkMinimal), 3.8.1):

- **Worm drawing**: wkMinimal runs the worm's own render with every sprite skipped (`DrawSpriteLocal`, pattern from wkHatFun) and draws something else in its place – including the facing (0x40000 = right), aiming (crosshair sprites, +0x24C angle), charge (+0x248) and the worm states (0x67 aiming, 0x68 charging). That is exactly the hook where a Worms 1 sprite would be blitted instead of the hitbox.
- **Objects**: HandleMessage hooks for mine, missile, arrow, oil drum, crate (render replaced) → hook points for Worms 1 weapons/objects.
- **Land**: palette remapping (Palette \#3), the "new land" sweep (girders, arrows), the DrawRect hook for water, detail level forced → place for a land filter.
- **Team colours**: from crosshair/arrow file names per team (still not quite right in wkMinimal).

From wkHatFun: frame choice like the game (loop/ping-pong, rounding bit), rotation / flip flags (0x1000000 quarter turns, 0x800000 reverse) and the 574 animation families → a mapping "W:A animation → Worms 1 row" can use families. Missing for wkWormsOne:

- a mapping of the ~575 W:A worm sprites (and weapon sprites) onto the much smaller Worms 1 set; whatever has no counterpart (W:A has far more weapons/moves) falls back to the nearest one or to a wkMinimal hitbox;
- blitting own 8-bit sprites in W:A's sprite palette (wkHatFun does this already for hats: own `.spr` in the game palette, sprite ids 900–1023) – Worms 1 colours would be mapped to the nearest W:A palette colours;
- the land filter itself (where W:A draws the land image to the screen).
- Assets: read at setup time from the user's **own** Worms 1 copy (like wkHatFun's `setup.py` reads Gfx.dir) – no Team17 graphics in a repo.

# Next steps (when it's time, no rush)

- Label the rows of the sprite sheet (which animation, how many frames, 16 × 16 cells; aiming rows = angles).
- Find the Worms 1 weapon/object sprites (bazooka shell, grenade, sheep …: probably further down in `WORMS` or in other files).
- First proof of concept: one W:A animation (standing/walking) replaced by the Worms 1 walk cycle, ×2 and ×3, in a replay.
- Land filter: find the land blit in 3.8.1 (Ghidra), try 2 × 2 / 3 × 3 blocks.

# Proof of concept 1 (2026-12-10 evening) – inside wkMinimal, `[Worms] Mode=worms1`

- aik: aim for **×2** (the Worms 1 worm must not be smaller than the W:A hitbox – at ×2 it is about 10–14 × 18–22, ok), but try ×3 before deciding. Land filter later (its grid must line up with the worms' grid).
- Built in `../wkminimal/src/wkMinimal.cpp` (backup `wkMinimal.cpp.vor-worms1-2026-12-10`): wkMinimal's worm render with all sprites skipped; the skip stub now also records the frame argument (animation progress). The first skipped sprite (body) → Worms 1 cell (table `worms1Cell`: `wwalk` row 0 cols 0–4, `wwalkd` 5–9, `wwalku` 10–14, `wbaz*` row 1 col 0, everything else row 0 col 0 = standing), drawn with DrawRect: every Worms 1 pixel a Scale × Scale block, runs of one colour merged; colours = nearest W:A sprite palette slot; mirrored when facing left; feet on the hitbox bottom; `Snap=1` puts all worms on the same Scale grid (for a later land filter).
- Ini (`../wkminimal/wkMinimal.ini`, backup `wkMinimal.ini.vor-worms1-2026-12-10`): Enabled=1, everything else normal (water, land, objects), `Mode=worms1`, `Scale=2`, `Snap=1`, `Worms1Sheet` → `worms1.bin` (`tools/export_sheet.py` from the own Worms 1 copy; not for a public repo).
- Replay export ✓ (`poc/poc1-scale2*`, `poc/poc1-scale3*`, replay 2026-12-10 16.48.44, 0:20–0:28).
- Seen: works; name/health labels stay at W:A height (far above the small worm → lower them like wkHatFun lifts them); hats (wkHatFun) disappear with the skipped sprites.
- Idea (aik): with wkHatFun running, a simple fixed pixel hat in team colour on the Worms 1 worm (same for all animations) instead of the normal hats, which can't fit.
- aik after the first look (live): "already a blast"; ×3 or even ×4 conceivable at first sight – decide in play. Sizes: ×3 ≈ 15–21 × 27–33 (about a W:A worm), ×4 ≈ 20–28 × 36–44 (clearly bigger than a W:A worm, overhangs the hitbox).
- aik live with ×4: "feels very close to the W:A worm" → ×4 is the current favourite (ini `Scale=4`; code default still 2). Hitbox overhang at ×4 still to be watched in play (rope, tight caves).

# Own module (2026-12-10 evening) – no dependency on wkMinimal

- `src/wkWormsOne.cpp` = fork of wkMinimal with the worms1 mode (wkMinimal's own display options removed 2026-12-11); own announcement in lobby + game chat ("a fun WormKit that draws worms like Worms 1 (1995) – what you see is not the exact hitbox. Not for fair games!"); `wkWormsOne.ini` / `.log` here; `build.sh`. Linked into the CD prefix (`wkWormsOne.dll/.ini` symlinks). wkMinimal is back to its old state (source + ini restored, `Enabled=0`; the POC source stays as `../wkminimal/src/wkMinimal.cpp.worms1-poc-2026-12-10`).
- Ini now: `Scale=4`, `[Land] Filter=4`, water/land/objects normal.

# Land filter, first try (2026-12-10)

- `[Land] Filter=N`: every N × N block of the land image (Landscape = DDGame+0x20, image +0x910, 1920 × 696, 8 bit) gets its most frequent land colour, at most every 100 ms over the whole image. **Safe variant**: zero pixels stay zero, land stays land → only the texture becomes blocky, the **shape** (edges, craters) stays exact. Reason: not yet checked whether W:A uses this image for anything but drawing (collision is believed to be separate – to check in Ghidra before the shape gets pixelated too; a changed shape in the sim = desync).
- Result (`poc/poc2-scale4-landfilter4-frame.png`): already reads very "Worms 1"; edges stay smooth, so blocky inside + smooth outline. Decorations (objects drawn into the land: UFOs, flowers) become blocky as well.
- Open: pixelated edges (needs the collision check), crater rims (soil texture, redrawn by W:A → filtered on the next pass, may flicker), cost (~1.3 M px per pass; dirty rectangles would be better), grid origin = image 0,0 (worms snap to world 0,0 – same if image = world, to verify).

# Plan / wishes (aik, 2026-12-10)

- Name/health labels in the **Worms 1 style** (font from `DATA/MARS/FONT1/2`, not GSC3 – format still to find).
- Small **mapping tool** (like the hat-line editor): W:A animation → Worms 1 row/frames, with per-entry tweaks (offset, colour swap, mirror) – most extra W:A animations only need small changes (other colour etc.).
- Weapons and projectiles reskinned too (Worms 1 weapon sprites: further down in `WORMS`, `ICONS` …).
- Pixel hat in team colour with wkHatFun (see above).
- Worms 1 itself to compare: (local DOSBox setup) (DOSBox, GOG **Worms United** unpacked with innoextract, CD image `WORMS.DAT` + OGG music; the extracted 1995 CD lacks `DATA\SET1` which the newer WRMS.EXE checks).
- **Live test (aik): land not blocky** – the filter ran (log), but the live display caches the land and only redraws regions W:A marks. Replay export redraws everything, hence the difference. Fix: after each pass call `RedrawLandRegion` 0x57CC10 (EAX = landscape, stdcall x1, y1, x2, y2; pattern from wkJellyWorm, WTFPL) for the changed area – what `Landscape::plot` 0x57CE30 and the explosion 0x57C820 do as well (Ghidra 2026-12-10). Replay ✓ (no crash, one full redraw at the start), **live test open**.
- WormForge (`terrain.rs`, `offsets.rs`): walk collision = separate BitGrid Landscape+0x914, picture +0x910 is **not** walk collision, soil layer +0x91C. **But**: "the landscape checksum covers the picture or soil layer on older logic versions" → changing the picture might trip a checksum online (depends on the logic version). Until checked: land filter offline/replays only; pixelated **edges** (picture only, collision untouched) are possible in principle.

# Worms 1 look, from aik's DOSBox game (screenshot, not published, 2026-12-10)

- Name + health: **no boxes** – plain text on transparent background, name in CAPITALS, health centred below it, pixel font with a dark outline/shadow, coloured per team (e.g. yellow "GEORGE", white "GINGER"/"DODGER"). Font probably `DATA/MARS/FONT1` / `FONT2` (not GSC3, format open).
- Also seen: weapon name in big letters at the bottom centre ("BAZOOKA"), bottom panel with the WORMS logo + wind bar, team health bars at the top, explosion = yellow/red star sprite.
- Plan: label hook (DrawWormLabels 0x50FDC0, known from wkHatFun's label lift) → draw name/health ourselves in the Worms 1 font instead of W:A's boxes, positioned for the small worm.
- FONT1 (3840 bytes) / FONT2 (7104 bytes): raw, not packed, 8 bit, background index 128 like the sprite sheet; FONT1 uses only 1 / 4 / 15 (text, outline/shadow, …), FONT2 more colours. Glyph layout **not** found by guessing (8×8, 6×10, 320-wide strip … all garbled) → next time from the loader in WRMS.EXE (xref of "DATA", LE object 1, see `tools/le.py`), or simply read the glyphs from a DOSBox screenshot.
- **Live test 2 (aik, 2026-12-10)**: land visibly blocky ✓ (RedrawLandRegion works). The silhouette still shows 1-px land detail at the edges (shape untouched by design) – "maybe the best solution" (aik). Option for later: pixelate the edges in the picture only (collision +0x914 untouched) – first check whether 3.8.1's land checksum reads the picture.

# Mapping table + general replacement (2026-12-10 evening)

- `worms1-map.txt` (text, documented in its header): `[worm]` = body sprite of a worm (walk ×3 slopes, bazooka, fallback "\*" = standing), `[object]` = any other sprite **everywhere** (stub on DrawSpriteLocal: a sprite in the table is drawn by us with W:A's own layer and position, otherwise W:A draws it). Entry = rectangle strip in the sheet + frame count + step + anchor (`c` / `feet`) + flip; W:A's frame progress (projectiles: angle) picks the frame.
- First draft (guesses marked "?"): bazooka shell (row 20, 16 angles) for missile/homing, grenade (row 22, 8), banana (row 37 cols 8–15), mine, lit dynamite, crates (no parachute), gravestone, explosion stars ← exfoom/expow/exbiff/expoot, white flash circles ← circle25/50/75/100, crosshair, turn arrow.
- Work list: the module logs every sprite it meets without an entry ("unmapped object sprite …", "unmapped worm sprite … (fallback)") → that list is the input for the mapping tool. Seen so far: bubble1–3, cursor\*, skdsmoke, spangle\*, wbrth1 outside a worm render.
- Replay checks: crates, mines, crosshair replaced ✓ (2026-12-10 16.48.44); banana + circle25 matched in a 2017 rope race (no weapon fight there) – projectile angles/orientation still unchecked → live game with weapons.
- Sheet catalogue (by eye, rows of 16 px; `poc` pictures): 0 walk (flat/down/up ×5), 1–5 same holding a weapon (1 bazooka, others ?), 6–8 firing something with a blue flash (3 angles?), 9 jump/flip?, 10 yellow helmet poses, 11–12 dynamite pull + lit dynamite, 13–14 dig/emerge?, 15 tumble, 16 teleport sparkle?, 17–19 / 23–24 / 29–33 / 40–42 firing guns at angles (uzi/minigun/shotgun ?), 20 bazooka shell ×16, 21 ? , 22 grenade ×8 + small things, 25 throwing (grenade arc), 26–28 more poses, 34–36 stars ×3 + flash circles ×5 + cursor arrows, 37 "LEFT = PLAY ★ RIGHT"
  - banana ×8, 38–39 walk with weapon (row 0 poses), 43 white blobs (smoke/clouds?) + marker, 44–45 rope/fall poses?,

  46–47 girders + "GENERATING LANDSCAPE…", sheep, fire, 48 gravestones/markers 1–8 + flames.
- Where a tool is needed: rows marked "?" (which weapon is which), aim angle ↔ firing rows (W:A aims in 32 steps, Worms 1 rows show ~3–5 angles), worm states without a Worms 1 counterpart (rope, jetpack, parachute, ninja, …: pick nearest + small changes like colour), per-entry offsets/rotation direction of projectiles.

# Water (aik, 2026-12-10, screenshot, not published)

- Worms 1 water is **not** minimal: layered waves, here dark red (lava-like) – colour probably per theme (or a setting, not looked at yet). → wkWormsOne does not take wkMinimal's water line, but Worms 1 water: mapped + scaled sprites (sources: `DATA/WATER` 95,040 bytes and `DATA/MARS/WATER` 92,160 = 320 × 288, `DATA/HELL/LAVA`, all GSC3), drawn like Worms 1. Ini stays `Water=normal` until then.

# Weapons round 1 (2026-12-10, after aik's short test)

- aik's test: land 4×4 ✓, crosshair ✓, dynamite explosion ✓, dynamite 5× too big, bazooka stayed level when aiming up, shared weapons (fire punch …) not mapped, water/background normal (Worms 1's pointed waves wanted).
- Finding: Worms 1 has **no** fine aim poses. Weapon rows (1–5, 38, 39) = 3 bands × 5 walk frames: flat / weapon down / weapon up (measured 0°, −20°, +37°); firing rows come in threes (6/7/8 blowtorch + bazooka backblast, 17/18/19 shotgun, 40/41/42 uzi). → table options `aim` (band from the worm's aim angle +0x24C, ±0x1C00 ≈ 20° around level; not aiming → slope), `slope` (band from W:A's d/u name suffix), `band=dx,dy`, `size=N` (dynamite `size=25`).
- Mapped now (guesses with "?" in the table): bazooka/homing/mortar, shotgun (+ shot, pump), uzi (+ firing), minigun as uzi, throwing aim for grenade/cluster/banana, blowtorch (+ working), drill, fire punch, dragon ball, kamikaze, dynamite in hand, teleport dissolve, backflip, flying/rolling; objects: grenade, cluster + fragments, dragon ball, mine (row 22 col 16), fire, mortar shell. Fallback "\*" leans with the slope.
- Note: W:A's aim sprites (wbaz …) get a constant frame progress 0x8000 – the angle is only in the worm task.
- Next: Worms 1 water (pointed waves) instead of W:A's.

# worms2d.info, first generation (pages saved 2026-12-10 in `ref/worms2d/*-2026-12-10.*`)

Saved: Worms, WormsDC, Customisation (WormsDC), DIY terrain, Mountain set, Monochrome map (1st gen.), WormPrefs, CUCD7, Game logic, Tricks and glitches (1st gen.). (Soundbanks + File formats were already there from 2026-11-23, same revision.) Useful for wkWormsOne:

- **Water has styles**: WormsDC maps choose "water, fire or gloop" + water palette + sky gradient (Customisation, DIY terrain). aik's red water in the DOSBox screenshot = probably the fire/lava style of that theme. Worms 1 DOS files to match: `DATA/WATER`, `DATA/<theme>/WATER`, `DATA/HELL/LAVA` → water style per W:A map (by water colour?) or ini choice.
- **Fixed palette slots** (DIY palette rules, DC – likely the same idea in DOS): 0 transparent/dark, 1 white (sheep, worm eyes, name/HP font, graves), 2 pink (worm bodies, font antialiasing), 3/4 crates, 5/6 mines, 7–15 free. → crates and mines are drawn in theme colours; the name/HP font = white + pink edge (fits the screenshot: light letters, no box).
- **Mountain sets**: 2 layers (back 384×28, front 384×110) = the Worms 1 background mountains → later a Worms 1 background in W:A (`DATA/<theme>/LAYER2/3`?).
- Monochrome maps (DC, .GFT 960×350) – W:A can't load them directly; Worms 1 maps are 960×350 (W:A 1920×696 ≈ ×2).
- Glitch list (1st gen.): nothing that touches us; "Launch point of grenades not aligned with throwing animation" (DOS) – same will happen with our throw mapping, so not our bug.

# Weapons round 2 (2026-12-10, aik's test game 2)

- aik: mines odd, crates showed parachute + clipped crate, bazooka didn't aim, shell pointed wrong (left?), banana good but big (check sizes in Worms 1 itself, same for dynamite), banana aim looked like a pistol, fire punch/kamikaze/dragon ball need the red bandana, white dashed line under explosions, teleport ✓, labels still W:A, charge indicator missing, sheep/oil drum exist in Worms 1 too.
- Fixes: shell `rot=4` (W:A frame 0 = nose up, clockwise; Worms 1 row 20 col 0 = nose left, col 4 up); bazooka aims via rows 6/7/8 col 18 (measured 0° / −27° / +25°; row 1 only tilts the body); aim band always from +0x24C (state check dropped, band changes logged "aim …"); crates: W:A's tall `*crate2` = parachute version (13×23, `off=0,-5`), others crate only (13×12); the white dashed line = the "LEFT = PLAY" text of row 37 inside the star rectangles → cut; uzi = row 38 (small gun, same as firing rows 40–42), minigun = row 39 (?), throwing = row 25 col 0 (holding the green grenade, no aim poses in Worms 1), dragon ball = row 27 (bandana), fire punch in the air = row 9.
- Size check against W:A sprites: grey can row 22 col 16 = 6×8 → ×4 24×32 ≈ W:A oil drum 24×35 → **oil drum** (not the mine); tiny green 3×2 (row 22 cols 8–15) → ×4 ≈ W:A mine 16×9 → mine (?); sheep row 47 bottom 6×5 → ×4 ≈ W:A 32×21.
- Palette hint from worms2d (DC: crates 3/4, mines 5/6) does **not** hold for the DOS sheet (index 3 = worm green there).
- Objects now mirror when W:A's sprite faces left (sheet faces right), like the worms.
- `PassExtras=1`: a worm's other sprites without table entry (charge indicator …) are drawn by W:A again (thunk `callDrawLocal` into the original DrawSpriteLocal); log "worm extra … -\> table / W:A / hidden".
- aik in Worms 1 (2026-12-10): grenades are not thrown but tossed up and **kicked** → row 25 = that move (`wthrow*` mapped). Banana etc. are not in Worms 1's weapon options (crates/cheats? → worms2d "Cheats (first generation)" not saved yet).
- aik's Worms 1 cut-outs (2026-12-10): dynamite ≈ worm-sized (size option back to 100), fire punch in flight = the tall bandana worm (row 9), standing fire punch = bandana pose, impatient idle "big head / big eyes" = row 21 → W:A `wbghead*`, turn arrow in team colour (sheet: green + red only → `arrowdng/arrowdnr`, other teams stay W:A), name + health = white text without box.

# aik's test 3 (2026-12-10 evening)

- [x] bazooka shell (+ its trail?), shotgun "really good", sheep nice, health crates good, forward jump with flips a bit over-athletic but fine, backflip ok (landing transition confusing).
- Changed: mines = whole cell content (were clipped; covering more is fine – the opposite of a cheat, announcements stay), sheep flip 2 (sheet faces left), **Scale=3** (aik: ×4 too big, aiming didn't match the sprite; ×3 → headshots ≈ headshots, dynamite/banana smaller too).
- Wishes: bazooka aim with more steps (interpolate, at least a vertical step) – Worms 1 has 3 poses → draw the weapon ourselves (cut the grey weapon pixels off the body, rotate/draw as pixel line by angle); Worms 1 **power bar** instead of W:A's (W:A's looks bad on blocky worms – need a Worms 1 screenshot of it); projectile trail particles from Worms 1; grenade kick animation (W:A throws instantly → play the kick when the throw starts, or delay the visible grenade?); backflip landing; parachute crate drop / crate teleport not seen yet.
- `DATA/MARS/CROSS` is not a crosshair but the **8 gravestones** (white, + the same on a red tile) → appended to worms1.bin (y 784–809), W:A grave1–6 mapped. Worms 1's crosshair (aik's screenshot: white plus, dark centre) is not in any file – drawn in code → redrawn by hand in `export_sheet.py` (y 810–816, our own pixels, no Team17 asset). Missile trails hidden (Worms 1 has none – aik, homing missile).

# Release idea: prebuilt DLL, graphics from the player's own Worms 1 (2026-12-10)

- aik: Team17's graphics must not ship; players should use their own Worms 1 files; noobs should be able to try it → prebuilt DLL + ini, **no extra tool**: the DLL reads `DATA\MARS\WORMS`, `CROSS`, `COLTAB1` itself (GSC3 unpacker in C, checksums checked) from `[Worms] Worms1Dir=` or the usual GOG/Steam folders (logged if not found). The crosshair is our own pixels in code. `tools/export_sheet.py` / `Worms1Sheet=` stay as developer path.
- Built after aik's test 4 (the loaded DLL must not be replaced mid-game); syntax-checked.

# aik's test 4 (2026-12-10 evening)

- Power bar "pretty great" ✓; backflip odd but liked, over-athletic jumps stay.
- Built: unmapped weapon/tool animations are **marked**: aiming (state 0x67/0x68) → "?aim" = bazooka pose with **red weapon**, otherwise → "?weapon" = **red worm**; idle/move animations (list `isPlainMove`) keep the plain fallback. Table option `tint=body` / `tint=gun` (palette classes pink / grey → red of the same brightness). Fire (`petrol-*`, `petrol1–6`) → Worms 1 flames (row 47), half block size (?).
- Open (aik will send screenshots): Worms 1 ninja rope look (also visible in aik's HmP team flag / TUS avatar), air strike (Worms 1 has one), fire look; blowtorch: worm floats + head in the land above the tunnel (row 7 = digging down sits 2 px higher in its cell; W:A's tunnel is W:A-worm high, the ×3 Worms 1 worm is taller) – which direction was dug?
- Replays: Worms 1 has no replay files (only the in-game "action replay" of a shot) → nothing to analyse there.

# aik's Worms 1 screenshot session (2026-12-10, DOSBox Ctrl+F5, 56 × 320×200, (local DOSBox setup))

- Screenshots are palette-indexed and the sprite colours match COLTAB1 → **pixel-exact search** of every sheet cell in every screenshot (scratch script `match.py`, numpy): tells which cells Worms 1 really draws for what.
- Found: **mine = row 22 col 0** (grey-green pill, lying on the map, often in pairs) – not the tiny green things; **air strike bombs** = tiny green 2×2 (row 22 cols 8–15 family) falling diagonally (plane too fast to catch); crate on parachute = rows 1+2 col 19 ✓; red turn arrow ✓; kamikaze flying = row 24 col 10; blowtorch = rows 4/6/7 (straight / diagonal).
- **Ninja rope**: 1-px line, pixels alternating red (255,0,0, index 10) / orange (255,170,0, index 9) – dotted look. Bungee the same line.
- Air strike explosion: lots of small orange/red flame bits = the row 47 flames (= our "fire").
- Bazooka: only the 3 poses – aik: "with the crosshair that's simply original", interpolated steps not wanted after all.
- No fire/napalm seen in Worms 1; Worms 1 worms don't do wild flips (ours stay athletic – aik: keep).
- Several weapons only via crates in Worms 1, no real schemes.
- **Ninja rope built** (2026-12-10): W:A's RenderRope (3.8.1 0x500720, only caller) draws via 0x541DD0 (one colour, render command 8: EAX scene, EDI count) **or** 0x541E50 (two colours, command 9: ECX scene, ESI count, stack points, colour, colour 2, ret 0xC) – in a game always the latter. Both hooked; the line is drawn in blocks of the worm scale, alternating Worms 1 indices 10 (red) / 9 (orange); `[Worms] Rope=0` = W:A's rope. Replay ✓ (rope race 2017). `ropecuff` hidden; worm on rope `wbatrope*` → row 45 (16 turns, guess – position relative to the rope end still off). The box at the rope end in the test replay = wkHatFun's hat (hat on the W:A head position) → pixel hat idea. Ghidra script `RefsTo.java` (callers of an address) added.
- Idea (aik, not now): TAS-like automation for frame-exact Worms 1 screenshots (DOSBox input scripting / savestates?) – W:A has replays with frame export, Worms 1 has nothing like it.

# Round 5 (aik's test 2026-12-10 evening) – "nothing smooth left"

- aik: mines/sheep etc. placed with the plain worm (Worms 1 shows the naked worm) → done (`wminlnk/wminbak/wshp/wair/wtel`). Air strike ✓, mine kick = good compromise, rope "sehr geil" (grip offset → 0.2.0), fire ✓; rising "comic bubbles" and all particles without Worms 1 counterpart → hidden (`smk*`, `elip*`, `bubble*`, shell casings, hit sparks …).
- Rule: no counterpart → nearest Worms 1 object drawn red (`tint=all`): mail/carpet → strike bomb, super/aqua sheep, skunk, mole, cows, old woman → sheep; pigeon, arrow, meteor → shell; holy grenade, petrol bomb → grenade; MB bomb, donkey, vase → oil drum. Strike/teleport pointer = Worms 1 yellow arrow (row 35 col 16).
- **Labels in Worms 1 style** ✓ (replay): FONT2 = 296 × 24, 4 bands × 6 rows (white, yellow, blue, red = Worms 1 team colours), 59 glyphs × 5 px from ' ' to 'Z', 128 = background, 15 = black shadow. aik's screenshot: health directly on the head, name right above, team colour. Hook on DrawWormLabels (decompiled conditions in the code comment); W:A red/blue/yellow → Worms 1 bands, green/magenta/cyan → white glyphs recoloured. `[Worms] Labels=0` = W:A's.
- **Water (not finished)**: `DATA\WATER` = 40 strips of 264 × 9 = 5 layers × 8 frames (same shape, brighter to the front; indices 80–92 = dark→bright ramp in every theme); measured layer offsets in a screenshot ≈ 0, 10, 19, 24, 27 px, ~37 px of water. Plan: swap the pixels of W:A's `layer.spr` (160 frames, 256 × 48 cells, waves y 10–42, tiled) – code `w1Waves()` is there, but `layer.spr` is a **terrain sprite**: no ProcessSprite, the loader (0x56A4C0, object in display\[0xF75+id\]) leaves frames as surfaces (20-byte table at +0x6C: box + handles), so the pixels have to be swapped while loading – next: decompile 0x5733B0 (reads the file through the VFS). Ini back to `Water=normal`.
- WRMS.EXE = Watcom + DOS/4G, **LE** executable (MZ stub, LE header at 0x2A50) – Ghidra needs an LE/LX loader extension.
- **From WRMS.EXE** (`../ghidra-w1/README.org`): the animation table 0x6E1DC fixes the row catalogue – rows 11–12 = **death** (self-destruct, state 10 "IS AN EX-WORM"), not dynamite in hand → `wdie*` mapped there, `wdyn*` = plain worm. Grenade kick frame = cell 512 (row 25 col 12); bazooka launch at cols 12/12/12 of rows 6–8 (dx −7 confirmed); rows 29–33 = minigun firing; row 23 = kamikaze tying the bandana before row 24; fire punch rise slows at the top (speeds 4 → 16 → 8). Skip go (22), surrender (23), bungee (19) exist as weapons – their animations still to find.
- Release post joke (aik, 2026-12-10): troll name "wkThreeNinePreview" (3.9 brings vector mode/zoom – this brings 1995).

# Code part 1 (2026-12-10, late)

- **World texts in Worms 1 font** ✓ (replay): hooks on SetTextboxText (remember bitmap → text + colour) and DrawTextboxLocal 0x542200 (all world text boxes, also via 0x547F00) – mine "?", fuse/teleport countdowns, damage numbers, jetpack fuel; colour 6 = flashing white like Worms 1. `[Worms] Texts=0` = W:A's boxes.
- **Weapon icon on the rope** = a 30 × 30 text box without text (layer 0xD00FF) → hidden (`WeaponIcon=1` shows it). Later idea: Worms 1's own weapon icons (`DATA\MARS\ICONS`).
- **Water=worms1** works technically: terrain sprites skip ProcessSprite and become surfaces (lock needs an unknown EDX argument – first try crashed), so the waves go in while loading: hook on 0x5B2BEB (remap file colours → slots, stdcall pixels, pitch, map, w/4, h) during the layer.spr load only; strip in the file's own indices sorted by brightness. Result: W:A's smooth waves are gone, but only a thin band of crests shows above W:A's water fill – Worms 1 stacks 5 layers over ~37 px. `[Water] W1Top=` moves the strip in the 32-px frame box. Next idea: several Worms 1 layers per W:A wave row.

# Round 6 (2026-12-10, night – aik's test feedback)

- **Water=worms1 rebuilt**: W:A's wave frame (layer.spr) is a ~14 px band (bright top → dark bottom), transparent above and below; the fill is the three DrawRect strips. At low detail W:A draws **one** wave row (layer 0x20000, frame arg = progress 0..0xFFFF, one cycle ≈ 33 game frames). Now: loader packs 5 Worms 1 layers × 8 frames (×4) into the 160 frames; the 3.8.1 sprite-draw stub draws the 4 back layers first (higher up, layer 0x1A0003 = behind worms), the front layer replaces W:A's call; own steady animation phase. Ini: `W1Speed` (Worms 1 frames per W:A cycle, 3), `W1Squash` (% of Worms 1 layer spacing 0/10/19/24/27, 50), `W1Layers` (5), `W1Top`, `W1Flip` (0). Reference: Worms 1 green water in aik's `wrms_001.avi` (~151 s): dark back layer on top, brighter towards the front, bright crest on each layer, ring bubbles. Open: colour mapping (greyish band), maybe bubbles.
- Table: grenade throw/hold `off=0,-3` (stood too deep), minigun/uzi `align` (floated), bungee = row 44 col 6 only, `wdrown*` hidden (Worms 1 water opaque), jetpack flames `wjetflm*` + `airjet*` hidden, `wfist*` (W:A: worm shakes its fist after damage – was mapped to the headband row 3 → bandana pixels) = plain worm.
- Weapon icon on the rope: any square ≤ 32 px text box hidden (it grows in).
- Wind display: windl/windr.img loaded in LoadWeaponPanelImgs 0x53D0E0 → panel object +0x13C/+0x140; drawing site not found yet. Worms 1 look (`wrms_001.avi`): purple bar, yellow→orange gradient from the middle, "WIND" label.
- Later: blue/other team arrows (Worms 1 has red + green only; `arrowdnb` stays W:A).

# Round 7 (2026-12-10, night – aik's test 21.56.56)

- Jetpack: W:A draws `wjetfly*` as an extra next to the red `wjetflmb` worm → hidden (\[object\]).
- Minigun holding = uzi row 38 (firing already used the red uzi rows).
- Graves `off=0,-2` (stood too deep). Custom graves: not mapped yet – log line `unnamed object sprite id …` (new) names their sprite id once aik dies on purpose in a test; else 0.2.0+.
- Worms 1 pointer off for 0.1.0 (`#cursor*`): W:A flips the air strike pointer, target was opposite the arrow.
- Water: back wave rows (layer ≥ 0x1A0000, higher detail) hidden, the 5-layer front stack stands for all; animation phase from one reference row (several rows had different progress → jitter). Open: "zerfasert" look, colour mapping, bubbles; if the camera scrolls the reference row may change (phase pauses briefly).
- Holy hand grenade: not in the WORMS sheet (Worms 1: crate-only weapon) → stays red grenade; source file open.
- Bananas are in the sheet (row 37), blue/green/orange pointer arrows at 258–320 × 545.
- Long replay exports break after ~35 s → always short windows.

# Public cleanup (2026-12-11)

- Only what the Worms 1 look needs stays in wkWormsOne: wkMinimal's display options (water fill variants, flat land, hitbox views, detail limit) were removed from the code, the ini and the comments. Without the Worms 1 files the module now leaves W:A's worms as they are.
- The public repositories were re-initialised with a single commit after one passage in the comments was toned down.

# Getting Worms 1 – research 2026-12-11 (BYO stays)

- **No free legal source found.** Team17 never released Worms 1 as freeware. The 1995 multiplayer demos (wdemo.exe 1995-09-04, wdemo.zip v2 1995-10-24; archive.org "WormsDemo", dosgamesarchive, classicdosgames) carry only "(C) 1995 Team17" in README.TXT, no redistribution terms – sites label it "Shareware"/"Playable demo", which is a category, not a licence. → not "clearly legal", the module does **not** download anything.
- Demo v2 contents (archive.org zip listing): `DATA\MARS\WORMS` (19,338 bytes – full version 20,379, so the sheet differs), `COLTAB1`, `FONT2`, `DATA\WATER` (7,446 = same size as full); **no `CROSS`** (graves) and WRMS.EXE at the root, no `BIN\`. Supporting a user-provided demo would need: grave fallback, a check/second map for the demo sheet.
- **Cheap legal sources**: Steam "Worms" (app 70640, Team17, "Released 30 Oct 1995", Windows only) – 5,99 € normally, **1,19 € in the sale until 2026-12-17**; GOG Worms United 5,99 \$, sales 2,99 \$, seen as low as 0,89 \$ (2024). Unknown: what the Steam package looks like on disk (loose `DATA\MARS` or a CD image/DOSBox wrapper?) – needs one purchase to check.
- BYO improvements (ideas): read Steam `libraryfolders.vdf` + GOG registry keys instead of fixed guesses; Wine/Proton paths; log line that names the cheapest legal source; optional demo support (user brings the files).
- Price alerts: no own tool needed – IsThereAnyDeal waitlist (Steam + GOG) does it; or Steam appdetails API (`store.steampowered.com/api/appdetails?appids=70640&cc=de&filters=price_overview`, no key) for a tiny script.
- **Steam edition checked (aik owns it, 2026-12-11)**: `steamapps\common\Worms\` = DOSBox 0.74 wrapper (`runworms.bat`, `worms.conf`, `worms.cue/.bin`, OGG music); the CD files lie in `WormsCD\` (`DATA\MARS\…`, `BIN\WRMS.EXE`) and an installed copy in `DriveC\WORMS\`. `WORMS`, `CROSS`, `COLTAB1`, `FONT2`, `DATA\WATER` are **byte-identical** to our CD install → the map fits. Fix in 0.1.1-alpha: `buildFromAny()` also tries `WormsCD\` and `DriveC\WORMS\`; Steam libraries from `HKCU\Software\Valve\Steam\SteamPath` + `libraryfolders.vdf`; "not found" log line names the legal sources. Tested by replay with `Worms1Dir=` the Steam root ✓ (found `…\Worms\WormsCD\`). Registry/vdf path only works with a Windows Steam – untested (no Steam in the Wine prefix).
