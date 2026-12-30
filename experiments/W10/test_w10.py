import unittest
import math
import numpy as np
from run import cases, field
from trials import Rig, Adaptive, mj


class W10(unittest.TestCase):
    def test_unique(self):
        items = list(cases())
        self.assertEqual(len(items), len(set(c["name"] for c in items)))
        self.assertTrue(all("tune" not in c for c in items if c["group"] != "ablation"))

    def test_symmetric_gyro(self):
        a, b = Adaptive(), Adaptive()
        for c, k in ((a, 1), (b, -1)):
            for _ in range(200):
                c.update(np.array([13.0, 13.0]), np.array([0.0, 0.0, k * 0.1]))
            c.go = True
            c.update(np.array([13.0, 13.0]), np.zeros(3))
        self.assertAlmostEqual(a.yaw, 0.1)
        self.assertEqual((a.turn, b.turn), (-2.6, 2.6))

    def test_no_steering_at_rest(self):
        c = Adaptive()
        for _ in range(200):
            c.update(np.array([13.0, 13.0]), np.zeros(3))
        self.assertEqual((c.turn, c.side, c.cross, c.alarm), (0, 0, 0, None))

    def test_reflex_mirrored(self):
        for leg in (0, 1):
            c = Adaptive()
            c.leg = leg
            c.change("Swing")
            c.start = 0
            c.age = 130
            c.roll = (2 * leg - 1) * 0.05
            c.update(
                np.array([0.0, 27.0]) if leg == 0 else np.array([27.0, 0.0]),
                np.zeros(3),
            )
            self.assertAlmostEqual(c.z, 0.066 * 0.96 * 0.035)
            self.assertIsNotNone(c.alarm)

    def test_pitch_deadband(self):
        for v in (-0.55, -0.4, 0, 0.4, 0.55):
            a, b = Adaptive(), Adaptive(impact=0)
            for g in [a, b]:
                g.rate[1] = v
            args = np.ones(2) * 13, np.array([0.0, v, 0.0])
            diff = a.update(*args) - b.update(*args)
            self.assertAlmostEqual(
                diff[3], 0.015 * math.copysign(max(0, abs(v) - 0.42), v)
            )
            self.assertAlmostEqual(diff[3], diff[8])
            self.assertFalse(np.delete(diff, [3, 8]).any())

    def test_exact_top_edges(self):
        for tag in ("saw", "varied", "wave"):
            c = field(tag, 130, 35)
            s = Rig(c)
            self.assertEqual(s.model.nu, 15)
            self.assertLess(s.model.geom("floor").pos[2], -0.002)
            for i in range(12):
                g = s.model.geom("panel" + str(i))
                rot = np.empty(9)
                mj.mju_quat2Mat(rot, g.quat)
                for k in (0, 1):
                    edge = g.pos + rot.reshape(3, 3) @ np.array(
                        [(2 * k - 1) * g.size[0], 0, g.size[2]]
                    )
                    np.testing.assert_allclose(
                        edge * 1000,
                        [130 + 35 * (i + k), 0, c["profile"][i + k]],
                        atol=1e-6,
                    )

    def test_no_pose_or_disturbance_preview(self):
        s = Rig(field("wave", 120, 45))
        t = Rig(dict(name="level"))
        for sim in [s, t]:
            sim.advance(300)
        np.testing.assert_allclose(s.data.ctrl, t.data.ctrl, atol=1e-12)
        self.assertEqual(s.data.sensordata.size, 5)


if __name__ == "__main__":
    unittest.main()
