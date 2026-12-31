import plistlib
import sys
import tempfile
import unittest
from unittest import mock
from datetime import date
from pathlib import Path

import desktop
import progress
import sprites
from desktop import ledges
from pet import Pet, season_hat
from texts import TEXTS


class PetTest(unittest.TestCase):
    def test_every_scene_draws_inside_the_grid(self):
        for name in sprites.SCENES:
            for frame in range(0, 300, 1):
                cells = sprites.draw(name, frame, (1.5, -1), "blue", ("wizard", "hardhat")[frame % 2])
                self.assertTrue(cells, name)
                for x, y, w, h, color in cells:
                    self.assertTrue(x >= 0 and y >= 0 and x + w <= sprites.W and y + h <= sprites.H and w > 0 and h > 0)
                    self.assertTrue(x * 2 == int(x * 2) and h * 2 == int(h * 2), "half steps only")
                    self.assertRegex(color, r"^#[0-9a-f]{6}$")

    def test_every_language_has_every_text(self):
        for lang, texts in TEXTS.items():
            self.assertEqual(set(texts), set(TEXTS["en"]), lang)
            for key in (*sprites.HATS, *sprites.PALETTES):
                self.assertIn(key, texts)

    def test_hard_hat(self):
        def hat(scene, chosen="crown", digging=True):
            pet = mock.Mock(config={"hat": chosen}, state={"digging": digging}, demo=False, level=20)
            return Pet.hat(pet, scene)
        self.assertEqual(hat("read"), "hardhat")
        self.assertEqual(hat("read", digging=False), "crown")
        self.assertEqual(hat("code"), "crown")
        self.assertIsNone(hat("read", chosen="none"))
        self.assertEqual([hat("failed"), hat("failed", "glasses"), hat("wait", "glasses")], ["crown", None, "glasses"])

    def test_failed_scene_turns_around(self):
        def eyes(frame):
            return [c for c in sprites.draw("failed", frame) if c[4] == sprites.EYE]
        self.assertEqual(eyes(0), [])
        self.assertEqual(eyes(46), eyes(59))
        self.assertEqual(sum(x + w / 2 for x, _, w, _, _ in eyes(59)) / len(eyes(59)), sprites.MID)

    def test_ledges(self):
        back, front = (1, (100, 300, 900, 800)), (2, (400, 200, 700, 600))
        wins = [front, back]
        self.assertEqual(ledges(wins, 150, 0), [(1, 300)])
        self.assertEqual(ledges(wins, 500, 0), [(2, 200)])          # the back one is covered here
        self.assertEqual(ledges([back, front], 500, 0), [(1, 300), (2, 200)])
        self.assertEqual(ledges(wins, 500, 250), [])                # no headroom
        self.assertEqual(ledges(wins, 1000, 0), [])

    @unittest.skipUnless(sys.platform == "win32", "Windows only")
    def test_launch_command(self):
        exe, args, _ = desktop.launch_command()
        self.assertTrue(exe.endswith("pythonw.exe") and args.endswith('pet.py"'))
        with mock.patch("desktop_win.FROZEN", True), mock.patch("sys.executable", r"C:\My Apps\VibecodingPet.exe"):
            self.assertEqual(desktop.launch_command(), (r"C:\My Apps\VibecodingPet.exe", "", r"C:\My Apps"))

    def test_desktop(self):
        area, monitor = desktop.monitor_at(0, 0)
        self.assertTrue(monitor[0] <= area[0] < area[2] <= monitor[2] and monitor[1] <= area[1] < area[3] <= monitor[3])
        self.assertEqual(desktop.monitor_at(-99999, 5)[1][0], min(desktop.monitor_at(x, 5)[1][0] for x in (-99999, 0, 99999)))
        for _, (left, top, right, bottom) in desktop.windows():
            self.assertTrue(right - left >= 200 and bottom - top >= 100)
        self.assertIsInstance(desktop.fullscreen_on(monitor), bool)
        self.assertIn(desktop.ui_language(), TEXTS)

    @unittest.skipUnless(sys.platform == "darwin", "macOS only")
    def test_launch_agent(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch("desktop_mac.AGENT", Path(tmp) / "LaunchAgents/pet.plist"):
            self.assertFalse(desktop.autostart_on())
            desktop.set_autostart(True)
            self.assertTrue(desktop.autostart_on())
            args = plistlib.loads((Path(tmp) / "LaunchAgents/pet.plist").read_bytes())["ProgramArguments"]
            self.assertTrue(all(Path(a).exists() for a in args) and args[1].endswith("pet.py"))
            desktop.set_autostart(False)
            desktop.set_autostart(False)
            self.assertFalse(desktop.autostart_on())

    def test_levels(self):
        self.assertEqual([progress.level(x) for x in (0, 4999, 5000, 19999, 20000, 180000)], [1, 1, 2, 2, 3, 7])

    def test_season(self):
        self.assertEqual([season_hat(date(2026, *d)) for d in ((12, 14), (12, 15), (1, 10), (1, 11), (7, 1))],
                         [None, "santa", "santa", None, None])


if __name__ == "__main__":
    unittest.main()
