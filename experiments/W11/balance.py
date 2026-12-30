"""W11 isolated controller extensions."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(1, str(ROOT.parent / "W10"))
from walker import Adaptive, smooth


class Balance(Adaptive):
    def __init__(
        self,
        zmax=6,
        hump=2,
        duration=280,
        rough=6,
        short=24,
        drift=0.0,
        catch=True,
        catch_cap=7.5,
        **kw,
    ):
        super().__init__(**kw)
        self.catch = catch
        self.catch_cap = catch_cap * 0.001
        self.fast = None
        self.catches = []
        self.hump = hump
        self.rough = rough
        self.duration = duration
        self.short = short
        self.drift = drift
        self.zmax = zmax * 0.001
        prev = self.inverse

        def limit(x, y, z):
            self.z = min(self.z, self.catch_cap if self.fast is not None else self.zmax)
            if self.phase == "Swing":
                u = self.age * 5
                y -= (
                    (2 * self.leg - 1)
                    * (self.rough if self.cautious else self.hump)
                    * 0.001
                    * smooth(u / (280 if self.cautious else self.duration))
                    * smooth((780 - u) / 260)
                )
            return prev(x, y, z)

        self.inverse = limit

    def update(self, load, gyro):
        phase = self.phase
        # Speed up the swing reference, never the physics or the contact timers.
        # The direction must agree in attitude and angular rate.
        if phase == "Swing" and self.age <= 1:
            self.fast = None
        sign = 2 * self.leg - 1
        if phase == "Swing" and self.catch:
            if (
                self.fast is None
                and sign * self.roll > 0.018
                and sign * self.rate[0] > 0.36
            ):
                self.fast = self.ms
                self.catches.append([self.ms, self.leg, self.age * 5])
            if self.fast is not None and self.age < 155:
                self.age += (
                    2.0
                    * smooth((self.ms - self.fast) / 125)
                    * smooth((780 - self.age * 5) / 120)
                )
        cmd = super().update(load, gyro)
        if phase == "Settle" and self.phase != "Settle":
            self.cross += self.drift
        if self.cautious:
            self.stride = 0.001 * self.short
        return cmd
