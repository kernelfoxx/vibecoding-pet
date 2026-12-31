"""The macOS side of desktop.py. Talks to the system through ctypes, so nothing has to be installed."""

import ctypes
import fcntl
import os
import platform
import plistlib
import re
import subprocess
import sys
import time
from ctypes import POINTER, byref, c_bool, c_char_p, c_double, c_int, c_long, c_uint32, c_void_p
from pathlib import Path

HERE = Path(__file__).resolve().parent
FROZEN = getattr(sys, "frozen", False)          # running as the built .app
# the .app must not change its own contents, so its settings live in the user's profile
DATA = Path.home() / "Library/Application Support/VibecodingPet" if FROZEN else HERE
CLEAR = "systemTransparent"
FONT, BIG, SMALL = "Helvetica Neue", 14, 12
MENU_CLICKS = ("<Button-2>", "<Button-3>", "<Control-Button-1>")
POLL_HOVER = True               # Tk does not report the mouse while another app is active
AGENT = Path.home() / "Library/LaunchAgents/io.github.kernelfoxx.vibecoding-pet.plist"


class Rect(ctypes.Structure):
    _fields_ = [("x", c_double), ("y", c_double), ("w", c_double), ("h", c_double)]


def _framework(name):
    return ctypes.CDLL(f"/System/Library/Frameworks/{name}.framework/{name}")


def _function(lib, name, result, *args):
    f = getattr(lib, name)
    f.restype, f.argtypes = result, args
    return f


_cf, _cg, _appkit = _framework("CoreFoundation"), _framework("CoreGraphics"), _framework("AppKit")
_objc = ctypes.CDLL("/usr/lib/libobjc.A.dylib")

_string = _function(_cf, "CFStringCreateWithCString", c_void_p, c_void_p, c_char_p, c_uint32)
_count = _function(_cf, "CFArrayGetCount", c_long, c_void_p)
_item = _function(_cf, "CFArrayGetValueAtIndex", c_void_p, c_void_p, c_long)
_value = _function(_cf, "CFDictionaryGetValue", c_void_p, c_void_p, c_void_p)
_number = _function(_cf, "CFNumberGetValue", c_bool, c_void_p, c_long, c_void_p)
_release = _function(_cf, "CFRelease", None, c_void_p)
_window_list = _function(_cg, "CGWindowListCopyWindowInfo", c_void_p, c_uint32, c_uint32)
_to_rect = _function(_cg, "CGRectMakeWithDictionaryRepresentation", c_bool, c_void_p, POINTER(Rect))
_class = _function(_objc, "objc_getClass", c_void_p, c_char_p)
_selector = _function(_objc, "sel_registerName", c_void_p, c_char_p)
_pool_push = _function(_objc, "objc_autoreleasePoolPush", c_void_p)
_pool_pop = _function(_objc, "objc_autoreleasePoolPop", None, c_void_p)

NUMBER, LAYER, OWNER, ALPHA, BOUNDS = (_string(None, k, 0x08000100) for k in (
    b"kCGWindowNumber", b"kCGWindowLayer", b"kCGWindowOwnerPID", b"kCGWindowAlpha", b"kCGWindowBounds"))


def _send(obj, name, *args, result=c_void_p):
    """[obj name], every argument is an integer."""
    # Intel Macs return big structures through a separate function
    big = result is Rect and platform.machine() == "x86_64"
    address = ctypes.cast(_objc.objc_msgSend_stret if big else _objc.objc_msgSend, c_void_p).value
    call = ctypes.CFUNCTYPE(result, c_void_p, c_void_p, *[c_long] * len(args))(address)
    return call(obj, _selector(name.encode()), *args)


def prepare():
    pass


def setup_app(root):
    """No Dock icon, and stay in sight when the user switches between Spaces."""
    def setup():
        pool = _pool_push()
        app = _send(_class(b"NSApplication"), "sharedApplication")
        _send(app, "setActivationPolicy:", 1, result=c_bool)
        windows = _send(app, "windows")
        for i in range(_count(windows)):
            _send(_item(windows, i), "setCollectionBehavior:", 1, result=None)
        _pool_pop(pool)
    root.after(300, setup)


def overlay(win):
    """Borderless, always on top, see-through."""
    win.overrideredirect(True)
    win.attributes("-topmost", True)
    win.attributes("-transparent", True)


def beep():
    subprocess.Popen(["afplay", "/System/Library/Sounds/Glass.aiff"])


def already_running():
    global _lock                # stays open, and so locked, until the mascot quits
    _lock = open(DATA / ".lock", "w")
    try:
        fcntl.flock(_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return True
    return False


def ui_language():
    try:
        out = subprocess.run(["defaults", "read", "-g", "AppleLanguages"], capture_output=True, text=True, timeout=5).stdout
    except (OSError, subprocess.SubprocessError):
        return "en"
    first = re.search(r"[a-z]{2}", out)
    return {"ru": "ru", "uk": "ua"}.get(first[0] if first else "", "en")


_screens = (0.0, [])


def _monitors():
    """[(work area, whole monitor)], the main one first. Cocoa counts y from the bottom of the main screen."""
    global _screens
    if not _screens[1] or time.monotonic() - _screens[0] > 1:
        pool = _pool_push()
        screens = _send(_class(b"NSScreen"), "screens")
        rects = [[_send(_item(screens, i), name, result=Rect) for name in ("visibleFrame", "frame")]
                 for i in range(_count(screens))]
        _pool_pop(pool)
        if rects:
            height = rects[0][1].h
            _screens = (time.monotonic(), [tuple(
                (int(r.x), int(height - r.y - r.h), int(r.x + r.w), int(height - r.y)) for r in pair) for pair in rects])
    return _screens[1]


def monitor_at(x, y):
    """(work area, whole monitor) nearest to a point, each as left, top, right, bottom."""
    def distance(pair):
        left, top, right, bottom = pair[1]
        return max(left - x, 0, x - right + 1) ** 2 + max(top - y, 0, y - bottom + 1) ** 2
    return min(_monitors(), key=distance)


def _long(info, key):
    out, ref = c_long(), _value(info, key)
    return out.value if ref and _number(ref, 4, byref(out)) else 0       # 4 is a 64-bit integer


def _alpha(info):
    out, ref = c_double(1), _value(info, ALPHA)
    if ref:
        _number(ref, 13, byref(out))                                    # 13 is a double
    return out.value


def windows():
    """Visible windows of other programs from front to back: [(id, (left, top, right, bottom))]."""
    found = []
    listed = _window_list(1 | 16, 0)            # on screen, without the desktop itself
    if not listed:
        return found
    for i in range(_count(listed)):
        info, r = _item(listed, i), Rect()
        # layer 0 is ordinary windows: no menu bar, Dock or overlays
        if _long(info, LAYER) or _long(info, OWNER) == os.getpid() or _alpha(info) < 0.1:
            continue
        bounds = _value(info, BOUNDS)
        if bounds and _to_rect(bounds, byref(r)) and r.w >= 200 and r.h >= 100:
            found.append((_long(info, NUMBER), (int(r.x), int(r.y), int(r.x + r.w), int(r.y + r.h))))
    _release(listed)
    return found


def fullscreen_on(monitor):
    """True when a game or a video covers the given monitor."""
    x, y = (monitor[0] + monitor[2]) / 2, (monitor[1] + monitor[3]) / 2
    front = next((box for _, box in windows() if box[0] <= x < box[2] and box[1] <= y < box[3]), None)
    return front == monitor


def autostart_on():
    return AGENT.exists()


def set_autostart(on):
    if not on:
        AGENT.unlink(missing_ok=True)
        return
    command = [sys.executable] if FROZEN else [sys.executable, str(HERE / "pet.py")]
    AGENT.parent.mkdir(parents=True, exist_ok=True)
    log = str(DATA / "pet.log")
    AGENT.write_bytes(plistlib.dumps({
        "Label": AGENT.stem, "ProgramArguments": command, "WorkingDirectory": str(DATA),
        "RunAtLoad": True, "StandardOutPath": log, "StandardErrorPath": log}))
