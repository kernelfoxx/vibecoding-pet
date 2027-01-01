"""Draws every animation from sprites.py into docs/sprites.png for the website: python docs/export_sprites.py"""

import json
import struct
import sys
import zlib
from pathlib import Path

DOCS = Path(__file__).resolve().parent
sys.path.insert(0, str(DOCS.parent))
import sprites  # noqa: E402

W, H, COLUMNS = sprites.W * 2, sprites.H * 2, 16          # two pixels per cell, because cells go in halves
LENGTH = {"commit": 44, "push": 60, "failed": 140, "land": 5, "yawn": 30, "dizzy": 48, "love": 48, "ball": 32, "done": 96}
LOOKS = [(x / 2, y / 2) for y in range(-2, 3) for x in range(-3, 4)]

palette, tiles, index = [None], [], {}


def tile(cells):
    pixels = bytearray(W * H)
    for x, y, w, h, color in cells:
        if color not in palette:
            palette.append(color)
        for row in range(int(y * 2), int((y + h) * 2)):
            start = row * W + int(x * 2)
            pixels[start:start + int(w * 2)] = bytes([palette.index(color)]) * int(w * 2)
    key = bytes(pixels)
    if key not in index:
        index[key] = len(tiles)
        tiles.append(key)
    return index[key]


def frame(scene, i, look=(0, 0), sweat=False):
    """[tile, and where a hat goes: middle of the head, its top, top of the eyes]"""
    anchor = next(c for c in sprites.SCENES[scene](i, look) if c[0] == "hat")
    return [tile(sprites.draw(scene, i, look, sweat=sweat)), *(round(v * 2) for v in anchor[1:])]


scenes = {name: [frame(name, i) for i in range(LENGTH.get(name, 84))] for name in sprites.SCENES if name != "wait"}
scenes["tired"] = [frame("code", i, sweat=True) for i in range(84)]
# standing still is the only scene with eyes on the mouse: every look, open and shut
scenes["wait"] = [frame("wait", i, look) for look in LOOKS for i in (0, 30)]

hats = {}
for name, paint in sprites.PAINTERS.items():
    cells = [(x, y, w, h, c) for x, y, w, h, c in paint(22, 20, 23)]
    hats[name] = tile([(round(x * 2) / 2, round(y * 2) / 2, round((x + w) * 2) / 2 - round(x * 2) / 2,
                        round((y + h) * 2) / 2 - round(y * 2) / 2, c) for x, y, w, h, c in cells])

rows = -(-len(tiles) // COLUMNS)
tiles += [bytes(W * H)] * (rows * COLUMNS - len(tiles))
raw = bytearray()
for r in range(rows):
    for y in range(H):
        raw += b"\0" + b"".join(t[y * W:(y + 1) * W] for t in tiles[r * COLUMNS:(r + 1) * COLUMNS])


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


colors = b"\0\0\0" + b"".join(bytes.fromhex(c[1:]) for c in palette[1:])
(DOCS / "sprites.png").write_bytes(
    b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W * COLUMNS, H * rows, 8, 3, 0, 0, 0))
    + chunk(b"PLTE", colors) + chunk(b"tRNS", b"\0") + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))
levels = {name: level for name, (level, _) in sprites.HATS.items()}
data = {"w": W, "h": H, "columns": COLUMNS, "scenes": scenes, "hats": hats, "levels": levels, "palettes": sprites.PALETTES}
(DOCS / "sprites.js").write_text("// made by export_sprites.py\nwindow.SPRITES = " + json.dumps(data, separators=(",", ":")) + ";\n", encoding="utf-8")
print(len(index), "tiles,", len(palette), "colors,", f"{W * COLUMNS}x{H * rows}")
