"""Sensor-only ZM-01 gait scheduling. SI targets, 5 ms sensor updates."""
from pathlib import Path
import sys, math
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "W08"))
from robot import Controller
from walk import smooth


class Walker(Controller):
    def __init__(
        self, *, switching=True, bias_mm=16.0, raise_mm=5.0, pitch_gain=0.0, roll_gain=0.085
    ):
        super().__init__(dict(arm=8, gait=[900, 780, 32, 32, 14], roll_damping=roll_gain))
        self.pitch_gain = pitch_gain
        self.bias = bias_mm * 0.001
        self.rise = raise_mm * 0.001
        self.switching = switching
        self.ms = self.quiet = self.touch = 0
        solve = self.inverse
        # A slightly taller stance reduces knee flexion and required support torque.
        self.inverse = lambda x, y, z: solve(x, y, z - self.rise * smooth(self.ms / 800))
        self.cautious = False
        self.history = []
        self.events_log = []
        self.pmax = self.rmax = 0.0

    def update(self, load, gyro):
        # The sole center is 16 mm ahead of the ankle. Ramp rather than jump at startup.
        self.forward = self.bias * smooth(self.ms / 800)
        old, leg, age = self.phase, self.leg, self.age * 5
        q = super().update(load, gyro)
        q[[3, 8]] += min(0.055, max(-0.055, self.pitch_gain * self.rate[1]))
        # Use a fixed arm normalization, so switching stride cannot jump the arms.
        swing = self.arm * (self.foot[0] - self.foot[1]) / 0.032
        q[10] = math.radians(7) + swing
        q[12] = math.radians(7) - swing
        self.pmax = max(self.pmax, abs(float(self.rate[1])))
        self.rmax = max(self.rmax, abs(float(self.rate[0])))
        if old == "Swing" and age > self.swing * 650 and load[leg] > 1 and not self.touch:
            self.touch = age
        if old == "Settle" and self.phase != "Settle":
            # Evaluate only on accepted double support. No preview, terrain label or push signal.
            alert = 0 < self.touch < 700 or self.pmax > 0.205 or self.rmax > 0.32
            quiet = self.touch >= 700 and self.pmax < 0.18 and self.rmax < 0.30
            self.quiet = self.quiet + 1 if quiet else 0
            info = dict(
                ms=self.ms,
                step=self.events,
                short=self.cautious,
                touch_ms=self.touch,
                settle_ms=age,
                roll=round(self.rmax, 5),
                pitch=round(self.pmax, 5),
                alert=bool(alert),
                quiet=self.quiet,
            )
            self.history.append(info)
            desired = bool(self.switching and (alert or self.cautious and self.quiet < 3))
            if desired != self.cautious:
                self.events_log.append(dict(info, to="short" if desired else "normal"))
                self.cautious = desired
                self.transfer, self.stride = (1.0, 0.028) if desired else (0.90, 0.032)
            self.pmax = self.rmax = 0.0
            self.touch = 0
        self.ms += 5
        return q
