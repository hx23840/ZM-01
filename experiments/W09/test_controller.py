"""Deterministic state-machine checks, with synthetic sensors and no MuJoCo terrain values."""
import unittest
import numpy as np
from controller import Walker


class TestWalker(unittest.TestCase):
    def setUp(self):
        self.control = Walker()
        self.zero = np.zeros(3)

    def settle(self, touch=710, pitch=0.1, roll=0.1):
        w = self.control
        w.change("Settle")
        w.touch = touch
        w.pmax = pitch
        w.rmax = roll
        w.go = True
        for i in range(4):
            w.update([13.0, 14.0], self.zero)
        self.assertEqual(w.phase, "Shift")

    def test_reentry(self):
        w = self.control
        self.settle(touch=680)
        self.assertEqual((w.cautious, w.stride, w.transfer), (True, 0.028, 1.0))
        self.settle()
        self.settle()
        self.assertTrue(w.cautious)
        self.settle(pitch=0.19)  # deadband breaks the consecutive-quiet count
        self.assertEqual(w.quiet, 0)
        self.settle()
        self.settle()
        self.assertTrue(w.cautious)
        self.settle()
        self.assertEqual((w.cautious, w.stride, w.transfer), (False, 0.032, 0.9))
        self.settle(roll=0.4)
        self.assertEqual([e["to"] for e in w.events_log], ["short", "normal", "short"])

    def test_guard(self):
        w = self.control
        w.change("Settle")
        w.touch = 640
        for _ in range(80):
            w.update([0.0, 27.0], self.zero)
        self.assertFalse(w.cautious)
        self.assertFalse(w.events_log)
        for _ in range(4):
            w.update([13.0, 14.0], self.zero)
        self.assertTrue(w.cautious)

    def test_no_release_on_timeout(self):
        w = self.control
        w.change("Settle")
        w.touch = 650
        for _ in range(101):
            w.update([27.0, 0.0], self.zero)
        self.assertEqual(w.error, "Unstable landing")
        self.assertFalse(w.events_log)

    def test_pitch_trigger(self):
        self.settle(pitch=0.25)
        self.assertTrue(self.control.cautious)

    def test_switch_disabled(self):
        self.control = Walker(switching=False)
        self.settle(touch=640, pitch=0.27)
        self.assertFalse(self.control.cautious)

    def test_latch_only_after_landing(self):
        w = self.control
        w.change("Swing")
        w.start = 0.0
        for _ in range(60):
            w.update([0.0, 27.0], np.array([0.45, 0.35, 0.0]))
        self.assertEqual(w.phase, "Swing")
        self.assertEqual(w.stride, 0.032)
        self.assertFalse(w.events_log)


if __name__ == "__main__":
    unittest.main()
