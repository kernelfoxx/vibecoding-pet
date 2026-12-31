"""Pixel art. draw(scene, frame, ...) returns (x, y, w, h, color) cells on a W x H grid.

Coordinates go in steps of 0.5, so with an even scale every cell is a whole number of pixels.
"""

W, H = 44, 42
FLOOR = H                 # the mascot stands on the bottom edge of the window
X = 14                    # left edge of the body
MID = X + 8

EYE, CREAM, WHITE = "#1d1a26", "#f4ead8", "#ffffff"
GREY, GREY_HI, GREY_LO, INK = "#a9adc1", "#d5d8e6", "#7f8398", "#b3a68e"
TEAL, YELLOW, PINK, BLUE, RED, PURPLE = "#3fb8a3", "#f2c865", "#e5739b", "#5b7fc7", "#d64550", "#7a5cc0"
NIGHT = "#4f5fa8"
SWEAT = "#7cc8f0"
CONFETTI = (YELLOW, TEAL, PINK, BLUE, CREAM, RED, PURPLE)

# "B" body, "S" shade, "L" light, "P" blush: replaced with the chosen palette in draw()
PALETTES = {
    "orange": ("#d97757", "#b4583b", "#eb9a7c", "#ec8f86"),
    "pink": ("#e68aa8", "#c0607f", "#f4b0c5", "#ff9fae"),
    "blue": ("#5f94dc", "#3f6db0", "#8db6ee", "#c79ad8"),
    "green": ("#63b07a", "#43885a", "#90cfa2", "#d8b27a"),
    "purple": ("#9a7bd6", "#7355ab", "#bca4ea", "#e08fc4"),
    "gold": ("#e6b548", "#b9862b", "#f7d684", "#ef9a5f"),
    "ghost": ("#dfe3ee", "#b1b8cc", "#ffffff", "#f3b6c3"),
}
HEART = [".#.#.", "#####", "#####", ".###.", "..#.."]
ZED = ["####", "..#.", ".#..", "####"]
NOTE = [".##", ".#.", ".#.", "##.", "##."]
QUESTION = [".##.", "#..#", "...#", "..#.", ".#..", "....", ".#.."]
TICK = ["......#", ".....##", "#...##.", "##.##..", ".###...", "..#...."]
CROSS = ["#.#", ".#.", "#.#"]


def glyph(x, y, rows, color, k=1.0):
    out = []
    for j, row in enumerate(rows):
        i = 0
        while i < len(row):
            n = i
            while n < len(row) and row[n] == "#":
                n += 1
            if n > i:
                out.append((x + i * k, y + j * k, (n - i) * k, k, color))
            i = max(n, i + 1)
    return out


# --- hats: cx is the middle of the head, top its upper edge, ey the top of the eyes ---

def _santa(cx, top, ey):
    return [(cx - 5, top - 4, 10, 3, RED), (cx - 4, top - 6, 9, 2, RED), (cx - 2, top - 7.5, 8, 1.5, RED),
            (cx + 5, top - 6.5, 2, 3, RED), (cx - 4, top - 5.5, 2, .5, "#ef7780"), (cx - 6.5, top - 1.5, 13, 2.5, CREAM),
            (cx - 6, top + .5, 12, .5, INK), (cx + 5, top - 4, 3, 3, CREAM), (cx + 5, top - 1.5, 3, .5, INK)]


def _cap(cx, top, ey):
    return [(cx - 6, top - 2.5, 12, 3, BLUE), (cx - 5, top - 4, 10, 1.5, BLUE), (cx - 4, top - 3.5, 3, .5, "#8db6ee"),
            (cx + 3, top - .5, 8, 1.5, "#3f5f9e"), (cx - .5, top - 4.5, 1, .5, "#3f5f9e"), (cx - 1.5, top - 2.5, 3, 2, CREAM)]


def _headphones(cx, top, ey):
    return [(cx - 8, top - 1.5, 16, 1.5, "#34303f"), (cx - 7, top - 2, 14, .5, "#5a5468"),
            (cx - 9.5, top - .5, 1.5, 5, "#34303f"), (cx + 8, top - .5, 1.5, 5, "#34303f"),
            (cx - 10.5, top + 2.5, 3.5, 5, TEAL), (cx + 7, top + 2.5, 3.5, 5, TEAL),
            (cx - 10.5, top + 3, .5, 4, "#7fdccb"), (cx + 7.5, top + 3, .5, 4, "#7fdccb")]


def _glasses(cx, top, ey):
    out = [(cx - 8, ey + .5, 16, 1, EYE), (cx - 7, ey, 6, 4, EYE), (cx + 1, ey, 6, 4, EYE)]
    return out + [(cx + d, ey + .5, 1.5, 1, "#6d6a85") for d in (-6, 2)]


def _party(cx, top, ey):
    return [(cx - 4, top - 2, 8, 2.5, PINK), (cx - 3, top - 4, 6, 2, YELLOW), (cx - 2, top - 6, 4, 2, TEAL),
            (cx - 1, top - 7, 2, 1, PINK), (cx - 1.5, top - 9, 3, 2.5, CREAM)]


def _wizard(cx, top, ey):
    return [(cx - 9, top - .5, 18, 1.5, PURPLE), (cx - 5.5, top - 3, 11, 2.5, PURPLE), (cx - 4, top - 5, 8, 2, PURPLE),
            (cx - 2.5, top - 7, 6, 2, PURPLE), (cx, top - 8.5, 5, 1.5, PURPLE), (cx - 5.5, top - 1.5, 11, 1, YELLOW),
            (cx - 2, top - 4.5, 1, 1, YELLOW), (cx + 1.5, top - 6, 1, 1, YELLOW), (cx + 2.5, top - 3, 1, 1, CREAM)]


def _crown(cx, top, ey):
    out = [(cx - 6, top - 2.5, 12, 3, YELLOW), (cx - 6, top, 12, .5, "#c9973a")]
    for x in (-6, -1.5, 3):
        out += [(cx + x, top - 5, 3, 2.5, YELLOW), (cx + x + 1, top - 6, 1, 1, YELLOW)]
    return out + [(cx - .5, top - 2, 1.5, 1.5, RED), (cx - 4.5, top - 1.5, 1, 1, TEAL), (cx + 3.5, top - 1.5, 1, 1, TEAL)]


def _halo(cx, top, ey):
    return [(cx - 5, top - 5, 10, 1, YELLOW), (cx - 6, top - 4, 1.5, 1, YELLOW), (cx + 4.5, top - 4, 1.5, 1, YELLOW),
            (cx - 5, top - 3, 10, 1, "#ffe6a3")]


def _hardhat(cx, top, ey):
    return [(cx - 6, top - 4, 12, 4, YELLOW), (cx - 5, top - 5.5, 10, 1.5, YELLOW), (cx - 3.5, top - 6.5, 7, 1, YELLOW),
            (cx - 1.5, top - 7.5, 3, 6.5, "#ffe6a3"), (cx + 1.5, top - 6.5, .5, 5.5, "#c9973a"),
            (cx - 4.5, top - 4.5, 1, 2, "#ffe6a3"), (cx - 9, top - 1, 18, 1.5, YELLOW), (cx - 9, top + .5, 18, .5, "#c9973a")]


def _nightcap(cx, top, ey):
    return [(cx - 5, top - 4, 10, 3, NIGHT), (cx - 3.5, top - 6, 10, 2, NIGHT), (cx - 1, top - 7, 7, 1, NIGHT),
            (cx + 5.5, top - 5.5, 3, 2.5, NIGHT), (cx + 7, top - 3.5, 2.5, 4, NIGHT), (cx + 6.5, top + .5, 3.5, 3, YELLOW),
            (cx + 6.5, top + 3, 3.5, .5, "#c9973a"), (cx - 3, top - 3.5, 1, 1, YELLOW), (cx + 1, top - 5.5, 1, 1, YELLOW),
            (cx + 2.5, top - 3, 1, 1, YELLOW), (cx - 6.5, top - 1.5, 13, 2.5, CREAM), (cx - 6, top + .5, 12, .5, INK)]


def _sweat(cx, top, i):
    """Drops fly off both sides of the head."""
    out = []
    for n, side in enumerate((-1, 1, -1, 1)):
        t = (i + n * 7) % 28
        if t < 14:
            x = cx + side * (10 + t / 3) - .5
            y = top + 1 + n - t * (12 - t) / 9
            out += [(x + .5, y - 1, .5, 1, SWEAT), (x, y, 1.5, 1.5, SWEAT), (x, y, .5, .5, WHITE)]
    return out


# name -> (level that unlocks it, painter)
HATS = {"santa": (1, _santa), "cap": (1, _cap), "headphones": (2, _headphones), "glasses": (3, _glasses),
        "party": (4, _party), "wizard": (6, _wizard), "crown": (9, _crown), "halo": (13, _halo)}
AWARDS = {"nightcap": _nightcap, "hardhat": _hardhat}       # earned by doing something, not by level
PAINTERS = {**{name: paint for name, (_, paint) in HATS.items()}, **AWARDS}


# --- the mascot itself ---

def crab(lift=0, leg=5, squash=0, eyes="open", look=(0, 0), left=0, right=0, arms=True,
         legs=(0, 0, 0, 0), blush=False, mouth=None, dx=0):
    """lift: height above the floor. left/right: how high the arms are raised. squash: flatter and wider."""
    w, h = 16 + squash, 13 - squash
    x, top = X + dx - squash / 2, FLOOR - lift - leg - (13 - squash)
    out = []
    for i, at in enumerate((1, 4, w - 6, w - 3)):
        n = leg - legs[i]
        if n > 0:
            out += [(x + at, top + h - .5, 2, n + .5, "S"), (x + at, top + h - .5, .5, n, "B")]
    if arms:
        for ax, up in ((x - 3, left), (x + w, right)):
            out += [(ax, top + 6 - up, 3, 3, "B"), (ax, top + 6 - up, 3, .5, "L"), (ax, top + 8.5 - up, 3, .5, "S")]
    out += [(x, top + .5, w, h - 1, "B"), (x + .5, top, w - 1, h, "B"),
            (x + 1, top + .5, w - 2, .5, "L"), (x + .5, top + 1, .5, h - 4, "L"),
            (x + w - 1, top + 1, 1, h - 2, "S"), (x + .5, top + h - 1.5, w - 1, 1.5, "S")]
    lx, ly = look
    ey = top + 3 + ly - squash / 4
    for ex in (x + 3 + lx, x + w - 5 + lx):
        if eyes == "open":
            out += [(ex, ey, 2, 4, EYE), (ex + .5, ey + .5, 1, 1, WHITE)]
        elif eyes == "wide":
            out += [(ex - .5, ey - .5, 3, 5, EYE), (ex, ey, 1.5, 1.5, WHITE), (ex + 1.5, ey + 3, .5, .5, WHITE)]
        elif eyes == "down":
            out += [(ex, ey + 1.5, 2, 3, EYE), (ex + .5, ey + 3, 1, .5, WHITE)]
        elif eyes == "happy":
            out += [(ex, ey + 1.5, 2, .5, EYE), (ex - .5, ey + 2, 1, 1, EYE), (ex + 1.5, ey + 2, 1, 1, EYE)]
        elif eyes == "dizzy":
            out += glyph(ex - .5, ey + .5, CROSS, EYE)
        elif eyes:
            out += [(ex - .5, ey + 2.5, 3, .5, EYE), (ex, ey + 3, 2, .5, EYE)]
    if blush:
        out += [(x + 1.5, ey + 4.5, 2.5, 1, "P"), (x + w - 4.5, ey + 4.5, 2.5, 1, "P")]
    cx = x + w / 2
    if mouth == "smile":
        out += [(cx - 1.5 + lx, ey + 3.5, .5, .5, EYE), (cx - 1 + lx, ey + 4, 2, .5, EYE), (cx + 1 + lx, ey + 3.5, .5, .5, EYE)]
    elif mouth == "o":
        out.append((cx - 1 + lx, ey + 3.5, 2, 2, EYE))
    return out + [("hat", cx, top, ey)]


def mini(x, hop, color, shade):
    y = FLOOR - 6 - hop
    return [(x, y, 6, 4, color), (x, y + 3.5, 6, .5, shade), (x - 1, y + 1.5, 1, 1, color), (x + 6, y + 1.5, 1, 1, color),
            (x + 1.5, y + 1, .5, 1.5, EYE), (x + 4, y + 1, .5, 1.5, EYE),
            (x + .5, y + 4, 1, 2, shade), (x + 4.5, y + 4, 1, 2, shade)]


def blink(i, eyes="open"):
    return "shut" if i % 47 in (30, 31) or i % 141 == 34 else eyes


def bob(i, slow=8):
    return .5 * (i // slow % 2)


def _laptop(i):
    a = i % 4 < 2
    return [(X - .5, FLOOR - 9.5, 17, 9, GREY), (X - .5, FLOOR - 9.5, 17, .5, GREY_HI), (X - .5, FLOOR - 2, 17, 1, GREY_LO),
            (X + 7, FLOOR - 6.5, 2, 2, "B"), (X + 7, FLOOR - 6.5, 2, .5, "L"), (X - 3, FLOOR - 1, 22, 1, GREY_HI),
            (X - 4, FLOOR - 4.5 - a, 4, 3, "B"), (X - 4, FLOOR - 4.5 - a, 4, .5, "L"),
            (X + 16, FLOOR - 5.5 + a, 4, 3, "B"), (X + 16, FLOOR - 5.5 + a, 4, .5, "L")]


# --- scenes: (frame, look) -> cells ---

def code(i, look):
    out = crab(leg=5.5 + bob(i, 5), eyes=blink(i, "down"), look=(.5 * (i // 12 % 3 - 1), 0), arms=False)
    for n, (color, w) in enumerate(((TEAL, 5), (PINK, 3), (YELLOW, 4), (BLUE, 3))):     # bits of code fly up
        step = (i + n * 7) % 28
        if step < 24:
            out.append(((2, 35, 6, 38)[n] + (step // 6 % 2) * .5, 32 - step, w, 1, color))
    return out + _laptop(i)


def run(i, look):
    out = [(4, 3, 36, 13, "#23202e"), (4, 3, 36, 2, "#4a4560"), (5, 3.5, 1, 1, RED), (7, 3.5, 1, 1, YELLOW), (9, 3.5, 1, 1, TEAL)]
    for row in range(4):                                    # a terminal with scrolling output
        n = row + i // 5
        w = (14, 22, 9, 26, 17)[n % 5]
        if row == 3:
            w = min(w, i % 5 * 6)
        out += [(6, 6.5 + row * 2.5, 1.5, 1, YELLOW), (9, 6.5 + row * 2.5, w, 1, (TEAL, GREY, TEAL, GREY_LO, CREAM)[n % 5])]
    return out + crab(leg=4.5 + bob(i, 5), eyes=blink(i, "down"), arms=False) + _laptop(i)


def read(i, look):
    lx = (-1, -.5, 0, .5, 1, 1)[i // 5 % 6]
    out = crab(leg=6 + bob(i), eyes=blink(i, "down"), look=(lx, 0), arms=False)
    top = FLOOR - 10
    out += [(X - 2, top + 1, 20, 9, BLUE), (X - 1, top, 18, 9, CREAM), (X + 7.5, top, 1, 9, INK), (X - 1, top + 8.5, 18, .5, INK)]
    for r in range(4):
        out += [(X + 1, top + 1.5 + r * 1.75 // .5 * .5, 5, .5, INK), (X + 10, top + 1.5 + r * 1.75 // .5 * .5, 5, .5, INK)]
    if i % 40 < 6:            # turning a page
        out += [(X + 14 - i % 40 * 2.5, top - 1.5, 3, 10, WHITE), (X + 14 - i % 40 * 2.5, top + 8, 3, .5, INK)]
    for x in (X - 4, X + 17):
        out += [(x, top + 4, 3, 3, "B"), (x, top + 4, 3, .5, "L")]
    return out


def search(i, look):
    lx = (-1.5, -1, 0, 1, 1.5, 1, 0, -1)[i // 5 % 8]
    out = crab(leg=5 - bob(i), eyes=blink(i, "wide"), look=(lx / 2, 0), left=0, arms=False)
    x, y = MID - 5 + lx * 5, FLOOR - 17                     # a magnifying glass sweeps around
    ring = [(x + 1, y - 1, 8, 1), (x + 1, y + 8, 8, 1), (x, y, 1, 8), (x + 9, y, 1, 8)]
    out += [(*r, YELLOW) for r in ring] + [(x + 2, y + 1, 2, 1, WHITE), (x + 2, y + 2, 1, 1, WHITE)]
    out += [(x + 9, y + 8, 2, 2, "#8a5a3c"), (x + 10.5, y + 9.5, 2, 2, "#8a5a3c"), (x + 12, y + 11, 3, 3, "B")]
    return out + [(X - 3, FLOOR - 11, 3, 3, "B"), (X - 3, FLOOR - 11, 3, .5, "L")]


def agents(i, look):
    up = 2 + (i // 4 % 2) * 2
    out = crab(leg=5 - bob(i), eyes=blink(i, "happy" if i % 60 > 45 else "open"), left=up, right=6 - up, mouth="smile")
    for n, (x, c, s) in enumerate(((1, "#5f94dc", "#3f6db0"), (8, "#63b07a", "#43885a"), (31, "#9a7bd6", "#7355ab"), (37.5, "#e68aa8", "#c0607f"))):
        out += mini(x, (0, 1, 2, 1)[(i // 2 + n) % 4], c, s)
    return out


def think(i, look):
    out = crab(leg=4.5 + bob(i, 10), eyes=blink(i), look=(1, -.5), right=3)
    y = 3 + bob(i, 6)
    out += [(MID - 3, y, 22, 8, CREAM), (MID - 4, y + 1, 24, 6, CREAM), (MID - 3, y + 7.5, 22, .5, INK),
            (MID + 6, y + 9, 3, 2, CREAM), (MID + 5, y + 11.5, 1.5, 1.5, CREAM)]
    for n in range(3):
        hop = max(0, 2 - abs(i // 2 % 8 - n * 2 - 1))
        out.append((MID + 1 + n * 6, y + 3.5 - hop / 2, 3, 2.5, "B" if hop else INK))
    return out


def wait(i, look):
    return crab(leg=5 - bob(i, 9), eyes=blink(i), look=look, mouth="smile" if i % 200 > 150 else None)


def _wave(i, eyes, look, mouth):
    up = (4, 5, 6, 6, 5, 4)[i // 2 % 6]
    out = crab(leg=5 - bob(i, 6), eyes=blink(i, eyes), look=look, mouth=mouth)
    top = FLOOR - 18
    return out + [(X + 18 + i // 3 % 2, top + 6 - up, 3, up + 2, "B"), (X + 18 + i // 3 % 2, top + 6 - up, 3, .5, "L")]


def ask(i, look):
    y = 6 - (0, .5, 1, 1.5, 1, .5)[i // 2 % 6]
    return _wave(i, "wide", look, "o") + glyph(MID - 15, y, QUESTION, EYE, 1.5) + glyph(MID - 15.5, y - .5, QUESTION, YELLOW, 1.5)


def _confetti(i):
    out = []
    for n in range(18):
        t = (i * 1.5 + n * 11) % 48
        x = (n * 17) % 42 + (0, .5, 1, .5)[(i // 2 + n) % 4]
        out.append((x, t - 4, 1 + (i // 2 + n) % 2, 2 - (i // 2 + n) % 2, CONFETTI[n % 7]))
    return out


def done(i, look):
    t = i % 14
    lift = (0, 0, 3, 5, 6.5, 7.5, 8, 7.5, 6.5, 5, 3, 0, 0, 0)[t]
    squash = 2 if t in (0, 1, 12) else 1 if t in (11, 13) else 0
    return _confetti(i) + crab(lift=lift, squash=squash, leg=5 if lift else 4, eyes="happy", blush=True, mouth="smile",
                               left=6 if lift else 1, right=6 if lift else 1)


def failed(i, look):
    """"Done", but the tests are failing: it has its back to you, slowly turns around and stares."""
    turn = min(max((i - 10) / 36, 0), 1)
    turn = turn * turn * (3 - 2 * turn)                     # slow start, slow stop
    out = crab(leg=5, eyes=None, legs=(i // 6 % 2, 0, 0, 1 - i // 6 % 2) if 0 < turn < 1 else (0,) * 4)
    top = FLOOR - 18
    closed = i > 60 and i % 70 < 5                          # one slow blink now and then
    face = [(3, 5.5, 3, .5, EYE), (11, 5.5, 3, .5, EYE)] if closed else []
    for ex in () if closed else (3, 11):                    # heavy eyelids
        face += [(ex - .5, 4, 3, 1, "S"), (ex - .5, 5, 3, .5, EYE), (ex, 5.5, 2, 2, EYE), (ex + .5, 5.5, 1, .5, WHITE)]
    face.append((6, 9, 4, .5, EYE))
    for x, y, w, h, color in face:                          # the face comes from behind the right edge
        a = x + 14 * (1 - turn)
        b = min(a + w, 15.5)
        if b > a:
            out.append((X + a, top + y, b - a, h, color))
    return out


def _box(x, y):
    return [(x, y, 9, 6, "#c99a66"), (x, y, 9, .5, "#e0b98a"), (x + 8.5, y + .5, .5, 5.5, "#a67a4a"), (x, y + 5.5, 9, .5, "#a67a4a"),
            (x + 3.5, y, 2, 2.5, CREAM), (x + 1, y + 3.5, 2, 1, "#a67a4a")]


def commit(i, look):
    """git commit: one more box on the pile."""
    i %= 44
    t = min(max((i - 10) / 9, 0), 1)                        # the box is in the air
    landed = i - 19
    x, y = MID - 4.5 + t * 16.5, FLOOR - 9.5 - t * 2.5 - 56 * t * (1 - t)
    out = crab(leg=5 - (i // 4 % 2 * .5 if landed > 2 else 0), eyes="happy" if landed > 2 else "down" if i < 10 else "open",
               look=(0, 0) if i < 10 else (1.5, -.5 if t < 1 else .5), arms=i >= 10, left=4 if i >= 10 else 0,
               right=6 if 10 <= i < 16 else 4, blush=landed > 2, mouth="smile" if i >= 10 else None)
    out += _box(33.5, FLOOR - 6) + _box(x, y)
    if i < 10:
        out += [(cx, y + 2, 3, 3, "B") for cx in (x - 2, x + 8)] + [(cx, y + 2, 3, .5, "L") for cx in (x - 2, x + 8)]
    if 0 <= landed < 5:                                     # dust
        out += [(33 - landed, FLOOR - 7, 1.5, 1, GREY_HI), (42 + landed / 3, FLOOR - 7, 1.5, 1, GREY_HI)]
    if landed > 2:
        up = FLOOR - 21 - min(landed - 2, 4) * .5
        out += glyph(34.5, up, TICK, "#63c07a")
    return out


def push(i, look):
    """git push: a rocket takes off."""
    i %= 60
    up = max(i - 9, 0) ** 2 / 14
    shake = i // 2 % 2 * .5 if i < 14 else 0
    x, y = 34 + shake, FLOOR - 14 - up                      # its nose
    out = []
    for n in range(8):                                      # smoke spreads over the floor and thins out
        t = i - 6 - n * 1.5
        if 0 < t < 24:
            size = min(1.5 + t / 5, 4) if t < 16 else 4 - (t - 16) / 2.5
            out.append((37 + (n % 4 - 1.5) * (1 + t / 7) - size / 2, FLOOR - size - n % 3, size, size, (GREY_HI, CREAM, GREY)[n % 3]))
    if i > 5:
        f = 3 + i // 2 % 2 * 1.5
        out += [(x + 1.5, y + 12, 3, f, YELLOW), (x + 2, y + 12, 2, f + 1.5, "#ef8a3c"), (x + 2.5, y + 12, 1, f - 1, WHITE)]
    out += [(x + 2.5, y, 1, 1, RED), (x + 1.5, y + 1, 3, 1.5, RED), (x + 1, y + 2.5, 4, 9, CREAM), (x + 4, y + 2.5, 1, 9, INK),
            (x + 1.5, y + 4.5, 3, 3, GREY_LO), (x + 2, y + 5, 2, 2, BLUE), (x + 2, y + 5, .5, .5, WHITE),
            (x - .5, y + 9, 1.5, 3, RED), (x + 5, y + 9, 1.5, 3, RED), (x + 1.5, y + 11.5, 3, 1, GREY_LO)]
    gone = i > 32
    arm = (4, 5, 6, 5)[i // 2 % 4] if i > 14 else 0
    return out + crab(leg=5 - (i // 3 % 2 * .5 if i > 14 else 0), eyes="happy" if gone else "wide" if i < 14 else "open", look=(1.5, 0 if i < 14 else -1),
                      left=arm, right=arm, blush=gone, mouth="o" if i < 14 else "smile")


def _walk(i, side):
    a = i // 3 % 2
    return crab(lift=0, leg=5.5 if i % 3 == 1 else 5, eyes=blink(i), look=(1.5 * side, 0), dx=0,
                legs=(a, 1 - a, a, 1 - a), left=a, right=1 - a)


def walk(i, look):
    return _walk(i, 1)


def walk_left(i, look):
    return _walk(i, -1)


def sleep(i, look):
    breath = (0, 0, .5, .5, 1, 1, .5, .5)[i // 4 % 8]
    out = crab(leg=0, squash=2 - breath, eyes="shut", blush=True)
    for n in range(3):
        t = (i + n * 14) % 42
        if t < 36:
            out += glyph(MID + 8 + t // 6 + (t // 4 % 2) * .5, 26 - t // 2, ZED, (CREAM, BLUE, CREAM)[n], (.5, 1, 1)[min(t // 12, 2)])
    return out


def yawn(i, look):
    big = 6 < i % 30 < 22
    return crab(leg=4 if not big else 5, eyes="shut" if big else "down", left=5 if big else 0, right=5 if big else 0,
                mouth="o" if big else None, blush=True)


def held(i, look):
    a = i // 2 % 4
    return crab(lift=1, eyes="wide", look=(0, 0), mouth="o", left=5 + a % 2, right=5 + (a + 1) % 2,
                legs=((0, 1, 2, 1)[a], (2, 1, 0, 1)[a], (0, 1, 2, 1)[a], (2, 1, 0, 1)[a]))


def fly(i, look):
    return crab(eyes="wide", mouth="o", left=6, right=6, legs=(2, 0, 0, 2) if i % 4 < 2 else (0, 2, 2, 0))


def jump(i, look):
    return crab(eyes="happy", mouth="smile", left=5, right=5, legs=(2, 1, 1, 2))


def land(i, look):
    return crab(leg=2 + min(i, 3), squash=max(4 - i * 1.0, 0), eyes="shut", left=1, right=1)


def dizzy(i, look):
    out = crab(leg=3, squash=1, eyes="dizzy", mouth="o", dx=(0, .5, 0, -.5)[i // 3 % 4])
    top = FLOOR - 21
    for n in range(3):
        t = (i + n * 8) % 24
        x = MID - .5 + (t - 6 if t < 12 else 18 - t) * 1.5
        out.append((x, top + (1 if t < 12 else -1), 1.5, 1.5, YELLOW))
    return out


def love(i, look):
    out = crab(eyes="happy", leg=4.5 + bob(i, 3), left=2, right=2, blush=True, mouth="smile", dx=(0, .5, 0, -.5)[i // 3 % 4])
    for n, x in enumerate((MID - 12, MID + 7, MID - 3)):
        t = (i + n * 8) % 24
        out += glyph(x + (t // 4 % 2) * .5, 18 - t, HEART, (PINK, RED, PINK)[n], (1, 1.5, 1)[n])
    return out


def dance(i, look):
    b = i // 4 % 4
    out = crab(leg=5 - (i // 2 % 2), dx=(-1.5, 0, 1.5, 0)[b], eyes="happy", mouth="smile", blush=True,
               left=(6, 3, 0, 3)[b], right=(0, 3, 6, 3)[b], legs=((1, 0, 0, 0), (0,) * 4, (0, 0, 0, 1), (0,) * 4)[b])
    for n, x in enumerate((3, 37)):
        t = (i + n * 14) % 28
        out += glyph(x + (t // 4 % 2), 26 - t, NOTE, (TEAL, YELLOW)[n], 1.5)
    return out


def coffee(i, look):
    sip = i % 44 > 26
    out = crab(leg=5 - bob(i, 9), eyes="happy" if sip else blink(i), arms=False, blush=sip)
    y = FLOOR - (12.5 if sip else 9)
    x = MID - 3
    if not sip:
        for n in range(2):                                  # steam
            t = (i + n * 6) % 12
            out.append((x + 1.5 + n * 2 + t // 3 % 2 * .5, y - 1 - t / 4 // .5 * .5, .5, 1.5, WHITE))
    out += [(x, y, 6, 5.5, CREAM), (x, y, 6, 1, "#7a4a30"), (x + 6, y + 1, 1.5, .5, CREAM), (x + 7, y + 1, .5, 3, CREAM),
            (x + 6, y + 3.5, 1.5, .5, CREAM), (x, y + 5, 6, .5, INK), (x + 2, y + 2, 2, 2, "B")]
    return out + [(x - 3, y + 2, 3, 3, "B"), (x - 3, y + 2, 3, .5, "L"), (x + 7.5, y + 2, 3, 3, "B"), (x + 7.5, y + 2, 3, .5, "L")]


def ball(i, look):
    t = i % 16
    y = 20 - (t * (16 - t)) / 64 * 14 // .5 * .5
    side = 1 if i // 16 % 2 else -1
    x = MID - 2.5 + side * (t - 8) * 1.0
    kick = t < 3 or t > 13
    left = 5 if (kick and (side == 1) == (t < 8)) else 1
    right = 5 if (kick and (side == 1) != (t < 8)) else 1
    out = crab(leg=5 - (t in (0, 15)), eyes="open", look=(max(-1.5, min(1.5, (x - MID + 2.5) // 4 * .5)), -1), left=left, right=right, mouth="smile")
    return out + [(x + 1, y, 3, 5, RED), (x, y + 1, 5, 3, RED), (x + 1, y + 1, 1, 1, WHITE), (x, y + 2, 5, .5, CREAM)]


SCENES = {f.__name__: f for f in (code, run, read, search, agents, think, wait, ask, done, failed, commit, push, walk, walk_left, sleep, yawn,
                                  held, fly, jump, land, dizzy, love, dance, coffee, ball)}


def draw(scene, frame, look=(0, 0), color="orange", hat=None, sweat=False):
    palette = dict(zip("BSLP", PALETTES[color]))
    cells = []
    for cell in SCENES[scene](frame, look):
        if cell[0] == "hat":
            if hat in PAINTERS:
                cells += PAINTERS[hat](*cell[1:])
            if sweat:
                cells += _sweat(cell[1], cell[2], frame)
        else:
            cells.append(cell)
    out = []
    for x, y, w, h, c in cells:                         # snap to half cells, clip to the grid
        x2, y2 = min(round((x + w) * 2) / 2, W), min(round((y + h) * 2) / 2, H)
        x, y = max(round(x * 2) / 2, 0), max(round(y * 2) / 2, 0)
        if x2 > x and y2 > y:
            out.append((x, y, x2 - x, y2 - y, palette.get(c, c)))
    return out
