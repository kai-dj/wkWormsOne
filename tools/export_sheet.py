#!/usr/bin/env python3
"""Worms 1 graphics → worms1.bin for wkWormsOne.

Reads from your own Worms 1 copy (all GSC3-packed, 8 bit, palette DATA/MARS/COLTAB1):
  y   0–783  DATA/MARS/WORMS  worm sheet 320 × 784 (worms, weapons, projectiles, explosions, crates …)
  y 784–809  DATA/MARS/CROSS  gravestones 320 × 26 (8 graves, white on top, on a red tile below)
  y 810–817  our own additions (not from Worms 1): x 0–6 crosshair as Worms 1 draws it in code (white plus,
             see-through centre – redrawn by hand after a screenshot, 2026-12-10)
and writes: 4 bytes "W1S1", u16 width, u16 height, width × height palette indices, 256 × RGB.
Usage: export_sheet.py <Worms 1 folder (with DATA/)> <out.bin>
"""
import struct, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from gsc3 import unpack

W = 320
BG = 128                                  # the sheet's background index
WHITE, DARK = 1, 15                       # palette: 1 = (255,255,255), 15 = (0,0,0)
CROSSHAIR = [".......",           # white plus with a see-through centre (black would become a blue: W:A's
             "...w...",           # palettes have no pure black – slot 0 is transparency)
             "...w...",
             ".ww.ww.",
             "...w...",
             "...w...",
             "......."]

def load(root, name):
    pix, ok = unpack((root / name).read_bytes())
    assert ok, f"checksum of {name} does not match"
    assert len(pix) % W == 0, f"{name}: not {W} wide"
    return pix

root, out = Path(sys.argv[1]), Path(sys.argv[2])
worms = load(root, "DATA/MARS/WORMS")
cross = load(root, "DATA/MARS/CROSS")
extra = bytearray([BG] * (W * 8))
for y, line in enumerate(CROSSHAIR):
    for x, c in enumerate(line):
        if c != ".": extra[y * W + x] = WHITE if c == "w" else DARK
pix = worms + cross + bytes(extra)
pal = (root / "DATA/MARS/COLTAB1").read_bytes()
rgb = b"".join(pal[i * 4 + 1:i * 4 + 4] for i in range(256))
h = len(pix) // W
out.write_bytes(b"W1S1" + struct.pack("<HH", W, h) + pix + rgb)
print(f"{out}: {W} x {h} (worms 0–{len(worms)//W - 1}, graves {len(worms)//W}–{(len(worms)+len(cross))//W - 1}, "
      f"own additions {(len(worms)+len(cross))//W}–{h - 1}), background index {pix[0]}")
