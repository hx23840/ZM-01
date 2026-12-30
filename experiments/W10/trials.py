"""W10 test instrumentation. The policy receives loads and angular rates only."""

from walker import ROOT, Adaptive, Walker
from bench import TestRobot, trial, shove, ridge
from terrain import surface
import math, json, csv
import mujoco as mj

OUT = ROOT / "results"


def deg(d):
    return math.degrees(math.atan2(d.xmat[1, 3], d.xmat[1, 0]))


class Rig(TestRobot):
    def __init__(self, c):
        super().__init__(c)
        if "profile" in c:
            self.model = m = surface(c)
            self.data = mj.MjData(m)
            self.soles = [m.geom(h + "_sole").id for h in "LR"]
            self.obstacles = {
                i
                for i in range(m.ngeom)
                if m.geom(i).name.startswith(("panel", "approach", "exit"))
            }
            self.reset()
        self.gait = Walker() if c.get("old") else Adaptive(**c.get("tune", {}))
        self.rows = []
        self.path = []
        self.yaw_peak = self.mid_peak = self.relief_mm = 0.0
        self.top = max(c.get("profile", [c.get("height", 0)])) * 0.001

    def sample(self):
        # Conservative reference. The lowest sole corner must clear the highest point anywhere.
        xy, low, load = super().sample()
        return xy, low - self.top, load

    def observe(self):
        super().observe()
        if self.tick % 5:
            return
        d = self.data
        g = self.gait
        az = deg(d)
        self.yaw_peak = max(self.yaw_peak, abs(az))
        self.relief_mm = max(self.relief_mm, float(getattr(g, "z", 0)) * 1000)
        mid = 500 * sum(d.geom_xpos[self.soles, 1])
        if len(self.steps) > len(self.rows):
            self.mid_peak = max(self.mid_peak, abs(mid))
            self.rows.append(
                [
                    self.tick,
                    len(self.steps),
                    round(az, 4),
                    round(float(mid), 3),
                    round(float(d.qpos[0] * 1000), 3),
                ]
            )
        if self.cfg.get("trace") and self.tick % 20 == 0:
            self.path.append(
                [
                    self.tick,
                    g.events,
                    g.phase,
                    int(g.cautious),
                    *[
                        round(float(z), 4)
                        for z in (
                            1000 * d.qpos[0],
                            1000 * d.qpos[1],
                            mid,
                            az,
                            math.degrees(getattr(g, "yaw", 0)),
                            *d.sensordata[:2],
                            *d.xfrc_applied[self.part, :2],
                            1000 * getattr(g, "z", 0),
                            *list(1000 * d.geom_xpos[self.soles, 0]),
                        )
                    ],
                ]
            )


def run(c, write=True):
    s = Rig(c)
    r = trial(c, s)
    d = s.data
    m = s.model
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
