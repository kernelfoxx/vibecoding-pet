"""Everything that depends on the system: monitors, other windows, startup, the single-copy lock."""

import sys

if sys.platform == "darwin":
    from desktop_mac import *       # noqa: F403
elif sys.platform == "win32":
    from desktop_win import *       # noqa: F403
else:
    raise SystemExit("Vibecoding Pet works on Windows and macOS")


def ledges(wins, x, min_top):
    """Window tops one can stand on at x: [(id, y)]. Skips tops covered by a window in front."""
    out = []
    for n, (hwnd, (left, top, right, _)) in enumerate(wins):
        if left <= x <= right and top >= min_top and not any(
                l <= x <= r and t <= top < b for _, (l, t, r, b) in wins[:n]):
            out.append((hwnd, top))
    return out
