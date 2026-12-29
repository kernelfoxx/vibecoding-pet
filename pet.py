"""A pixel mascot that lives on your desktop and reacts to Claude Code.

python pet.py          run
python pet.py --demo   cycle through every animation without looking at Claude Code
"""

import argparse
import ctypes
import json
import os
import random
import subprocess
import sys
import threading
import time
import tkinter as tk
import winsound
from ctypes import wintypes
from pathlib import Path

import sprites
from texts import NAMES, TEXTS
from watcher import Watcher

HERE = Path(__file__).resolve().parent
CONFIG = HERE / "config.json"
KEY = "#010203"                 # this color is transparent, clicks go through it
SIZES = {"small": 3, "medium": 4, "large": 6}
TICK = 33                       # ms, movement
FRAME = 0.11                    # seconds per animation frame
CALL_FOR = 60                   # how long to keep jumping when Claude is done
SCENE_FOR = {"run": "code", "search": "read", "agents": "think", "idle": "sleep"}
DEMO = ["code", "read", "think", "ask", "done", "wait", "walk", "sleep", "love"]

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)


class MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT),
                ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]


user32.MonitorFromPoint.argtypes = [wintypes.POINT, wintypes.DWORD]
user32.MonitorFromPoint.restype = wintypes.HMONITOR
user32.GetMonitorInfoW.argtypes = [wintypes.HMONITOR, ctypes.POINTER(MONITORINFO)]
user32.GetForegroundWindow.restype = wintypes.HWND
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]


def monitor_at(x, y):
    """(work area, whole monitor) nearest to a point, each as left, top, right, bottom."""
    info = MONITORINFO(cbSize=ctypes.sizeof(MONITORINFO))
    user32.GetMonitorInfoW(user32.MonitorFromPoint(wintypes.POINT(int(x), int(y)), 2), ctypes.byref(info))
    return tuple((r.left, r.top, r.right, r.bottom) for r in (info.rcWork, info.rcMonitor))


def fullscreen_on(monitor):
    """True when a game or a video covers the given monitor."""
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return False
    name = ctypes.create_unicode_buffer(64)
    user32.GetClassNameW(hwnd, name, 64)
    if name.value in ("Progman", "WorkerW", "Windows.UI.Core.CoreWindow"):    # desktop, Start menu
        return False
    r = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    return (r.left, r.top, r.right, r.bottom) == monitor


def startup_link():
    return Path(os.environ["APPDATA"]) / "Microsoft/Windows/Start Menu/Programs/Startup/Vibecoding Pet.lnk"


def set_autostart(on):
    link = startup_link()
    if not on:
        link.unlink(missing_ok=True)
        return
    env = {**os.environ, "PET_LINK": str(link), "PET_DIR": str(HERE),
           "PET_EXE": str(Path(sys.executable).with_name("pythonw.exe"))}
    script = ("$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:PET_LINK);"
              "$s.TargetPath=$env:PET_EXE;$s.Arguments='\"'+$env:PET_DIR+'\\pet.py\"';"
              "$s.WorkingDirectory=$env:PET_DIR;$s.Save()")
    subprocess.run(["powershell", "-NoProfile", "-Command", script], env=env, creationflags=0x08000000, check=False)


def load_config():
    primary = kernel32.GetUserDefaultUILanguage() & 0x3FF
    config = {"lang": {0x19: "ru", 0x22: "ua"}.get(primary, "en"), "size": "medium",
              "walk": True, "sound": False, "x": None}
    try:
        saved = json.loads(CONFIG.read_text(encoding="utf-8"))
        config.update({k: v for k, v in saved.items() if k in config})
    except (OSError, ValueError, AttributeError):
        pass
    if config["lang"] not in TEXTS:
        config["lang"] = "en"
    if config["size"] not in SIZES:
        config["size"] = "medium"
    if not isinstance(config["x"], (int, float)):
        config["x"] = None
    return config


def short(n):
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    return f"{n / 1000:.1f}K" if n >= 1000 else str(n)


class Bubble:
    """Speech bubble above the mascot."""

    def __init__(self, root):
        self.win = tk.Toplevel(root, bg=KEY)
        self.win.withdraw()
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True, "-transparentcolor", KEY)
        self.canvas = tk.Canvas(self.win, bg=KEY, highlightthickness=0)
        self.canvas.pack()
        self.shown = None

    def show(self, lines, cx, bottom, area):
        if lines != self.shown:
            self._draw(lines)
        x = max(area[0] + 4, min(cx - self.w // 2, area[2] - self.w - 4))
        y = max(area[1], bottom - self.h)
        self.win.geometry(f"{self.w}x{self.h}+{int(x)}+{int(y)}")
        if self.shown is None:
            self.win.deiconify()
        self.shown = lines

    def _draw(self, lines):
        c, p, pad = self.canvas, 4, 12
        c.delete("all")
        y = pad + p
        width = 0
        for i, line in enumerate(lines):
            item = c.create_text(pad + p, y, text=line, anchor="nw", fill="#1d1a26" if i == 0 else "#6d6472",
                                 font=("Segoe UI", 11 if i == 0 else 9, "bold" if i == 0 else "normal"), width=300)
            box = c.bbox(item)
            width, y = max(width, box[2]), box[3] + 2
        w, h = width + pad + p, y + pad - 2
        for x0, y0, x1, y1 in ((p, 0, w - p, h), (0, p, w, h - p), (w // 2 - 2 * p, h, w // 2 + 2 * p, h + p),
                               (w // 2 - p, h + p, w // 2 + p, h + 2 * p)):
            c.tag_lower(c.create_rectangle(x0, y0, x1, y1, fill="#f4ead8", width=0))
        self.w, self.h = w, h + 2 * p
        c.config(width=self.w, height=self.h)

    def hide(self):
        if self.shown is not None:
            self.win.withdraw()
            self.shown = None


class Pet:
    def __init__(self, demo=False):
        self.demo = demo
        self.config = load_config()
        self.root = tk.Tk()
        self.root.title("Vibecoding Pet")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True, "-transparentcolor", KEY)
        self.root.config(bg=KEY)
        self.canvas = tk.Canvas(self.root, bg=KEY, highlightthickness=0, cursor="hand2")
        self.canvas.pack()
        self.bubble = Bubble(self.root)

        self.state = {"action": "wait", "model": "Claude", "tokens": 0, "edits": 0, "busy": 0}
        self.events = []
        self.lock = threading.Lock()

        self.started = time.monotonic()
        self.scene, self.scene_since = "wait", self.started
        self.call = None            # (kind, chat title, until)
        self.love_until = 0
        self.hover = False
        self.grab = None            # mouse offset while pressed
        self.dragging = False
        self.speed = 0.0            # falling
        self.target = None          # walking to this x
        self.next_walk = self.started + 20
        self.hidden = False
        self.drawn = None

        self.resize()
        area, _ = monitor_at(0, 0)
        x = self.config["x"]
        self.x = float(area[2] - self.w - 40 if x is None else x)
        area, _ = monitor_at(self.x + self.w / 2, area[3] - 1)
        self.x = min(max(self.x, area[0]), area[2] - self.w)
        self.y = float(area[3] - self.h)

        c = self.canvas
        c.bind("<Enter>", lambda e: self.set_hover(True))
        c.bind("<Leave>", lambda e: self.set_hover(False))
        c.bind("<ButtonPress-1>", self.press)
        c.bind("<B1-Motion>", self.drag)
        c.bind("<ButtonRelease-1>", self.release)
        c.bind("<Button-3>", self.menu)

        if not demo:
            threading.Thread(target=self.watch, daemon=True).start()
        self.tick()

    # --- data -----------------------------------------------------------------

    def watch(self):
        watcher = Watcher()
        while True:
            try:
                watcher.poll()
                with self.lock:
                    self.state = watcher.snapshot()
                    self.events += watcher.take_events()
            except Exception as e:      # one odd log line must not stop the mascot
                print(f"watcher: {e!r}", flush=True)
            time.sleep(1)

    def save(self):
        self.config["x"] = int(self.x)
        try:
            CONFIG.write_text(json.dumps(self.config), encoding="utf-8")
        except OSError as e:
            print(f"config: {e!r}", flush=True)

    # --- mouse ----------------------------------------------------------------

    def set_hover(self, on):
        self.hover = on

    def press(self, event):
        self.grab = (event.x_root - self.x, event.y_root - self.y, event.x_root, event.y_root)
        self.dragging = False

    def drag(self, event):
        if not self.grab:
            return
        dx, dy, x0, y0 = self.grab
        if abs(event.x_root - x0) + abs(event.y_root - y0) > 6:
            self.dragging = True
        if self.dragging:
            self.x, self.y = event.x_root - dx, event.y_root - dy
            self.target = None

    def release(self, event):
        if self.grab and not self.dragging:
            if self.call:
                self.call = None        # "I saw it"
            else:
                self.love_until = time.monotonic() + 2.2
        self.grab, self.dragging, self.speed = None, False, 0.0
        self.save()

    def menu(self, event):
        t = TEXTS[self.config["lang"]]
        m = tk.Menu(self.root, tearoff=0)
        self.vars = {k: tk.StringVar(value=self.config[k]) for k in ("size", "lang")}
        for key, options in (("size", {s: t[s] for s in SIZES}), ("lang", NAMES)):
            sub = tk.Menu(m, tearoff=0)
            for value, label in options.items():
                sub.add_radiobutton(label=label, value=value, variable=self.vars[key],
                                    command=lambda k=key, v=value: self.set(k, v))
            m.add_cascade(label=t["size" if key == "size" else "language"], menu=sub)
        for key in ("walk", "sound"):
            self.vars[key] = tk.BooleanVar(value=self.config[key])
            m.add_checkbutton(label=t[key], variable=self.vars[key],
                              command=lambda k=key: self.set(k, self.vars[k].get()))
        self.vars["auto"] = tk.BooleanVar(value=startup_link().exists())
        m.add_checkbutton(label=t["autostart"], variable=self.vars["auto"],
                          command=lambda: set_autostart(self.vars["auto"].get()))
        m.add_separator()
        m.add_command(label=t["quit"], command=self.root.destroy)
        m.tk_popup(event.x_root, event.y_root)
        m.grab_release()

    def set(self, key, value):
        self.config[key] = value
        if key == "size":
            middle, floor = self.x + self.w / 2, self.y + self.h
            self.resize()
            self.x, self.y = middle - self.w / 2, floor - self.h
        self.save()

    def resize(self):
        self.scale = SIZES[self.config["size"]]
        self.w, self.h = sprites.W * self.scale, sprites.H * self.scale
        self.canvas.config(width=self.w, height=self.h)
        self.drawn = None

    # --- life -----------------------------------------------------------------

    def tick(self):
        try:
            self.step(time.monotonic())
        finally:
            self.root.after(TICK, self.tick)

    def step(self, now):
        with self.lock:
            state, events, self.events = self.state, self.events, []
        for kind, title in events:
            self.call = (kind, title, now + CALL_FOR)
            if self.config["sound"]:
                winsound.MessageBeep(winsound.MB_OK)
        if self.call and (now > self.call[2] or (self.call[0] == "ask" and state["action"] != "ask")):
            self.call = None

        area, monitor = monitor_at(self.x + self.w / 2, self.y + self.h / 2)
        hide = fullscreen_on(monitor)
        if hide != self.hidden:
            self.hidden = hide
            if hide:
                self.root.withdraw()
                self.bubble.hide()
            else:
                self.root.deiconify()
                self.root.attributes("-topmost", True)
        if hide:
            return

        falling = self.fall(area)
        scene = self.pick(state, now, falling)
        if scene in ("wait", "walk", "walk_left") and not self.demo:
            scene = self.stroll(area, now)
        else:
            self.target = None
            self.next_walk = max(self.next_walk, now + 15)
        if scene != self.scene:
            self.scene, self.scene_since = scene, now
        self.render(scene, int((now - self.scene_since) / FRAME))
        self.root.geometry(f"{self.w}x{self.h}+{int(self.x)}+{int(self.y)}")
        self.talk(state, area)

    def fall(self, area):
        self.x = min(max(self.x, area[0] - self.w * 0.25), area[2] - self.w * 0.75)
        floor = area[3] - self.h
        if self.dragging:
            return False
        if self.y < floor:
            self.speed += 2.2
            self.y += self.speed
            if self.y < floor:
                return True
        if self.speed > 14:             # bounce once
            self.y, self.speed = floor - 1, -self.speed * 0.3
            return True
        self.y, self.speed = float(floor), 0.0
        return False

    def pick(self, state, now, falling):
        if self.dragging or falling:
            return "held"
        if self.demo:
            return DEMO[int((now - self.started) / 3) % len(DEMO)]
        if now < self.love_until:
            return "love"
        if self.call:
            return self.call[0]
        return SCENE_FOR.get(state["action"], state["action"])

    def stroll(self, area, now):
        if self.target is None:
            if self.config["walk"] and not self.hover and not self.grab and now > self.next_walk:
                step = random.choice((-1, 1)) * random.randint(120, 420)
                self.target = min(max(self.x + step, area[0]), area[2] - self.w)
            return "wait"
        delta = self.target - self.x
        speed = self.scale * 0.45
        if abs(delta) <= speed or self.hover:
            self.target = None
            self.next_walk = now + random.randint(20, 60)
            return "wait"
        self.x += speed if delta > 0 else -speed
        return "walk" if delta > 0 else "walk_left"

    def render(self, scene, frame):
        cells = sprites.draw(scene, frame)
        if cells == self.drawn:
            return
        self.drawn = cells
        s, c = self.scale, self.canvas
        c.delete("all")
        for x, y, w, h, color in cells:
            c.create_rectangle(x * s, y * s, (x + w) * s, (y + h) * s, fill=color, width=0)

    def talk(self, state, area):
        t = TEXTS[self.config["lang"]]
        lines = None
        if self.dragging:
            pass
        elif self.call:
            kind, title, _ = self.call
            lines = [t["done" if kind == "done" else "asks"]] + ([title] if title else [])
        elif self.hover and not self.demo:
            lines = [f"{t[state['action']]} · {state['model']}", t["stats"].format(short(state["tokens"]), state["edits"])]
            if state["busy"] > 1:
                lines.append(t["chats"].format(state["busy"]))
        if lines:
            self.bubble.show(lines, self.x + self.w / 2, self.y - 2, area)
        else:
            self.bubble.hide()


def main():
    parser = argparse.ArgumentParser(description="Desktop mascot for Claude Code")
    parser.add_argument("--demo", action="store_true", help="cycle through every animation")
    args = parser.parse_args()
    kernel32.CreateMutexW(None, False, "vibecoding-pet")
    if ctypes.get_last_error() == 183:      # ERROR_ALREADY_EXISTS
        print("Already running")
        return
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
    Pet(args.demo).root.mainloop()


if __name__ == "__main__":
    if sys.stdout is None:                  # pythonw has no console, log to a file
        sys.stdout = sys.stderr = open(HERE / "pet.log", "w", encoding="utf-8", buffering=1)
    main()
