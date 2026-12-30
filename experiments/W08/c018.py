"""C018 walking design study. Only catalogue constants are sourced. SI internally."""
from dataclasses import dataclass
from math import hypot, atan2, acos, pi
import numpy as np
from live import Simulation, Gait, scene

RATED = .980665
STALL = 2.941995
FREE = 45*2*pi/60
TICK = 2*pi/4095

@dataclass(frozen=True)
class Layout:
    hip: float = .038
    ankle: float = .038
    stance: float = .066
    pack_x: float = -.040
    pack_z: float = .083
    pack_mass: float = .180
    arm_mass: float = .100
    head_mass: float = .180
    shaft: float = .0125
    inertia: float = .003
    kp: float = 55.
    kv: float = 1.5
    play_deg: float = .16
    voltage: float = 12.
    sensor_noise: float = 0.
    com_shift: float = 0.

    @property
    def weight(self):
        return .840 + .338 + self.pack_mass + 2*self.arm_mass + self.head_mass

    def solve(self,x,y,lift):
        gap = self.hip + self.ankle
        z = .180 + gap - lift
        effective = hypot(y,z) - gap
        roll = atan2(y,z)
        flex = acos(hypot(x,effective)/.2)
        pitch = -atan2(x,effective)-flex
        return [roll,pitch,2*flex,-pitch-2*flex,-roll]

def body_xml(b,friction,limit):
    template=scene(friction,limit)
    pre=template.split('    <body name="base"')[0]
    pre=pre.replace('armature=".001"', f'armature="{b.inertia}"')
    post=template[template.index('  </worldbody>'):]
    post=post.replace('kp="75" kv="1.5"',f'kp="{b.kp}" kv="{b.kv}"')
    dark='.16 .19 .2 1'
    ivory='.93 .86 .73 1'
    orange='.94 .40 .10 1'
    def box(name,x,y,z,w,d,h,m,color=ivory):
        return f'<geom type="box" name="{name}" pos="{x} {y} {z}" size="{w/2} {d/2} {h/2}" mass="{m}" rgba="{color}"/>\n'
    def rod(name,x,y,z1,z2,r,m):
        return f'<geom name="{name}" type="capsule" fromto="{x} {y} {z1} {x} {y} {z2}" size="{r}" mass="{m}" rgba="{ivory}"/>\n'
    def axis(name,pos,axis,bounds):
        return f'<body name="{name}" pos="{pos}"><joint name="{name}" axis="{axis}" range="{bounds}"/>\n'
    # The torso carries a fixed split mass budget. No hidden massless inertias.
    upper=f'<body name="base" pos="0 0 {.244+b.hip+b.ankle}"><freejoint/><site name="imu" size=".001"/>\n'
    upper+=box('shell',.013,0,.108,.052,.127,.106,.238,orange)
    upper+=box('controller',.045,0,.115,.010,.094,.065,.100,dark)
    upper+=box('battery',b.pack_x,b.com_shift,b.pack_z,.022,.09,.043,b.pack_mass,dark)
    upper+=box('head',0,0,.217,.09,.144,.085,b.head_mass)
    upper+=box('neck',0,0,.16775,.04,.048,.0135,0,dark)
    upper+=box('pelvis',0,0,.046,.053,.107,.018,0)
    legs=''
    for tag,sign in [('L',1),('R',-1)]:
        upper+=rod(tag+'_arm',0,sign*.090,.015,.14,.021,b.arm_mass)
        upper+=f'<geom type="sphere" size=".016" pos=".042 {sign*.035} .217" mass="0" contype="0" conaffinity="0" rgba=".14 .10 .07 1"/>\n'
        # 5 rectangular catalogue envelopes. Axial location is a layout variable.
        off=.0452/2-b.shaft
        end=tag+'_'
        legs+=axis(end+'hip_roll',f'0 {sign*b.stance/2} 0','1 0 0','-25 25')
        legs+=box(end+'M1',0,0,off,.035,.0247,.0452,.055,dark)
        legs+=''.join(box(end+'hip_bracket'+str(j),0,j*.023,-b.hip/2,.018,.003,b.hip+.012,.005) for j in (-1,1))
        legs+=axis(end+'hip_pitch',f'0 0 {-b.hip}','0 1 0','-70 25')
        legs+=box(end+'M2',0,0,-off,.0247,.035,.0452,.055,dark)
        legs+=box(end+'thigh',0,0,-.05,.032,.041,.030,.030)
        legs+=box(end+'M3',0,0,-.10+off,.0247,.035,.0452,.055,dark)
        legs+=axis(end+'knee','0 0 -.10','0 1 0','0 100')
        legs+=box(end+'shin',0,0,-.0465,.032,.041,.037,.022)
        legs+=''.join(box(end+'knee_side'+str(j),0,j*.022,-.015,.018,.003,.042,.004) for j in (-1,1))
        legs+=box(end+'M4',0,0,-.10+off,.0247,.035,.0452,.055,dark)
        legs+=axis(end+'ankle_pitch','0 0 -.10','0 1 0','-38 38')
        legs+=''.join(box(end+'ankle_bracket'+str(j),0,j*.023,-b.ankle/2,.018,.003,b.ankle+.012,.005) for j in (-1,1))
        legs+=axis(end+'ankle_roll',f'0 0 {-b.ankle}','1 0 0','-22 22')
        legs+=box(end+'M5',0,0,-off,.035,.0247,.0452,.055,dark)
        legs+=box(end+'heel',0,0,-.040,.036,.035,.008,.005)
        legs+=box(end+'sole',.016,0,-.054,.112,.056,.020,.060,orange)
        legs+=f'<site name="{tag}" type="box" size=".057 .029 .005" pos=".016 0 -.064" rgba="0 0 0 0"/></body></body></body></body></body>\n'
    return pre+upper+legs+'</body>\n'+post

class Design(Simulation):
    def __init__(self, layout=Layout(), *, profile='walk', seed=0, buffer_ms=0, **kwargs):
        self.layout=layout
        self.profile=profile
        self.seed=seed
        self.buffer_ms=buffer_ms
        if kwargs.get("interpolate"):
            raise ValueError("Drive interpolation is excluded in the C018 study")
        kwargs.setdefault('delay',25)
        kwargs.setdefault('limit',RATED)
        super().__init__(**kwargs)
        assert abs(self.model.body_mass.sum()-layout.weight)<1e-8

    def delivery(self,latency):
        # A receiver with timestamps may defer application until a fixed deadline.
        return self.tick + max(latency,self.buffer_ms)

    def build_scene(self,friction,limit):
        return body_xml(self.layout,friction,limit)

    def new_gait(self):
        c=Gait(True,self.profile=='fast')
        c.inverse=self.layout.solve
        if self.profile=='walk':
            c.transfer,c.swing,c.sway,c.stride,c.lift=.74,.62,.032,.038,.014
        elif self.profile=='adapt':
            c.transfer,c.swing,c.sway,c.stride,c.lift=.80,.64,self.layout.stance*.50,.036,.014
        return c

    def reset(self):
        super().reset()
        self.previous_seq=-1
        self.noise=np.random.default_rng(self.seed)
        self.last_target=self.data.ctrl.copy()
        self.half_play=self.layout.play_deg*pi/360
        self.max_speed=np.zeros(10)
        self.max_torque=np.zeros(10)
        self.sum_sq=np.zeros(10)
        self.limited=np.zeros(10,dtype=int)
        self.envelope_ms=0
        self.collision=None

    def feedback(self):
        loads,gyro=super().feedback()
        a=self.layout.sensor_noise
        if not a:
            return loads,gyro
        return np.maximum(0.,loads+self.noise.normal(0,.15*a,2)),gyro+self.noise.normal(0,.01*a,3)

    def drive(self):
        d,m=self.data,self.model
        # The outer loop writes d.ctrl only when a packet arrives. Cache the last command.
        if self.last_seq != self.previous_seq:
            demand=np.rint(d.ctrl/TICK)*TICK
            self.last_target=np.clip(self.last_target,demand-self.half_play,demand+self.half_play)
        self.previous_seq=self.last_seq
        d.ctrl[:]=self.last_target
        # Motoring side only. Braking torque retains the separate screening cap.
        v=d.qvel[6:]
        available=STALL*(self.layout.voltage/12-np.abs(v)/FREE)
        bound=np.maximum(0.,np.minimum(self.limit,available))
        m.actuator_forcerange[:,1]=np.where(v>=0,bound,self.limit)
        m.actuator_forcerange[:,0]=-np.where(v<0,bound,self.limit)
        self.max_speed=np.maximum(self.max_speed,abs(v))

    def observe(self):
        d,m=self.data,self.model
        f=d.actuator_force
        self.max_torque=np.maximum(self.max_torque,abs(f))
        self.sum_sq+=f*f
        at_bound=(f<=m.actuator_forcerange[:,0]+1e-6)|(f>=m.actuator_forcerange[:,1]-1e-6)
        self.limited+=at_bound
        self.envelope_ms+=int(at_bound.any())
        if d.ncon and self.tick%5==0 and self.collision is None:
            for con in d.contact:
                if 0 not in con.geom:
                    self.collision=[self.tick,*[m.geom(int(j)).name for j in con.geom]]
                    break
