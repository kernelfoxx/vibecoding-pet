"""Runs the real mascot on macOS and plays with it: python live_check.py. Used by the build, takes over the mouse."""

import ctypes
import subprocess
import sys
import threading
import time

import desktop
import desktop_mac as mac
from pet import Pet

WINDOW = "import tkinter as tk; r = tk.Tk(); r.geometry('620x240+200+330'); r.config(bg='white'); r.mainloop()"


class Point(ctypes.Structure):
    _fields_ = [("x", ctypes.c_double), ("y", ctypes.c_double)]


mouse_event = mac._function(mac._cg, "CGEventCreateMouseEvent", ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint32, Point, ctypes.c_uint32)
key_event = mac._function(mac._cg, "CGEventCreateKeyboardEvent", ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint16, ctypes.c_bool)
post = mac._function(mac._cg, "CGEventPost", None, ctypes.c_uint32, ctypes.c_void_p)
MOVE, DOWN, UP, DRAG, RIGHT_DOWN, RIGHT_UP = 5, 1, 2, 6, 3, 4


def mouse(kind, x, y):
    post(0, mouse_event(None, kind, Point(x, y), 1 if kind in (RIGHT_DOWN, RIGHT_UP) else 0))


def shot(name):
    subprocess.run(["screencapture", "-x", f"screen-{name}.png"], check=False)


failed = []


def check(what, ok):
    print("ok  " if ok else "FAIL", what, flush=True)
    if not ok:
        failed.append(what)


def body():
    return pet.x + pet.w / 2, pet.y + pet.h * 0.75


def script():
    """Runs in its own thread, so that an open menu does not stop it."""
    time.sleep(3)
    box = next((b for _, b in desktop.windows() if b[2] - b[0] == 620), None)
    check(f"sees the window {box}", box)
    if box:
        pet.x, pet.y = 420.0, box[1] - pet.h - 60.0
        pet.drop()
        time.sleep(2)
        check(f"stands on it, feet at {pet.y + pet.h}", pet.perch and pet.y + pet.h == box[1])
    mouse(MOVE, *body())
    time.sleep(1)
    check(f"bubble on hover: {pet.bubble.shown}", pet.bubble.shown)
    shot("window")
    if box:                                     # is the background really see-through?
        old = pet.y
        pet.x, pet.y, pet.dragging = 420.0, box[1] + 60.0, True
        time.sleep(1)
        shot("white")
        pet.y, pet.dragging = old, False
        pet.drop()
        time.sleep(1)

    x, y = body()
    mouse(DOWN, x, y)
    for i in range(12):
        time.sleep(0.02)
        mouse(DRAG, x - i * 12, y - i * 6)
    check("can be picked up", pet.dragging)
    mouse(UP, x - 132, y - 66)
    time.sleep(0.1)
    check(f"flies when thrown, speed {pet.vx:.0f}", pet.air and pet.vx < -100)
    time.sleep(4)
    check("lands", not pet.air)

    x, y = body()
    mouse(MOVE, x, y)
    time.sleep(0.3)
    before = pet.last_step
    mouse(RIGHT_DOWN, x, y)
    mouse(RIGHT_UP, x, y)
    time.sleep(1.5)
    check("menu opens on right click", hasattr(pet, "vars"))
    shot("menu")
    for down in (True, False):
        post(0, key_event(None, 53, down))      # Esc
    time.sleep(1)
    check("goes on after the menu", pet.last_step > before and time.monotonic() - pet.last_step < 0.5)
    shot("end")
    window.kill()
    pet.root.after(0, pet.root.destroy)


if __name__ == "__main__":
    window = subprocess.Popen([sys.executable, "-c", WINDOW])
    pet = Pet()
    pet.config.update(walk=False, talk=False)
    threading.Thread(target=script, daemon=True).start()
    pet.root.mainloop()
    sys.exit(1 if failed else 0)
