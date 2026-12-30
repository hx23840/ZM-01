from pathlib import Path
import sys, math

ROOT = Path(__file__).resolve().parent
sys.path.insert(1, str(ROOT.parent / "W09"))
from controller import Walker, smooth


def bound(x, m):
    return max(-m, min(m, x))


class Adaptive(Walker):
    """No preview or pose input. Angles are radians, user-facing offsets in mm."""

    def __init__(
        self,
        sway=34,
        heading=2.0,
        track=0.28,
        retreat=12,
        relief=0.96,
        impact=0.015,
        cap=2.6,
        **kw,
    ):
        super().__init__(roll_gain=0.11, **kw)
        self.sway = sway * 0.001
        self.heading = heading
        self.track = track
        self.retreat = retreat
        self.alarm = None
        self.impact = impact
        self.relief = relief
        self.z = 0.0
        self.cap = cap
        self.turn = self.side = self.dx = self.dy = self.i = 0
        self.roll = self.pitch = self.yaw = self.cross = 0.0
        # W08 solves the left and right chain once per update, in that order.
        ik = self.inverse

        def place(x, y, z):
            self.i = 1 - self.i
            sign = 2 * self.i - 1
            return ik(
                x + sign * self.dx,
                y + sign * self.dy,
                z + (self.z if self.land == 1 - self.i else 0),
            )

        self.inverse = place

    def update(self, load, gyro):
        # ZYX strapdown propagation with initial attitude zero. No bias correction.
        p, q, r = gyro
        s, c = math.sin(self.roll), math.cos(self.roll)
        w = (q * s + r * c) / math.cos(self.pitch)
        self.yaw += 0.005 * w
        self.roll += 0.005 * (p + math.sin(self.pitch) * w)
        self.pitch += 0.005 * (q * c - r * s)
        t = self.age * 0.005
        # On outward tilt, ease the lateral shift and shorten the descending leg.
        if self.phase == "Swing":
            self.land = self.leg
            if (
                self.alarm is None
                and (2 * self.leg - 1) * self.roll > 0.030
                and t > 0.18
            ):
                self.alarm = self.ms
        if self.alarm is not None and self.phase in ("Swing", "Settle"):
            self.y = (2 * self.land - 1) * (
                self.sway - self.retreat * 0.001 * smooth((self.ms - self.alarm) / 420)
            )
        else:
            self.alarm = None
        if self.phase in ("Swing", "Settle"):
            blend = smooth((t - 0.40) / 0.22) if self.phase == "Swing" else 1.0
            self.z = (
                0
                if self.alarm is None
                else 0.066
                * self.relief
                * max(0, (2 * self.land - 1) * self.roll - 0.015)
                * blend
            )
        else:
            self.z = max(0, self.z - 0.00006)
            self.land = 1 - self.leg
        # Ramp opposite fore-aft offsets in double support, release during swing.
        if self.phase == "Shift":
            self.dx = self.turn * 0.001 * smooth(t / self.transfer)
            self.dy = (
                (2 * self.leg - 1)
                * self.side
                * 0.0005
                * (1 - smooth(t / self.transfer))
            )
        elif self.phase == "Swing":
            self.dx = self.turn * 0.001 * (1 - smooth((t - 0.09) / 0.50))
            self.dy = (
                (1 - 2 * self.leg) * self.side * 0.0005 * smooth((t - 0.09) / 0.50)
            )
        elif self.phase == "Center":
            self.dx = 0
            self.dy = (
                (2 * self.leg - 1)
                * self.side
                * 0.0005
                * (1 - smooth(t / self.transfer))
            )
        old = self.phase
        cmd = super().update(load, gyro)
        if old == "Settle" and old != self.phase:
            # A step model, not measured lateral position. Slip accumulates unobserved.
            self.cross += self.stride * 1000 * self.yaw + 0.72 * self.side
            self.history[-1].update(
                yaw=math.degrees(self.yaw),
                cross=self.cross,
                turn=self.turn,
                side=self.side,
            )
        if old != self.phase and self.phase == "Shift":
            self.turn = bound(-self.heading * math.degrees(self.yaw), self.cap)
        if old != self.phase and self.phase == "Swing":
            self.side = (
                bound(-self.track * self.cross - 1000 * self.stride * self.yaw, 2.5)
                if self.track
                else 0.0
            )
        # Extra ankle damping only on the fast part of a pitch excursion.
        v = self.rate[1]
        if abs(v) > 0.42:
            cmd[[3, 8]] += self.impact * math.copysign(abs(v) - 0.42, v)
        return cmd
