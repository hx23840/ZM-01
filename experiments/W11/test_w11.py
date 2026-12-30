import unittest
import numpy as np
from calibration import fit
from errors import DT, Errors
from w11_scenarios import cases
from platform_test import Platform, Balance


def stress(mode="joint", seed=23, trim=True):
    return dict(errors=mode, rep=seed, calibrated=trim)


class Tests(unittest.TestCase):
    def test_isolated_sources(self):
        z = np.zeros(3)
        l = np.ones(2)
        a = Errors(stress("sensor"))
        b = Errors(stress())
        for _ in range(40):
            b.delay(25)
            for x, y in zip(a.feedback(l, z), b.feedback(l, z)):
                np.testing.assert_array_equal(x, y)

    def test_stress_does_not_raise_torque(self):
        a = Platform(dict(name="a"))
        b = Platform(dict(name="b", **stress()))
        self.assertTrue(np.all(b.rated <= a.rated))
        self.assertFalse(np.array_equal(a.free, b.free))
        m = b.model
        np.testing.assert_array_equal(
            m.actuator_gainprm[:, 0], -m.actuator_biasprm[:, 1]
        )

    def test_time_and_truth(self):
        a = Platform(dict(name="a", **stress()))
        d = a.data
        raw = d.sensordata.copy()
        _, w = a.feedback()
        self.assertFalse(np.array_equal(w, raw[2:]))
        np.testing.assert_array_equal(d.sensordata, raw)
        a.advance(350)
        self.assertEqual(a.errors.stats()["delays"], [23, 27])
        self.assertFalse(np.array_equal(a.gait.rate, a.truth))

    def test_same_plant(self):
        a, b = Errors(stress()), Errors(stress(trim=False))
        for key in ["zero", "kp", "kd", "torque", "speed"]:
            np.testing.assert_array_equal(getattr(a, key), getattr(b, key))
        self.assertLess(np.max(abs(a.offset)), np.max(abs(b.offset)))
        self.assertFalse(np.array_equal(a.trim, a.zero))

    def test_calibration_rejects_bad(self):
        for data in [
            np.ones((399, 20)),
            np.ones((500, 19)),
            np.full((400, 20), np.nan),
            np.ones((400, 20)),
        ]:
            with self.assertRaises(ValueError):
                fit(data)

    def test_calibration_split(self):
        a = np.zeros((400, 20))
        b = a.copy()
        b[:, 5:] = 0.001
        e = Errors(stress(), dict(calibration=fit(a), validation=fit(b)))
        np.testing.assert_allclose(e.offset, 0.001)

    def test_stationary_discretization(self):
        a = Errors(stress())
        self.assertAlmostEqual(a.walk / np.sqrt(DT), 2.2e-6)
        self.assertAlmostEqual(a.sigma * np.sqrt(DT), 8e-5)
        self.assertTrue(np.all(a.feedback(np.zeros(2), np.zeros(3))[0] >= 0))

    def test_nominal_and_short(self):
        g = Balance()
        self.assertEqual(g.stride, 0.032)
        g.cautious = True
        g.update(np.ones(2) * 13, np.zeros(3))
        self.assertEqual(g.stride, 0.024)
        g.z = 0.021
        g.update(np.ones(2) * 13, np.zeros(3))
        self.assertLessEqual(g.z, 0.006)

    def test_unique_cases(self):
        items = list(cases())
        self.assertEqual(len(items), len(set(c["name"] for c in items)))
        self.assertTrue(
            all(c["group"] in ("slow", "cap") for c in items if "balance" in c)
        )

    def test_catch_direction_and_reset(self):
        for leg in (0, 1):
            for direction in (1, -1):
                g = Balance()
                g.start = 0.0
                g.leg = leg
                g.phase = "Swing"
                g.age = 50
                sign = 2 * leg - 1
                g.roll = 0.02 * sign
                g.rate[0] = 0.4 * sign * direction
                g.update(np.zeros(2), np.zeros(3))
                self.assertEqual(len(g.catches), int(direction > 0))
                self.assertEqual(g.ms, 5)
                g.age = 1
                g.rate[0] = 0
                g.update(np.zeros(2), np.zeros(3))
                self.assertIsNone(g.fast)


if __name__ == "__main__":
    unittest.main()
