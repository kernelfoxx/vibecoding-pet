"""The speech bubble above the mascot: plain lines of text, or a status card."""

import tkinter as tk
from tkinter import font

import desktop

P = 3                           # size of one "pixel" of the frame
PAD = 14
INK, TEXT, DIM = "#2b2636", "#2b2636", "#85798a"
PAPER, SHADE, TRACK = "#fbf3e4", "#e8d9bf", "#e8d9bf"
STATUS = {"code": "#2f9e8b", "run": "#c98a1b", "read": "#4c74c4", "search": "#7a5cc0", "agents": "#d0588a",
          "think": "#d97757", "ask": "#d64550"}          # anything else is grey


class Bubble:
    def __init__(self, root):
        self.win = tk.Toplevel(root, bg=desktop.CLEAR)
        self.win.withdraw()
        desktop.overlay(self.win)
        self.canvas = tk.Canvas(self.win, bg=desktop.CLEAR, highlightthickness=0)
        self.canvas.pack()
        self.big = font.Font(root, family=desktop.FONT, size=desktop.BIG, weight="bold")
        self.small = font.Font(root, family=desktop.FONT, size=desktop.SMALL)
        self.bold = font.Font(root, family=desktop.FONT, size=desktop.SMALL, weight="bold")
        self.shown = self.at = self.tail = None

    def show(self, content, cx, bottom, area):
        """content: a list of lines, or a dict for card()."""
        if content != self.shown:
            self.canvas.delete("all")
            self.tail = None
            w, h = self.card(**content) if isinstance(content, dict) else self.lines(content)
            self.frame(w, h)
        x = int(max(area[0] + 4, min(cx - self.w // 2, area[2] - self.w - 4)))
        self.point(int(max(8 * P, min(cx - x, self.w - 8 * P))))
        at = f"{self.w}x{self.h}+{x}+{int(max(area[1], bottom - self.h))}"
        if at != self.at:
            self.win.geometry(at)
            self.at = at
        if self.shown is None:
            self.win.deiconify()
        self.shown = content

    def hide(self):
        if self.shown is not None:
            self.win.withdraw()
            self.shown = None

    # --- drawing --------------------------------------------------------------

    def rect(self, x, y, w, h, color, tag="content"):
        self.canvas.create_rectangle(x, y, x + w, y + h, fill=color, width=0, tags=tag)

    def text(self, x, y, text, style, color, anchor="nw", **kw):
        return self.canvas.create_text(x, y, text=text, font=style, fill=color, anchor=anchor, **kw)

    def lines(self, lines):
        y, width = PAD, 0
        for i, line in enumerate(lines):
            item = self.text(PAD, y, line, self.small if i else self.big, DIM if i else TEXT, width=300)
            box = self.canvas.bbox(item)
            width, y = max(width, box[2]), box[3] + 2
        return width + PAD, y + PAD - 2

    def card(self, action, title, model, stats, level, left, progress):
        """stats: [(number, label)], progress: how much of the level is done, 0 to 1."""
        color = STATUS.get(action, "#85798a")
        big, small = self.big.metrics("linespace"), self.small.metrics("linespace")
        chip = self.bold.measure(model) + 16
        columns = [max(self.big.measure(n), self.small.measure(label)) for n, label in stats]
        width = max(18 + self.big.measure(title) + 20 + chip, sum(columns) + 24 * (len(columns) - 1),
                    self.bold.measure(level) + 24 + self.small.measure(left), 210)
        right = PAD + width

        y, high = PAD, max(big, small + 6)              # what it is doing, and the model
        middle = y + high // 2
        self.rect(PAD, middle - 5, 10, 10, color)
        self.rect(PAD + 2, middle - 3, 3, 3, PAPER)
        self.text(PAD + 18, middle, title, self.big, TEXT, "w")
        self.rect(right - chip + 2, middle - small // 2 - 3, chip - 4, small + 6, color)
        self.rect(right - chip, middle - small // 2 - 1, chip, small + 2, color)
        self.text(right - chip // 2, middle, model, self.bold, "#ffffff", "center")
        y += high + 9
        self.rect(PAD, y, width, 2, SHADE)
        y += 10

        x, gap = PAD, (width - sum(columns)) // max(len(columns), 2)
        for (number, label), column in zip(stats, columns):
            self.text(x, y, number, self.big, TEXT)
            self.text(x, y + big - 2, label, self.small, DIM)
            x += column + gap
        y += big + small + 8

        self.text(PAD, y, level, self.bold, TEXT)
        self.text(right, y, left, self.small, DIM, "ne")
        y += small + 4
        cells = width // 12                             # the level bar
        size = (width + 2) / cells
        for i in range(cells):
            a, b = PAD + round(i * size), PAD + round((i + 1) * size) - 2
            self.rect(a, y, b - a, 8, TRACK)
            full = max(0.0, min(progress * cells - i, 1.0))
            if full:
                self.rect(a, y, max(round((b - a) * full), 1), 8, "#d97757")
                self.rect(a, y, max(round((b - a) * full), 1), 2, "#eb9a7c")
        return right + PAD, y + 8 + PAD

    def frame(self, w, h):
        for inset, color in ((0, INK), (P, PAPER)):
            for step in range(3):                       # corners are cut in steps
                a, b = inset + (2 - step) * P, inset + step * P
                self.rect(a, b, w - 2 * a, h - 2 * b, color, "back")
        self.rect(3 * P, h - 2 * P, w - 6 * P, P, SHADE, "back")
        self.canvas.tag_lower("back")
        self.body, self.w, self.h = h, w, h + 3 * P
        self.canvas.config(width=self.w, height=self.h)

    def point(self, x):
        """The tail, right above the mascot even when the bubble is pushed away from the screen edge."""
        if x == self.tail:
            return
        self.tail = x
        self.canvas.delete("tail")
        top = self.body - P
        for i in range(3):
            self.rect(x - (4 - i) * P, top + i * P, (8 - 2 * i) * P, 2 * P, INK, "tail")
        for i in range(3):
            self.rect(x - (3 - i) * P, top - (i == 0) * P + i * P, (6 - 2 * i) * P, P * (2 if i == 0 else 1), PAPER, "tail")
