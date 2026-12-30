"""Stress simulation. Only the feedback endpoint receives corrupt observations."""

from balance import Balance, ROOT
from trials import Rig, trial, shove as shove, deg
from errors import Errors
import csv, json, numpy as np

OUT = ROOT / "results"


class Platform(Rig):
    def __init__(self, c, measured=None):
        super().__init__(c)
        if not c.get("reference"):
            self.gait = Balance(**c.get("balance", {}))
        self.errors = Errors(c, measured) if c.get("errors") else None
        if "source_start" in c:
            if measured is None:
                raise ValueError("Replay needs the original VN-100 series")
            self.errors = measured
        if self.errors:
            self.errors.apply(self)
        self.truth = np.zeros(2)

    def feedback(self):
        load, gyro = super().feedback()
        self.truth += 0.2 * (gyro[:2] - self.truth)
        if self.errors:
            return self.errors.feedback(load, gyro)
        return load, gyro

    def delivery(self, delay):
        return self.tick + (self.errors.delay(delay) if self.errors else delay)

    def drive(self):
        super().drive()
        # The plant has a physical zero error and a separate trim register.
        if self.errors and self.errors.motor:
            self.data.ctrl[:] += self.errors.offset

    def observe(self):
        # W09 recovery scoring must use noise-free filtered gyro, never the noisy estimate.
        c = self.gait
        rate = c.rate
        c.rate = self.truth
        super().observe()
        c.rate = rate


def evaluate(c, write=True, measured=None):
    s = Platform(c, measured)
    r = trial(c, s)
    d = s.data
    m = s.model
    if getattr(s.gait, "catches", []):
        r["catches"] = s.gait.catches
    if s.errors:
        r["deviations"] = s.errors.stats()
    r.update(
        modes=s.gait.events_log,
        history=s.gait.history,
        landings=s.rows,
        contacts=sorted(m.geom(i).name for i in s.contacts),
        y_mm=round(float(d.qpos[1]) * 1000, 3),
        yaw_deg=round(deg(d), 4),
        peak_yaw_deg=round(max(s.yaw_peak, abs(deg(d))), 4),
        max_mid_mm=round(float(s.mid_peak), 3),
        slip_mm=max([i["slip_mm"] for i in s.steps] + [0]),
        relief_mm=round(s.relief_mm, 3),
        top_mm=round(s.top * 1000, 3),
    )
    ok = r["clean"]
    if s.obstacles:
        end = (
            c["start"] + c["dx"] * (len(c["profile"]) - 1)
            if "profile" in c
            else max(c["centers"]) + c.get("width", 10) / 2
        )
        rear = min(
            d.geom_xpos[i, 0] - abs(d.geom_xmat[i, :3]) @ m.geom_size[i]
            for i in s.soles
        )
        r["past_mm"] = round(float(rear * 1000) - end, 3)
        ok = ok and s.ridge and r["past_mm"] > 0
    if s.pulse:
        r.update(start_ms=s.began, force_ms=s.on_ms, recovery_ms=s.recovery)
        ok = (
            ok
            and s.on_ms == s.pulse[-1]
            and s.recovery is not None
            and s.recovery <= 2500
            and r["valid"] - s.pulse[1] >= 3
        )
    r["walk_ok"] = bool(ok)
    if c.get("lane"):
        ok = (
            ok
            and abs(r["y_mm"]) <= 10
            and abs(r["yaw_deg"]) <= 1
            and r["peak_yaw_deg"] <= 5
            and r["max_mid_mm"] <= 15
        )
    r["pass"] = bool(ok)
    if write:
        OUT.mkdir(exist_ok=True)
        (OUT / (c["name"] + ".json")).write_text(
            json.dumps(r, indent=1, allow_nan=False) + "\n"
        )
        if s.path:
            with (OUT / (c["name"] + ".csv")).open("w", newline="") as f:
                a = csv.writer(f, lineterminator="\n")
                a.writerow(
                    "ms step phase short x_mm y_mm foot_mid_mm yaw_deg estimate_deg left_N right_N fx_N fy_N relief_mm left_x_mm right_x_mm".split()
                )
                a.writerows(s.path)
    print(
        c["name"],
        r["pass"],
        r["valid"],
        r["fault"],
        r["slip_mm"],
        r["tilt_deg"],
        r["limit_ms"],
        r["y_mm"],
        r["yaw_deg"],
        r["peak_yaw_deg"],
        r["max_mid_mm"],
        r.get("recovery_ms"),
        flush=True,
    )
    return r
