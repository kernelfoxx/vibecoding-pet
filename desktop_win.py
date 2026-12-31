"""The Windows side of desktop.py."""

import ctypes
import os
import subprocess
import sys
import winsound
from ctypes import wintypes
from pathlib import Path

HERE = Path(__file__).resolve().parent
FROZEN = getattr(sys, "frozen", False)          # running as the built .exe
# the .exe unpacks into a temporary folder, so its settings live in the user's profile
DATA = Path(os.environ["LOCALAPPDATA"]) / "VibecodingPet" if FROZEN else HERE
CLEAR = "#010203"               # this color is transparent, clicks go through it
FONT, BIG, SMALL = "Segoe UI", 11, 9
MENU_CLICKS = ("<Button-3>",)
POLL_HOVER = False
user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
dwmapi = ctypes.WinDLL("dwmapi")


class MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT),
                ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]


ENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
user32.EnumWindows.argtypes = [ENUMPROC, wintypes.LPARAM]
user32.MonitorFromPoint.argtypes = [wintypes.POINT, wintypes.DWORD]
user32.MonitorFromPoint.restype = wintypes.HMONITOR
user32.GetMonitorInfoW.argtypes = [wintypes.HMONITOR, ctypes.POINTER(MONITORINFO)]
user32.GetForegroundWindow.restype = wintypes.HWND
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.IsWindowVisible.argtypes = user32.IsIconic.argtypes = [wintypes.HWND]
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
dwmapi.DwmGetWindowAttribute.argtypes = [wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]

SHELL = {"Progman", "WorkerW", "Shell_TrayWnd", "Shell_SecondaryTrayWnd", "Windows.UI.Core.CoreWindow"}


def _box(r):
    return r.left, r.top, r.right, r.bottom


def _class(hwnd):
    name = ctypes.create_unicode_buffer(64)
    user32.GetClassNameW(hwnd, name, 64)
    return name.value


def prepare():
    ctypes.windll.shcore.SetProcessDpiAwareness(1)


def setup_app(root):
    pass


def overlay(win):
    """Borderless, always on top, see-through."""
    win.overrideredirect(True)
    win.attributes("-topmost", True, "-transparentcolor", CLEAR)


def beep():
    winsound.MessageBeep(winsound.MB_OK)


def already_running():
    kernel32.CreateMutexW(None, False, "vibecoding-pet")
    return ctypes.get_last_error() == 183       # ERROR_ALREADY_EXISTS


def ui_language():
    return {0x19: "ru", 0x22: "ua"}.get(kernel32.GetUserDefaultUILanguage() & 0x3FF, "en")


def monitor_at(x, y):
    """(work area, whole monitor) nearest to a point, each as left, top, right, bottom."""
    info = MONITORINFO(cbSize=ctypes.sizeof(MONITORINFO))
    user32.GetMonitorInfoW(user32.MonitorFromPoint(wintypes.POINT(int(x), int(y)), 2), ctypes.byref(info))
    return _box(info.rcWork), _box(info.rcMonitor)


def fullscreen_on(monitor):
    """True when a game or a video covers the given monitor."""
    hwnd = user32.GetForegroundWindow()
    if not hwnd or _class(hwnd) in SHELL:       # the desktop itself, the Start menu
        return False
    r = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    return _box(r) == monitor


def windows():
    """Visible windows of other programs from front to back: [(id, (left, top, right, bottom))]."""
    found = []

    def visit(hwnd, _):
        if not user32.IsWindowVisible(hwnd) or user32.IsIconic(hwnd):
            return True
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if pid.value == os.getpid() or user32.GetWindowLongW(hwnd, -20) & 0x20:     # ours, or a click-through overlay
            return True
        cloaked = ctypes.c_int()                # hidden store apps, other virtual desktops
        dwmapi.DwmGetWindowAttribute(hwnd, 14, ctypes.byref(cloaked), 4)
        r = wintypes.RECT()
        if cloaked.value or dwmapi.DwmGetWindowAttribute(hwnd, 9, ctypes.byref(r), ctypes.sizeof(r)):
            return True
        if r.right - r.left >= 200 and r.bottom - r.top >= 100 and _class(hwnd) not in SHELL:
            found.append((hwnd, _box(r)))
        return True

    user32.EnumWindows(ENUMPROC(visit), 0)
    return found


def startup_link():
    return Path(os.environ["APPDATA"]) / "Microsoft/Windows/Start Menu/Programs/Startup/Vibecoding Pet.lnk"


def autostart_on():
    return startup_link().exists()


def launch_command():
    """(program, arguments, working folder) that start the mascot without a console."""
    if FROZEN:
        exe = Path(sys.executable)
        return str(exe), "", str(exe.parent)
    return str(Path(sys.executable).with_name("pythonw.exe")), f'"{HERE / "pet.py"}"', str(HERE)


def set_autostart(on):
    link = startup_link()
    if not on:
        link.unlink(missing_ok=True)
        return
    exe, args, folder = launch_command()
    env = {**os.environ, "PET_LINK": str(link), "PET_EXE": exe, "PET_ARGS": args, "PET_DIR": folder}
    script = ("$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:PET_LINK);"
              "$s.TargetPath=$env:PET_EXE;$s.Arguments=[string]$env:PET_ARGS;"
              "$s.WorkingDirectory=$env:PET_DIR;$s.Save()")
    subprocess.run(["powershell", "-NoProfile", "-Command", script], env=env, creationflags=0x08000000, check=False)
