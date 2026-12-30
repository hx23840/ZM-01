"""ZM-01 live walking. No saved trajectories or root-state commands."""
from math import sin, pi, degrees, acos
import numpy as np
import mujoco as mj
from walk import xml, ik, smooth

def scene(friction=.8, limit=.98):
    source = xml(66, friction, limit)
    # Allow contacts between non-adjacent links. The two dots only show heading.
    source = source.replace('contype="1" conaffinity="2"', 'contype="1" conaffinity="3"')
    source = source.replace('<worldbody>', '''<visual>
      <rgba haze=".60 .71 .77 1"/>
      <headlight ambient=".52 .52 .52" diffuse=".63 .63 .63" specular=".07 .07 .07"/>
    </visual><asset>
      <texture type="skybox" builtin="gradient" rgb1=".15 .25 .36" rgb2=".6 .72 .78" width="128" height="128"/>
      <texture type="2d" name="check" builtin="checker" width="256" height="256" rgb1=".38 .45 .49" rgb2=".45 .53 .56"/>
      <material name="grid" texture="check" texrepeat="5 5" texuniform="true"/>
    </asset><worldbody><light pos=".5 -.6 1.5" dir="-.4 .5 -1" diffuse=".45 .45 .45"/>''')
    source = source.replace('size="2 2 .1" rgba=".43 .48 .47 1"', 'size="0 0 .1" material="grid"')
    eyes = ''.join(f'<geom type="sphere" size=".015" pos=".043 {s*.035} .212" mass="0" contype="0" conaffinity="0" rgba=".14 .11 .08 1"/>' for s in (-1,1))
    source = source.replace('<freejoint/>','<freejoint/><site name="imu" size=".001"/>'+eyes)
    for side in 'LR':
        sole = f'<geom type="box" name="{side}_sole"'
        source = source.replace(sole, f'<site name="{side}" type="box" size=".057 .029 .005" pos=".016 0 -.064" rgba="0 0 0 0"/>'+sole)
    return source.replace('</mujoco>', '''<sensor>
      <touch site="L"/><touch site="R"/><gyro site="imu"/>
    </sensor></mujoco>''')


class Gait:
    """Inputs are two sole loads and a body gyro. Output is ten joint targets."""
    transfer, swing, sway, stride, lift = .55, .50, .030, .035, .016
    def __init__(self, settle=True, fast=False):
        self.settle = settle
        if fast:
            self.transfer, self.swing, self.sway, self.stride, self.lift = .45,.38,.024,.040,.018
        self.phase = 'Stand'
        self.go = False
        self.leg = 0
        self.age = 0
        self.foot = [0., 0.]
        self.x = self.y = 0.
        self.rate = np.zeros(2)
        self.loaded = 0
        self.lifted = False
        self.events = 0
        self.error = ''

    def change(self, phase):
        self.phase, self.age, self.loaded = phase, 0, 0
        self.x0, self.y0 = self.x, self.y

    inverse = staticmethod(ik)

    def update(self, load, gyro):
        self.rate += .20 * (gyro[:2] - self.rate)
        t = self.age * .005
        k = self.leg
        z = [0., 0.]
        if self.phase == 'Stand':
            self.loaded = self.loaded + 1 if min(load) > 1 else 0
            if self.go and self.loaded >= 40:
                self.change('Shift')
        elif self.phase in ('Shift', 'Center'):
            center = self.phase == 'Center'
            v = smooth(t / self.transfer)
            self.x = self.x0 + (.5 * sum(self.foot) - self.x0) * v
            self.y = self.y0 + ((0 if center else (2*k-1)*self.sway) - self.y0) * v
            ready = min(load) > 1 if center else load[1-k] > 8 and load[1-k] > load[k]
            self.loaded = self.loaded + 1 if ready else 0
            if t >= self.transfer and self.loaded >= 6:
                if center:
                    self.change('Stand')
                elif not self.go:
                    self.change('Center')
                else:
                    self.start = self.foot[k]
                    self.lifted = False
                    self.change('Swing')
            elif t >= self.transfer + .5:
                self.error = 'No support'
        elif self.phase == 'Settle':
            # Hold both foot references. The gyro and sole sensors govern release.
            ready = min(load) > 1. and abs(self.rate[0]) < .15
            self.loaded = self.loaded + 1 if ready else 0
            if self.loaded >= 4:
                self.change('Shift' if self.go else 'Center')
            elif t >= .5:
                self.error = 'Unstable landing'
        elif self.phase == 'Swing':
            u = min(1., t / self.swing)
            self.foot[k] = self.start + (self.foot[1-k] + self.stride - self.start)*smooth(u)
            z[k] = self.lift * sin(pi*u)**2
            if load[k] < .5 and load[1-k] > 5:
                self.lifted = True
            self.loaded = self.loaded + 1 if u > .7 and load[k] > 1 else 0
            if u >= 1 and self.lifted and self.loaded >= 5:
                self.events += 1
                self.leg = 1-k
                self.change('Settle' if self.settle else ('Shift' if self.go else 'Center'))
            elif t >= self.swing + .35:
                self.error = 'No touchdown' if self.lifted else 'No lift'
        self.age += 1
        target = np.array(sum([self.inverse(self.foot[j]-self.x, -self.y, z[j]) for j in (0,1)], []))
        for j in (0,1):
            share = load[j] / max(1., sum(load))
            target[5*j+3] += share * np.clip(.012*self.rate[1], -.025, .025)
            target[5*j+4] += share * np.clip(.012*self.rate[0], -.025, .025)
        return target


class Simulation:
    def __init__(self, friction=.8, limit=.98, delay=0, send_ms=5, *,
                 settle=True, fast=False, interpolate=False, jitter_seed=None):
        self.settle, self.fast = settle, fast
        self.interpolate = interpolate
        self.jitter_seed = jitter_seed
        assert send_ms >= 5 and send_ms % 5 == 0 and delay >= 0
        self.send_ms = send_ms
        self.model = mj.MjModel.from_xml_string(self.build_scene(friction, limit))
        self.soles = [self.model.geom(side+'_sole').id for side in 'LR']
        self.delay, self.limit = delay, limit
        self.data = mj.MjData(self.model)
        self.reset()

    build_scene = staticmethod(scene)

    def new_gait(self):
        return Gait(self.settle, self.fast)

    def feedback(self):
        return self.data.sensordata[:2], self.data.sensordata[2:]

    def delivery(self, latency):
        return self.tick+latency

    def drive(self):
        pass

    def observe(self):
        pass

    def reset(self):
        m, d = self.model, self.data
        mj.mj_resetData(m, d)
        self.gait = self.new_gait()
        self.rng = np.random.default_rng(self.jitter_seed)
        self.remaining = self.stale = 0
        self.last_seq = -1
        self.settling_ms = 0
        self.swing_rates = []
        d.qpos[7:] = d.ctrl[:] = ik(0,0,0)*2
        mj.mj_forward(m, d)
        self.tick = self.clip_ms = 0
        self.pending = {}
        self.steps = []
        self.peak = self.tilt = 0.
        self.invalid = 0
        self.fault = ''

    def sample(self):
        d, m = self.data, self.model
        pos = d.geom_xpos[self.soles]
        low = [pos[j,2] - abs(d.geom_xmat[g,6:]) @ m.geom_size[g] for j,g in enumerate(self.soles)]
        return pos[:,:2].copy(), np.array(low), d.sensordata[:2].copy()

    def measure(self):
        pos, low, load = self.sample()
        k = self.monitor_leg
        support = 1-k
        clear = low[k] > .003 and load[k] < .5 and load[support] > 5
        self.air = self.air + 5 if clear else 0
        self.best = max(self.best, self.air)
        self.height = max(self.height, 1000*low[k])
        self.slip = max(self.slip, 1000*np.linalg.norm(pos[support]-self.origin[support]))
        if self.gait.phase != 'Swing' or self.gait.error:
            dx = 1000*(pos[k,0]-self.origin[k,0])
            self.steps.append(dict(leg='LR'[k], air_ms=self.best,
                clearance_mm=round(float(self.height),3), advance_mm=round(float(dx),3),
                slip_mm=round(float(self.slip),3), t=round(self.data.time,3),
                ok=bool(not self.gait.error and self.best >= 100 and dx > 10 and self.slip <= 3 and load[k]>1)))

    def advance(self, count):
        m, d, c = self.model, self.data, self.gait
        for _ in range(count):
            if self.fault:
                break
            if self.tick % 5 == 0:
                old = c.phase
                if old == 'Settle':
                    self.settling_ms += 5
                command = c.update(*self.feedback())
                if old == 'Swing':
                    self.measure()
                elif c.phase == 'Swing':
                    self.swing_rates.append(round(degrees(float(d.sensordata[2])),3))
                    self.origin = self.sample()[0]
                    self.monitor_leg = c.leg
                    self.air = self.best = self.slip = self.height = 0
                if c.error:
                    self.fault = c.error
                    break
                self.invalid += int(np.any((command < m.jnt_range[1:,0]) | (command > m.jnt_range[1:,1])))
                if self.tick % self.send_ms == 0:
                    latency = self.delay if self.jitter_seed is None else int(self.rng.integers(15,31))
                    due = self.delivery(latency)
                    if due in self.pending:
                        self.stale += 1
                    self.pending[due] = (self.tick, command)
            if self.tick in self.pending:
                seq, target = self.pending.pop(self.tick)
                if seq <= self.last_seq:
                    self.stale += 1
                else:
                    self.last_seq = seq
                    if self.interpolate:
                        # Hypothetical drive-side ramp, using only already arrived commands.
                        self.delta = (target - d.ctrl) / self.send_ms
                        self.remaining = self.send_ms
                    else:
                        d.ctrl[:] = target
            if self.remaining:
                d.ctrl[:] += self.delta
                self.remaining -= 1
            self.drive()
            mj.mj_step(m,d)
            self.tick += 1
            self.observe()
            self.clip_ms += int(max(abs(d.actuator_force)) >= self.limit - 1e-5)
            self.tilt = degrees(acos(min(1., max(-1., d.xmat[1,8]))))
            self.peak = max(self.peak, self.tilt)
            if self.tilt > 30 or d.qpos[2] < .16 or not np.isfinite(d.qpos).all():
                self.fault = 'Fall'
