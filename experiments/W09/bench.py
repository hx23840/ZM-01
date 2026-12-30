"""Use W08 contacts, drive limits, stop checks and torque/speed model without resets."""
from controller import Walker, ROOT
from robot import Robot, trial
import json, math
from concurrent.futures import ProcessPoolExecutor

OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)


class TestRobot(Robot):
    def __init__(self, c):
        super().__init__(c)
        if not c.get("baseline"):
            self.gait = Walker(**c.get("policy", {}))
        self.pulse = c.get("pulse")
        self.began = self.ended = self.recovery = None
        self.good = self.on_ms = 0
        self.series = []
        self.seen_at = {}
        self.part = self.model.body("base").id

    def drive(self):
        super().drive()
        if not self.pulse:
            return
        phase, step, delay, fx, fy, duration = self.pulse
        c = self.gait
        if (
            self.began is None
            and c.phase == phase
            and c.events == step
            and (c.age - 1) * 5 >= delay
        ):
            self.began = self.tick
            self.ended = self.tick + duration
        if self.began is not None and self.tick < self.ended:
            self.data.xfrc_applied[self.part, :2] = [fx, fy]
            self.on_ms += 1
        else:
            self.data.xfrc_applied[self.part, :2] = 0.0

    def observe(self):
        super().observe()
        if len(self.contacts) > len(self.seen_at):
            for i in self.contacts:
                self.seen_at.setdefault(str(i), self.tick)
        if self.tick % 5:
            return
        c, d = self.gait, self.data
        tilt = math.degrees(math.acos(max(-1.0, min(1.0, float(d.xmat[self.part, 8])))))
        if self.ended is not None and self.tick > self.ended and self.recovery is None:
            good = (
                c.events > self.pulse[1]
                and tilt < 3
                and max(abs(c.rate)) < 0.15
                and min(d.sensordata[:2]) > 1
            )
            self.good = self.good + 5 if good else 0
            if self.good >= 100:
                self.recovery = self.tick - self.ended
        if self.tick % 20 == 0 and self.cfg.get("save"):
            self.series.append(
                [
                    self.tick,
                    c.events,
                    c.phase,
                    int(getattr(c, "cautious", False)),
                    *d.qpos[:3],
                    tilt,
                    *d.sensordata[:2],
                    *c.rate,
                    *d.xfrc_applied[self.part, :2],
                    *d.geom_xpos[self.soles, 0],
                    max(abs(d.actuator_force)),
                ]
            )


def simulate(c, write=True):
    s = TestRobot(c)
    r = trial(c, s)
    r["modes"] = getattr(s.gait, "events_log", [])
    r["history"] = getattr(s.gait, "history", [])
    r["first_contact_ms"] = s.seen_at
    r["max_slip_mm"] = max([t["slip_mm"] for t in s.steps] + [0])
    r["lateral_mm"] = round(float(s.data.qpos[1]) * 1000, 3)
    passes = r["clean"]
    if c.get("mode") == "ridge":
        d, m = s.data, s.model
        rear = min(d.geom_xpos[i, 0] - abs(d.geom_xmat[i, :3]) @ m.geom_size[i] for i in s.soles)
        r["past_mm"] = round(float(rear * 1000) - max(c["centers"]) - c.get("width", 10) / 2, 3)
        passes = passes and s.ridge and r["past_mm"] > 0
    if s.pulse:
        r.update(start_ms=s.began, force_ms=s.on_ms, recovery_ms=s.recovery)
        passes = (
            passes
            and s.on_ms == s.pulse[-1]
            and s.recovery is not None
            and s.recovery <= 2500
            and r["valid"] - s.pulse[1] >= 3
        )
    r["pass"] = bool(passes)
    if write:
        (OUT / (c["name"] + ".json")).write_text(json.dumps(r, indent=1) + "\n")
        if s.series:
            import csv

            with (OUT / (c["name"] + ".csv")).open("w", newline="") as out:
                a = csv.writer(out)
                a.writerow(
                    "ms step phase short x_m y_m z_m tilt_deg left_N right_N roll_rad_s pitch_rad_s fx_N fy_N left_x_m right_x_m peak_Nm".split()
                )
                for line in s.series:
                    a.writerow(line[:4] + [round(float(x), 6) for x in line[4:]])
    print(
        c["name"],
        r["pass"],
        r["valid"],
        r["x_mm"],
        r["tilt_deg"],
        r["peak_Nm"],
        r["max_slip_mm"],
        r.get("recovery_ms"),
        r["fault"],
        [x["step"] for x in r["modes"]],
        flush=True,
    )
    return r


def ridge(x, **kw):
    base = dict(name="ridge_" + str(x), arm=8, mode="ridge", centers=[x], height=2, bouts=[10])
    return dict(base, **kw)


def shove(label, mag, phase="Swing", delay=260, step=2, **kw):
    x, y = {"F": (1, 0), "B": (-1, 0), "L": (0, 1), "R": (0, -1)}[label]
    return dict(
        dict(
            name="force_" + phase + label + str(mag),
            arm=8,
            bouts=[6],
            pulse=[phase, step, delay, x * mag, y * mag, 80],
        ),
        **kw,
    )


def batch(items, workers=4):
    with ProcessPoolExecutor(workers) as pool:
        list(pool.map(simulate, items))
