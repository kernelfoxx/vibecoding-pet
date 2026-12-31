"""A pixel mascot that lives on your desktop and reacts to Claude Code.

python pet.py          run
python pet.py --demo   cycle through every animation without looking at Claude Code
"""

import argparse
import json
import math
import random
import sys
import threading
import time
import tkinter as tk
from datetime import date, datetime

import desktop
import progress
import sprites
from bubble import Bubble
from texts import NAMES, TEXTS
from watcher import Watcher

CONFIG = desktop.DATA / "config.json"
SIZES = {"small": 2, "medium": 4, "large": 6}
FRAME = 0.075                   # seconds per animation frame
CALL_FOR = 60                   # how long to keep jumping when Claude is done
GRAVITY = 3200                  # px/s^2
MAX_THROW = 2600                # px/s
HARD_LANDING = 1900             # px/s, faster than this makes it dizzy
WALK = 22                       # grid cells per second
STARE = 3.6                     # seconds of silent staring at failed tests before it says why
SWEAT_AFTER = 30 * 60           # Claude has been working this long without a break
COFFEE_AFTER = 60 * 60
COFFEE_EVERY = 20 * 60
SHOWS = {"commit": 3.2, "push": 4.4}     # seconds, scenes that play once and to the end
MANY_EDITS = 100                # in a day: earns a hard hat
WORK = {"code", "run", "read", "search", "agents", "think"}
PLAY = {"dance": 6, "coffee": 9, "ball": 7}
DEFAULTS = {"lang": "en", "size": "medium", "color": "orange", "hat": "auto", "walk": True, "climb": True,
            "talk": True, "sound": False, "x": None, "days": {}, "earned": []}


def load_config():
    config = {**DEFAULTS, "lang": desktop.ui_language(), "days": {}, "earned": []}
    try:
        saved = json.loads(CONFIG.read_text(encoding="utf-8"))
        config.update({k: v for k, v in saved.items() if k in config})
    except (OSError, ValueError, AttributeError):
        pass
    for key, allowed in (("lang", TEXTS), ("size", SIZES), ("color", sprites.PALETTES), ("hat", {"auto", "none", *sprites.PAINTERS})):
        if config[key] not in allowed:
            config[key] = DEFAULTS[key]
    if not isinstance(config["x"], (int, float)):
        config["x"] = None
    if not isinstance(config["days"], dict) or not all(isinstance(v, int) for v in config["days"].values()):
        config["days"] = {}
    if not isinstance(config["earned"], list):
        config["earned"] = []
    return config


def season_hat(day):
    return "santa" if (day.month, day.day) >= (12, 15) or (day.month, day.day) <= (1, 10) else None


def short(n):
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    return f"{n / 1000:.1f}K" if n >= 1000 else str(n)


class Pet:
    def __init__(self, demo=False):
        self.demo = demo
        self.config = load_config()
        self.root = tk.Tk()
        self.root.title("Vibecoding Pet")
        desktop.overlay(self.root)
        self.root.config(bg=desktop.CLEAR)
        self.canvas = tk.Canvas(self.root, bg=desktop.CLEAR, highlightthickness=0, cursor="hand2")
        self.canvas.pack()
        self.bubble = Bubble(self.root)
        desktop.setup_app(self.root)

        self.state = {"action": "wait", "model": "Claude", "tokens": 0, "edits": 0, "busy": 0}
        self.events = []
        self.lock = threading.Lock()

        now = time.monotonic()
        self.started = self.last_step = self.saved_at = now
        self.scene, self.scene_since = "wait", now
        self.call = None            # (kind, chat title, until)
        self.act = None             # (scene, until): petting, dancing, landing...
        self.say = None             # (lines, until)
        self.next_say = now + 90
        self.next_fun = now + 12
        self.next_coffee = 0.0
        self.hover = False
        self.grab = None            # mouse offset while pressed
        self.dragging = False
        self.trail = []             # recent mouse positions, for throwing
        self.vx = self.vy = 0.0
        self.air = False
        self.jumping = False
        self.target = None          # walking to this x
        self.leap = None            # window to jump on after reaching the target
        self.wins, self.wins_at = [], 0.0
        self.perch = None           # (window id, its box) it stands on, None is the floor
        self.hidden = False
        self.drawn = self.placed = None
        self.asleep = False
        self.level = progress.level(progress.total(self.config["days"])) if self.config["days"] else None

        self.resize()
        area, _ = desktop.monitor_at(0, 0)
        x = self.config["x"]
        x = area[2] - self.w - 40 if x is None else x
        area, _ = desktop.monitor_at(x + self.w / 2, area[3] - 1)
        self.x = float(min(max(x, area[0]), area[2] - self.w))
        self.y = float(area[3] - self.h)

        c = self.canvas
        c.bind("<Enter>", lambda e: self.set_hover(True))
        c.bind("<Leave>", lambda e: self.set_hover(False))
        c.bind("<ButtonPress-1>", self.press)
        c.bind("<B1-Motion>", self.drag)
        c.bind("<ButtonRelease-1>", self.release)
        c.bind("<Double-Button-1>", lambda e: self.play("dance"))
        for click in desktop.MENU_CLICKS:
            c.bind(click, self.menu)

        if not demo:
            threading.Thread(target=self.watch, daemon=True).start()
        self.tick()

    @property
    def text(self):
        return TEXTS[self.config["lang"]]

    # --- data -----------------------------------------------------------------

    def watch(self):
        watcher = Watcher()
        while True:
            try:
                watcher.poll()
                with self.lock:
                    self.state = {**watcher.snapshot(), "day": watcher.day.isoformat()}
                    self.events += watcher.take_events()
            except Exception as e:      # one odd log line must not stop the mascot
                print(f"watcher: {e!r}", flush=True)
            time.sleep(1)

    def save(self):
        self.saved_at = time.monotonic()
        self.config["x"] = int(self.x)
        try:
            CONFIG.write_text(json.dumps(self.config), encoding="utf-8")
        except OSError as e:
            print(f"config: {e!r}", flush=True)

    def grow(self, state, now):
        """Count today's tokens towards the level."""
        day, days = state.get("day"), self.config["days"]
        if not day or state["tokens"] <= days.get(day, 0):
            return
        days[day] = state["tokens"]
        level = progress.level(progress.total(days))
        if self.level is not None and level > self.level:
            t = self.text
            lines = [t["levelup"].format(level)]
            new = [t[h] for h, (n, _) in sprites.HATS.items() if self.level < n <= level]
            if new:
                lines.append(t["unlocked"].format(", ".join(new)))
            self.say = (lines, now + 10)
            self.act = ("dance", now + 6)
        self.level = level
        if now - self.saved_at > 60:
            self.save()

    def earn(self, state, now):
        """Hats for what you did, not for the level."""
        if self.act or self.call:
            return
        done = {"nightcap": state["action"] in WORK and datetime.now().hour < 5, "hardhat": state["edits"] >= MANY_EDITS}
        for hat, ok in done.items():
            if ok and hat not in self.config["earned"]:
                self.config["earned"].append(hat)
                self.say = ([self.text[hat + "_why"], self.text["unlocked"].format(self.text[hat])], now + 10)
                self.act = ("dance", now + 6)
                self.save()
                return                  # the other one can wait for its own dance

    def hat(self, scene):
        hat = self.config["hat"]
        if scene == "read" and hat != "none" and (self.demo or self.state.get("digging")):
            return "hardhat"
        if hat == "auto":
            return season_hat(date.today())
        if scene == "failed" and hat == "glasses":
            return None                 # takes them off to stare at you
        if hat in sprites.AWARDS:
            return hat if hat in self.config["earned"] else None
        return hat if hat in sprites.HATS and sprites.HATS[hat][0] <= (self.level or 1) else None

    def sweats(self, scene):
        return scene in WORK and (self.demo or self.state.get("working", 0) >= SWEAT_AFTER)

    # --- mouse ----------------------------------------------------------------

    def set_hover(self, on):
        self.hover = on

    def press(self, event):
        self.grab = (event.x_root - self.x, event.y_root - self.y, event.x_root, event.y_root)
        self.dragging = False
        self.trail = [(time.monotonic(), event.x_root, event.y_root)]

    def drag(self, event):
        if not self.grab:
            return
        dx, dy, x0, y0 = self.grab
        if abs(event.x_root - x0) + abs(event.y_root - y0) > 6:
            self.dragging = True
        if self.dragging:
            self.x, self.y = float(event.x_root - dx), float(event.y_root - dy)
            self.target = self.perch = self.act = None
            now = time.monotonic()
            self.trail = [p for p in self.trail if now - p[0] < 0.1] + [(now, event.x_root, event.y_root)]

    def release(self, event):
        now = time.monotonic()
        if self.dragging:
            t0, x0, y0 = next((p for p in self.trail if now - p[0] < 0.12), (now, event.x_root, event.y_root))
            dt = max(now - t0, 0.03)
            self.throw((event.x_root - x0) / dt, (event.y_root - y0) / dt)
        elif self.grab:
            if self.call:
                self.call = None        # "I saw it"
            elif not (self.act and self.act[0] == "dance"):
                self.act = ("love", now + 2.2)
        self.grab, self.dragging = None, False
        self.save()

    def throw(self, vx, vy):
        self.vx = max(-MAX_THROW, min(MAX_THROW, vx))
        self.vy = max(-MAX_THROW, min(MAX_THROW, vy))
        self.air, self.jumping, self.perch, self.target = True, False, None, None

    def play(self, what):
        now = time.monotonic()
        self.call = None
        if what == "jump":
            if not self.air:
                self.throw(0, -1300)
                self.jumping = True
        else:
            self.act = (what, now + PLAY[what])

    def menu(self, event):
        t = self.text
        m = tk.Menu(self.root, tearoff=0)
        level = self.level or 1
        left = progress.needed(level + 1) - progress.total(self.config["days"])
        m.add_command(label=t["next"].format(level, short(left)), state="disabled")
        m.add_separator()
        sub = tk.Menu(m, tearoff=0)
        for what in (*PLAY, "jump"):
            sub.add_command(label=t[what], command=lambda w=what: self.play(w))
        m.add_cascade(label=t["play"], menu=sub)

        hats = {h: (t["locked"].format(t[h], n) if n > level else t[h], n > level) for h, (n, _) in sprites.HATS.items()}
        for h in sprites.AWARDS:
            locked = h not in self.config["earned"]
            hats[h] = (f"{t[h]} ({t[h + '_how']})" if locked else t[h], locked)
        choices = {
            "hat": {"auto": (t["auto"], False), "none": (t["none"], False), **hats},
            "color": {c: (t[c], False) for c in sprites.PALETTES},
            "size": {s: (t[s], False) for s in SIZES},
            "lang": {k: (v, False) for k, v in NAMES.items()},
        }
        self.vars = {}
        for key, options in choices.items():
            self.vars[key] = tk.StringVar(value=self.config[key])
            sub = tk.Menu(m, tearoff=0)
            for value, (label, locked) in options.items():
                sub.add_radiobutton(label=label, value=value,
                                    variable=self.vars[key], state="disabled" if locked else "normal",
                                    command=lambda k=key, v=value: self.set(k, v))
            m.add_cascade(label=t["language" if key == "lang" else key], menu=sub)
        m.add_separator()
        for key in ("walk", "climb", "talk", "sound"):
            self.vars[key] = tk.BooleanVar(value=self.config[key])
            m.add_checkbutton(label=t[key], variable=self.vars[key], command=lambda k=key: self.set(k, self.vars[k].get()))
        self.vars["auto"] = tk.BooleanVar(value=desktop.autostart_on())
        m.add_checkbutton(label=t["autostart"], variable=self.vars["auto"],
                          command=lambda: desktop.set_autostart(self.vars["auto"].get()))
        m.add_separator()
        m.add_command(label=t["quit"], command=self.quit)
        m.tk_popup(event.x_root, event.y_root)
        m.grab_release()

    def quit(self):
        self.save()
        self.root.destroy()

    def set(self, key, value):
        self.config[key] = value
        if key == "size":
            middle, feet = self.x + self.w / 2, self.y + self.h
            self.resize()
            self.x, self.y = middle - self.w / 2, feet - self.h
        self.save()

    def resize(self):
        self.scale = SIZES[self.config["size"]]
        self.w, self.h = sprites.W * self.scale, sprites.H * self.scale
        self.canvas.config(width=self.w, height=self.h)
        self.drawn = self.placed = None

    # --- life -----------------------------------------------------------------

    def tick(self):
        delay = 33
        try:
            self.step(time.monotonic())
            if self.air or self.dragging or self.target is not None:
                delay = 12
        except tk.TclError:             # the window was closed
            return
        except Exception as e:
            print(f"step: {e!r}", flush=True)
            delay = 500
        self.root.after(delay, self.tick)

    def step(self, now):
        dt, self.last_step = min(now - self.last_step, 0.05), now
        with self.lock:
            state, events, self.events = self.state, self.events, []
        for kind, title in events:
            if kind in SHOWS:
                self.act = (kind, now + SHOWS[kind])
                continue
            self.call = (kind, title, now + CALL_FOR)
            if not (self.act and self.act[0] in SHOWS):     # "done" often comes right after a push: let the rocket go first
                self.act = None
            if self.config["sound"]:
                desktop.beep()
        if self.call and (now > self.call[2] or (self.call[0] == "ask" and state["action"] != "ask")):
            self.call = None
        if self.act and now > self.act[1]:
            self.act = None
        if self.say and now > self.say[1]:
            self.say = None
        self.grow(state, now)

        area, monitor = desktop.monitor_at(self.x + self.w / 2, self.y + self.h / 2)
        hide = desktop.fullscreen_on(monitor)
        if hide != self.hidden:
            self.hidden = hide
            if hide:
                self.root.withdraw()
                self.bubble.hide()
            else:
                self.settle(area)
                self.root.deiconify()
                self.root.attributes("-topmost", True)
        if hide:
            return

        if desktop.POLL_HOVER:
            x, y = self.root.winfo_pointerxy()
            self.hover = abs(x - self.x - self.w / 2) < self.w * 0.25 and self.h * 0.4 < y - self.y < self.h
        self.look_around(area, now)
        if not self.dragging:
            self.move(area, now, dt)
        self.earn(state, now)
        self.take_break(state, now)
        scene = self.pick(state, now)
        if scene == "wait" and not self.demo:
            scene = self.idle(area, now, dt)
        elif not self.air:
            self.target = self.leap = None
            self.next_fun = max(self.next_fun, now + 10)
        if scene != self.scene:
            self.scene, self.scene_since = scene, now
        self.render(scene, int((now - self.scene_since) / FRAME))
        at = f"{self.w}x{self.h}+{int(self.x)}+{int(self.y)}"
        if at != self.placed:
            self.root.geometry(at)
            self.placed = at
        self.talk(state, area, now)

    # --- physics --------------------------------------------------------------

    def look_around(self, area, now):
        """Refresh the list of windows and ride along with the one we stand on."""
        if not self.config["climb"]:
            self.wins = []
            if self.perch:
                self.drop()
            return
        if now - self.wins_at < (0.03 if self.perch else 0.15):
            return
        self.wins_at, self.wins = now, desktop.windows()
        if not self.perch or self.dragging:
            return
        hwnd, old = self.perch
        new = dict(self.wins).get(hwnd)
        if new and new[:2] != old[:2]:
            self.x += new[0] - old[0]
            self.y += new[1] - old[1]
            if self.target is not None:
                self.target += new[0] - old[0]
        if new and any(i == hwnd for i, _ in desktop.ledges(self.wins, self.x + self.w / 2, area[1] + self.h * 0.5)):
            self.perch = (hwnd, new)
        else:                           # closed, minimised, covered, or we walked off the edge
            self.drop()

    def settle(self, area):
        """Stand on the floor. A throw cut short by a fullscreen window must not resume minutes later."""
        self.drop()
        self.air = self.dragging = False
        self.grab = self.act = None
        self.x = float(min(max(self.x, area[0]), area[2] - self.w))
        self.y = float(area[3] - self.h)
        # before the window shows up, or it flashes at the old place; step() repeats it, Tk 9 can be off at first
        self.root.geometry(f"{self.w}x{self.h}+{int(self.x)}+{int(self.y)}")
        self.placed = None

    def drop(self):
        self.perch, self.air, self.jumping, self.target, self.leap = None, True, False, None, None
        self.vx = self.vy = 0.0

    def move(self, area, now, dt):
        floor = area[3]
        feet = self.y + self.h
        if not self.air:
            if self.perch:
                return
            if feet < floor - 1:        # the taskbar moved or the screen changed
                self.drop()
            else:
                self.y = float(floor - self.h)
                return
        self.vy += GRAVITY * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        side = self.w * 0.3             # transparent margin around the body
        for wall, sign in ((area[0] - side, 1), (area[2] - self.w + side, -1)):
            if (self.x - wall) * sign < 0:
                beyond, _ = desktop.monitor_at(self.x + (0 if sign > 0 else self.w), self.y + self.h / 2)
                if beyond == area:      # no other monitor on that side
                    self.x, self.vx = wall, -self.vx * 0.6
        if self.vy <= 0:
            return
        best = (floor, None)
        for hwnd, top in desktop.ledges(self.wins, self.x + self.w / 2, area[1] + self.h * 0.5):
            if feet <= top + 2 and top < best[0]:
                best = (top, hwnd)
        if self.y + self.h < best[0]:
            return
        speed, self.y = self.vy, float(best[0] - self.h)
        if speed > 900 and not self.jumping:
            self.vy, self.vx = -speed * 0.35, self.vx * 0.6
            if speed > HARD_LANDING:
                self.act = ("dizzy", now + 3)
                if self.config["talk"]:
                    self.say = ([random.choice(self.text["ouch"])], now + 2.5)
            return
        self.air, self.jumping, self.vx, self.vy = False, False, 0.0, 0.0
        self.perch = (best[1], dict(self.wins)[best[1]]) if best[1] else None
        if not self.act:
            self.act = ("land", now + 0.35)

    def jump_to(self, x, y):
        """Leap in an arc so that the feet come down at (x, y)."""
        rise = max(self.y + self.h - y, 0) + self.h * 0.35
        up = math.sqrt(2 * GRAVITY * rise)
        t = up / GRAVITY + math.sqrt(2 * (rise - (self.y + self.h - y)) / GRAVITY)
        self.throw(0, 0)
        self.vx, self.vy, self.jumping = (x - self.x - self.w / 2) / t, -up, True

    # --- behaviour ------------------------------------------------------------

    def pick(self, state, now):
        if self.dragging:
            return "held"
        if self.air:
            return "jump" if self.jumping else "fly"
        if self.demo:
            names = list(sprites.SCENES)
            return names[int((now - self.started) / 2.5) % len(names)]
        if self.act:
            return self.act[0]
        if self.call:
            return self.call[0]
        if state["action"] == "idle":
            if not self.asleep:
                self.asleep, self.act = True, ("yawn", now + 2.2)
                return "yawn"
            return "sleep"
        self.asleep = False
        return state["action"]

    def take_break(self, state, now):
        """Claude has been at it for an hour: have a coffee, and another one every now and then."""
        if state.get("working", 0) < COFFEE_AFTER:
            self.next_coffee = 0.0
        elif now > self.next_coffee and not (self.act or self.call or self.air or self.dragging):
            self.next_coffee = now + COFFEE_EVERY
            self.act = ("coffee", now + PLAY["coffee"])
            if self.config["talk"]:
                self.say = ([random.choice(self.text["break"])], now + PLAY["coffee"])

    def idle(self, area, now, dt):
        """Nothing to do: stroll, climb, play."""
        if self.target is None:
            if self.config["walk"] and not self.hover and not self.grab and now > self.next_fun:
                self.next_fun = now + random.randint(12, 35)
                self.amuse(area, now)
            return "wait" if not self.act else self.act[0]
        delta, speed = self.target - self.x, self.scale * WALK * dt
        if abs(delta) > speed and not self.hover:
            self.x += speed if delta > 0 else -speed
            return "walk" if delta > 0 else "walk_left"
        leap, self.target, self.leap = self.leap, None, None
        box = dict(self.wins).get(leap)
        if box and not self.hover:
            x = min(max(self.x + self.w / 2, box[0] + self.w * 0.3), box[2] - self.w * 0.3)
            self.jump_to(x, box[1])
            return "jump"
        return "wait"

    def amuse(self, area, now):
        roll = random.random()
        if roll < 0.3:
            what = random.choice(list(PLAY))
            self.act = (what, now + PLAY[what])
            return
        if roll < 0.55 and self.config["climb"]:
            if self.perch:              # hop down
                self.jump_to(self.x + self.w / 2 + random.choice((-1, 1)) * self.w, area[3])
                return
            spots = [w for w in self.wins if self.can_climb(w, area)]
            if spots:
                hwnd, box = random.choice(spots)
                middle = random.uniform(box[0] + self.w * 0.4, box[2] - self.w * 0.4)
                self.target, self.leap = min(max(middle - self.w / 2, area[0]), area[2] - self.w), hwnd
                return
        left, right = (self.perch[1][0], self.perch[1][2]) if self.perch else (area[0], area[2])
        margin = self.w * 0.3
        step = random.choice((-1, 1)) * random.randint(120, 420)
        self.target = min(max(self.x + step, left - margin), right - self.w + margin)

    def can_climb(self, win, area):
        hwnd, (left, top, right, _) = win
        x = (left + right) / 2
        return (right - left > self.w * 1.5 and area[0] <= x <= area[2] and self.h < area[3] - top
                and any(i == hwnd for i, _ in desktop.ledges(self.wins, x, area[1] + self.h * 1.1)))

    def gaze(self):
        """Where the eyes point: towards the mouse."""
        dx = self.root.winfo_pointerx() - (self.x + self.w / 2)
        dy = self.root.winfo_pointery() - (self.y + self.h * 0.7)
        far = max(math.hypot(dx, dy), 1)
        near = min(far / (self.w * 0.6), 1)
        return round(dx / far * 1.5 * near * 2) / 2, round(dy / far * near * 2) / 2

    def render(self, scene, frame):
        cells = sprites.draw(scene, frame, self.gaze(), self.config["color"], self.hat(scene), self.sweats(scene))
        if cells == self.drawn:
            return
        self.drawn = cells
        s, c = self.scale, self.canvas
        c.delete("all")
        for x, y, w, h, color in cells:
            c.create_rectangle(int(x * s), int(y * s), int((x + w) * s), int((y + h) * s), fill=color, width=0)

    def card(self, state):
        t, level = self.text, self.level or 1
        have, start, end = progress.total(self.config["days"]), progress.needed(level), progress.needed(level + 1)
        stats = [(short(state["tokens"]), t["tokens"]), (str(state["edits"]), t["edits"])]
        if state["busy"] > 1:
            stats.append((str(state["busy"]), t["chats"]))
        return {"action": state["action"], "title": t[state["action"]], "model": state["model"], "stats": stats,
                "level": t["level"].format(level), "left": t["left"].format(short(end - have)),
                "progress": (have - start) / (end - start)}

    def talk(self, state, area, now):
        t = self.text
        lines = None
        if self.config["talk"] and now > self.next_say and not self.demo:
            self.next_say = now + random.randint(120, 300)
            if state["action"] != "idle" and not self.call and not self.say:
                kind = "phrases" if state["action"] == "wait" else "work"
                if datetime.now().hour < 5 and random.random() < 0.5:
                    kind = "night"
                self.say = ([random.choice(t[kind])], now + 5)
        if self.dragging:
            pass
        elif self.scene in SHOWS:
            pass                        # nothing in the way of the rocket
        elif self.call and not (self.scene == "failed" and now - self.scene_since < STARE):
            kind, title, _ = self.call
            lines = [t[{"ask": "asks"}.get(kind, kind)]] + ([title] if title else [])
        elif self.hover and not self.demo:
            lines = self.card(state)
        elif self.say:
            lines = self.say[0]
        if lines:
            tall = 9 if self.scene in ("think", "run", "ask", "love", "done", "dance", "push") else 0
            top = self.y + (9 - tall) * self.scale
            self.bubble.show(lines, self.x + self.w / 2, top, area)
        else:
            self.bubble.hide()


def main():
    parser = argparse.ArgumentParser(description="Desktop mascot for Claude Code")
    parser.add_argument("--demo", action="store_true", help="cycle through every animation")
    args = parser.parse_args()
    if desktop.already_running():
        print("Already running")
        return
    desktop.prepare()
    Pet(args.demo).root.mainloop()


if __name__ == "__main__":
    desktop.DATA.mkdir(parents=True, exist_ok=True)
    if sys.stdout is None or desktop.FROZEN:    # no console, log to a file
        sys.stdout = sys.stderr = open(desktop.DATA / "pet.log", "w", encoding="utf-8", buffering=1)
    main()
