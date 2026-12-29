"""Pixel art. draw(scene, frame) returns a list of (x, y, w, h, color) on a W x H grid."""

W, H = 38, 34
FLOOR = H                 # the mascot stands on the bottom edge of the window

BODY, SHADE, EYE = "#d97757", "#b85c3e", "#1d1a26"
LAPTOP, LAPTOP_HI = "#a9adc1", "#d5d8e6"
CREAM, INK, TEAL, YELLOW, PINK, BLUE = "#f4ead8", "#b3a68e", "#3fb8a3", "#f2c865", "#e5739b", "#5b7fc7"

X = 11                    # left edge of the body
HEART = [".#.#.", "#####", "#####", ".###.", "..#.."]
ZED = ["####", "..#.", ".#..", "####"]


def glyph(x, y, rows, color):
    out = []
    for j, row in enumerate(rows):
        i = 0
        while i < len(row):
            n = i
            while n < len(row) and row[n] == "#":
                n += 1
            if n > i:
                out.append((x + i, y + j, n - i, 1, color))
            i = max(n, i + 1)
    return out


def body(lift=0, eyes="open", look=0, left=0, right=0, arms=True, legs=(0, 0, 0, 0), leg=5):
    """lift: height above the floor. left/right: how high the arms are raised."""
    top = FLOOR - lift - leg - 13
    out = [(X, top, 16, 13, BODY), (X, top + 12, 16, 1, SHADE)]
    for i, x in enumerate((1, 4, 10, 13)):
        if leg - legs[i] > 0:
            out.append((X + x, top + 13, 2, leg - legs[i], SHADE))
    if arms:
        out += [(X - 3, top + 6 - left, 3, 3, BODY), (X + 16, top + 6 - right, 3, 3, BODY)]
    for x in (X + 3 + look, X + 11 + look):
        if eyes == "open":
            out.append((x, top + 3, 2, 4, EYE))
        elif eyes == "down":
            out.append((x, top + 5, 2, 3, EYE))
        elif eyes == "happy":
            out += [(x, top + 4, 2, 1, EYE), (x - 1, top + 5, 1, 1, EYE), (x + 2, top + 5, 1, 1, EYE)]
        else:
            out.append((x - 1, top + 6, 4, 1, EYE))
    return out


def blink(i, eyes="open"):
    return "shut" if i % 32 == 20 else eyes


def code(i):
    out = body(leg=5 + i // 4 % 2, eyes=blink(i, "down"), arms=False)
    for n, (color, w) in enumerate(((TEAL, 5), (PINK, 3), (YELLOW, 4))):   # bits of code fly up
        step = (i + n * 6) % 18
        if step < 14:
            out.append((X + (-4, 17, 6)[n], 16 - step, w, 1, color))
    out += [(X, FLOOR - 9, 16, 8, LAPTOP), (X, FLOOR - 9, 16, 1, LAPTOP_HI), (X + 7, FLOOR - 6, 2, 2, BODY)]
    out.append((X - 2, FLOOR - 1, 20, 1, LAPTOP_HI))
    a = i % 2
    return out + [(X - 4, FLOOR - 4 - a, 4, 3, BODY), (X + 16, FLOOR - 5 + a, 4, 3, BODY)]


def read(i):
    look = (-1, -1, 0, 0, 1, 1)[i // 3 % 6]
    out = body(leg=6, eyes=blink(i, "down"), look=look, arms=False)
    top = FLOOR - 10
    out += [(X - 2, top + 1, 20, 9, BLUE), (X - 1, top, 18, 9, CREAM), (X + 8, top, 1, 9, INK)]
    for r in range(3):
        out += [(X + 1, top + 2 + r * 2, 5, 1, INK), (X + 10, top + 2 + r * 2, 5, 1, INK)]
    if i % 24 < 3:            # turning a page
        out.append((X + 13 - i % 24 * 4, top - 2, 4, 10, "#ffffff"))
    return out + [(X - 4, top + 4, 3, 3, BODY), (X + 17, top + 4, 3, 3, BODY)]


def think(i):
    out = body(leg=4 + i // 10 % 2, eyes=blink(i), look=1, right=3)
    out += [(X + 3, 2, 18, 7, CREAM), (X + 2, 3, 20, 5, CREAM), (X + 14, 9, 3, 1, CREAM), (X + 15, 10, 1, 1, CREAM)]
    for n in range(3):
        out.append((X + 5 + n * 5, 5 - (i // 2 % 4 == n), 3, 2, BODY if i // 3 % 5 > n else INK))
    return out


def wait(i):
    look = (0, 0, 0, -1, -1, 0, 1, 1)[i // 8 % 8]
    return body(eyes=blink(i), look=look, leg=5 - (i // 6 % 2))


def wave(i, eyes="open"):
    up = (4, 5, 6, 5)[i % 4]
    out = body(eyes=blink(i, eyes), leg=5)
    top = FLOOR - 18
    return out + [(X + 18 + i // 2 % 2, top + 6 - up, 3, up + 1, BODY)]


def ask(i):
    out = wave(i)
    y = 3 - (i // 3 % 2)
    return out + glyph(X + 6, y, [".##.", "#..#", "..#.", ".#..", "....", ".#.."], YELLOW)


def done(i):
    lift = (0, 3, 6, 7, 6, 3, 0, 0)[i % 8]
    out = body(lift=lift, eyes="happy", left=6 if lift else 1, right=6 if lift else 1, leg=5 if lift else 4)
    for n, color in enumerate((YELLOW, TEAL, PINK, CREAM, YELLOW, PINK)):    # confetti
        out.append(((3, 8, 14, 22, 29, 34)[n], (i * 2 + n * 7) % 30, 1, 1 + n % 2, color))
    return out


def walk(i):
    a = i % 4 < 2
    return body(eyes=blink(i), look=2, legs=(a, not a, a, not a), left=int(a), right=int(not a))


def walk_left(i):
    a = i % 4 < 2
    return body(eyes=blink(i), look=-2, legs=(a, not a, a, not a), left=int(a), right=int(not a))


def sleep(i):
    out = body(leg=i // 10 % 2, eyes="shut")
    step = i // 3 % 8
    return out + glyph(X + 16 + step // 2 % 2, 14 - step, ZED, CREAM if i // 12 % 2 else BLUE)


def held(i):
    a = i % 4 < 2
    return body(lift=2, eyes="open", left=5, right=5, legs=(a, not a, not a, a))


def love(i):
    out = body(eyes="happy", leg=4 + i // 2 % 2, left=2, right=2)
    y = 8 - i % 10
    return out + glyph(X + 2, y + 3, HEART, PINK) + glyph(X + 11, y, HEART, PINK)


SCENES = {f.__name__: f for f in (code, read, think, wait, wave, ask, done, walk, walk_left, sleep, held, love)}


def draw(scene, frame):
    out = []
    for x, y, w, h, color in SCENES[scene](frame):      # clip to the grid
        x2, y2 = min(x + w, W), min(y + h, H)
        x, y = max(x, 0), max(y, 0)
        if x2 > x and y2 > y:
            out.append((x, y, x2 - x, y2 - y, color))
    return out
