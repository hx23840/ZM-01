"""Bench stress assumptions, separate random streams for each physical source."""

import math, numpy as np
from calibration import fit

DT = 0.005


class Errors:
    def __init__(self, c, measured=None):
        self.sensor = c["errors"] in ("sensor", "joint")
        self.motor = c["errors"] in ("motor", "joint")
        self.calibrated = c.get("calibrated", True)
        gen = [
            np.random.default_rng(s) for s in np.random.SeedSequence(c["rep"]).spawn(5)
        ]
        sensor, motor, bench, self.link, self.live = gen
        noise = c.get("scale", 1.0)
        self.noise = noise
        self.sigma = 8e-5 / math.sqrt(DT) * noise
        self.walk = 2.2e-6 * math.sqrt(DT) * noise
        # Independent ground-truth plant parameters, unavailable to the policy.
        self.scale = sensor.uniform(0.97, 1.03, 2)
        self.zero = np.r_[
            sensor.uniform(-0.003, 0.003, 3),
            sensor.uniform(-0.25, 0.25, 2),
            np.deg2rad(motor.uniform(-0.30, 0.30, 15)),
        ]
        sd = np.r_[
            np.full(3, self.sigma),
            np.full(2, 0.15 * noise),
            np.deg2rad(np.full(15, 0.05)),
        ]
        self.sigma_load = sd[3:5]
        if measured is None:
            self.cal = fit(bench.normal(self.zero, sd, (2000, 20)))
        else:
            self.cal = measured["calibration"]
            measured = measured["validation"]
            self.zero = np.array(measured["zero"])
            self.sigma = np.array(measured["std"][:3])
            self.sigma_load = np.array(measured["std"][3:5])
        self.trim = np.array(self.cal["zero"]) if self.calibrated else np.zeros(20)
        self.torque = motor.uniform(0.95, 1.0, 15)
        self.speed = motor.uniform(0.95, 1.05, 15)
        self.kp = motor.uniform(0.95, 1.05, 15)
        self.kd = motor.uniform(0.95, 1.05, 15)
        self.offset = self.zero[5:] - self.trim[5:]
        self.bias = np.zeros(3)
        self.dmin = 100
        self.dmax = 0

    def apply(self, s):
        if not self.motor:
            return
        s.rated *= self.torque
        s.stall *= self.torque
        s.free *= self.speed
        s.model.actuator_gainprm[:, 0] *= self.kp
        s.model.actuator_biasprm[:, 1] *= self.kp
        s.model.actuator_biasprm[:, 2] *= self.kd

    def feedback(self, loads, gyro):
        if not self.sensor:
            return loads, gyro
        z = self.live.standard_normal(8)
        self.bias += self.walk * z[:3]
        g = gyro + self.bias + self.sigma * z[3:6] + self.zero[:3] - self.trim[:3]
        f = (
            loads * self.scale
            + self.sigma_load * z[6:]
            + self.zero[3:5]
            - self.trim[3:5]
        )
        return np.maximum(0.0, f), g

    def delay(self, delay):
        d = delay + int(self.link.integers(-2, 3)) if self.motor else delay
        self.dmin = min(self.dmin, d)
        self.dmax = max(self.dmax, d)
        return d

    def stats(self):
        return dict(
            sensor=self.sensor,
            motor=self.motor,
            calibrated=self.calibrated,
            delays=[self.dmin, self.dmax],
            gyro_error_rad_s=(self.zero[:3] - self.trim[:3] + self.bias).tolist()
            if self.sensor
            else [],
            neutral_error_deg=np.rad2deg(self.offset).tolist() if self.motor else [],
            torque_ratio=self.torque.tolist() if self.motor else [],
            speed_ratio=self.speed.tolist() if self.motor else [],
            kp_ratio=self.kp.tolist() if self.motor else [],
            kd_ratio=self.kd.tolist() if self.motor else [],
        )
