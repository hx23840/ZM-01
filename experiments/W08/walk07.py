"""Free base, 15 actuators, contact/gyro controller. No resets after the initial keyframe."""
import sys
from types import SimpleNamespace
from concurrent.futures import ProcessPoolExecutor
from physics import *
sys.path.insert(0,str(P.parent/'W01'))
import mujoco as mj
from live import Gait,Simulation
from c018 import Layout
DEFAULT=[740,780,32,38,14]
class Controller(Gait):
    inverse=Layout().solve
    def __init__(self,cfg):
        super().__init__(True,False)
        self.transfer,self.swing,self.sway,self.stride,self.lift=np.array(cfg.get('gait',DEFAULT))*.001
        self.arm=math.radians(cfg.get('arm',0))
        self.forward=cfg.get('offset',0)*.001
        self.inverse=lambda x,y,z:Layout().solve(x-self.forward,y,z)
    def update(self,load,gyro):
        legs=super().update(load,gyro)
        upper=home[10:].copy()
        if self.arm:
            a=self.arm*(self.foot[0]-self.foot[1])/self.stride
            upper[0]+=a;upper[2]-=a
        return np.r_[legs,upper]
class Robot(Simulation):
    def __init__(self,cfg=None,visual=False):
        self.cfg=cfg or {}
        c=self.cfg
        self.visual=visual
        self.model=mj.MjModel.from_xml_path(str(M/'assembly.xml')) if visual else mj.MjModel.from_xml_string(config(False,c.get('motor','3250'),c.get('mode','flat'),c.get('extra',0),c.get('mu',.8),ridge_x=c.get('ridge_x',135))[0])
        m=self.model
        assert m.nu==15 and m.jnt_type[0]==mj.mjtJoint.mjJNT_FREE
        self.soles=[m.geom(h+'_sole').id for h in 'LR']
        self.layout=SimpleNamespace(weight=float(m.body_mass.sum()))
        self.data=mj.MjData(m)
        self.rated=m.actuator_forcerange[:,1].copy()*c.get('derate',1.)
        strong=np.arange(15)<(10 if c.get('motor','3250')=='3250' else 0)
        self.stall=np.where(strong,50,30)*.0980665
        self.free=math.pi/3/np.where(strong,.133,.222)
        self.delay=c.get('delay',25);self.send_ms=c.get('send',5);self.limit=max(self.rated)
        self.jitter_seed=c.get('seed');self.interpolate=False
        self.reset()
    def reset(self):
        m,d=self.model,self.data
        mj.mj_resetDataKeyframe(m,d,0);mj.mj_forward(m,d)
        self.gait=Controller(self.cfg);self.rng=np.random.default_rng(self.jitter_seed)
        self.pending={};self.steps=[];self.swing_rates=[];self.last_seq=self.prev=-1
        self.last=d.ctrl.copy();self.remaining=self.stale=self.settling_ms=self.invalid=self.tick=self.clip_ms=0
        self.tilt=self.peak=0.;self.fault='';self.max_torque=np.zeros(15)
        self.sum2=np.zeros(15);self.sat=np.zeros(15,int);self.envelope_ms=0
        self.collision=None;self.states=[];self.peak_speed=np.zeros(15);self.ridge=False
    def drive(self):
        m,d=self.model,self.data
        if self.prev!=self.last_seq:
            q=np.rint(d.ctrl*(4095/(2*math.pi)))*(2*math.pi/4095)
            pad=math.radians(.08);self.last=np.clip(self.last,q-pad,q+pad)
            self.prev=self.last_seq
        d.ctrl[:]=self.last
        v=d.qvel[6:]
        b=np.clip(self.stall*(1-np.abs(v)/self.free),0,self.rated)
        m.actuator_forcerange[:,1]=np.where(v>=0,b,self.rated)
        m.actuator_forcerange[:,0]=-np.where(v<0,b,self.rated)
        if 'push' in self.cfg:d.xfrc_applied[1,1]=self.cfg['push'] if 2030<=self.tick<2110 else 0
    def observe(self):
        m,d=self.model,self.data
        f=d.actuator_force
        self.max_torque=np.maximum(self.max_torque,abs(f));self.sum2+=f*f
        self.peak_speed=np.maximum(self.peak_speed,abs(d.qvel[6:]))
        at=(f<=m.actuator_forcerange[:,0]+1e-6)|(f>=m.actuator_forcerange[:,1]-1e-6)
        self.sat+=at;self.envelope_ms+=int(at.any())
        if self.cfg.get('record') and self.tick%20==0:
            self.states.append((self.tick,d.qpos.copy(),d.ctrl.copy(),f.copy(),d.sensordata.copy(),d.subtree_com[1].copy(),len(self.steps),self.gait.phase))
        if d.ncon and self.collision is None:
            for con in d.contact:
                i,j=map(int,con.geom)
                if j==0:i,j=j,i
                if i==0 and j in self.soles:continue
                if self.cfg.get('mode')=='ridge' and i==1 and j in self.soles:self.ridge=True;continue
                self.collision=[self.tick,m.geom(i).name,m.geom(j).name];break

def trial(cfg,instance=None):
    s=instance if instance is not None else Robot(cfg,visual=cfg.get('visual',False))
    d=s.data;c=s.gait
    hold=cfg.get('hold',1000);bouts=cfg.get('bouts',[6])
    s.advance(200);stood=True
    while not s.fault and s.tick<hold:
        s.advance(5)
        stood &= bool(s.tilt<5 and min(d.sensordata[:2])>1)
    start=d.qpos[0];stops=[]
    for n in bouts:
        if s.fault:break
        c.go=True;first=len(s.steps);t0=s.tick
        while not s.fault and s.tick-t0<(n+3)*2400:
            if len(s.steps)==first+n-1 and c.phase=='Swing' and .005*c.age>=.65*c.swing:break
            s.advance(5)
        if s.fault:break
        t=s.tick;c.go=False;tail=[]
        for j in range(600):
            s.advance(5)
            if s.fault:break
            if j>=400:tail.append([*d.qpos[:2],*d.sensordata[:2],s.tilt])
        if s.fault:break
        a=np.array(tail);drift=np.ptp(a[:,:2],axis=0).max()*1000
        stops.append(dict(request_ms=t,steps=len(s.steps)-first,x_mm=round(1000*float(d.qpos[0]-start),3),
           drift_mm=round(float(drift),6),min_N=round(float(a[:,2:4].min()),4),
           ok=bool(c.phase=='Stand' and len(s.steps)-first==n and drift<1 and a[:,2:4].min()>1 and a[:,4].max()<5)))
    x=float((d.qpos[0]-start)*1000)
    valid=sum(st['ok'] for st in s.steps)
    ok=bool(stood and not s.fault and s.invalid==0 and s.peak<10 and s.collision is None and
       len(stops)==len(bouts) and all(st['ok'] for st in stops) and valid==len(s.steps)==sum(bouts) and
       all(st['leg']=='LR'[i%2] for i,st in enumerate(s.steps)) and x>20*sum(bouts))
    row=dict(settings=cfg,kg=s.layout.weight,stood=stood,valid=valid,steps=s.steps,stops=stops,
       x_mm=round(x,3),fault=s.fault,tilt_deg=round(s.peak,3),time_ms=s.tick,invalid=s.invalid,collision=s.collision,
       peak_Nm=round(float(max(s.max_torque)),5),peak_axis=names[int(s.max_torque.argmax())],
       limit_ms=s.envelope_ms,ridge_contact=s.ridge,ok=ok,clean=ok and not s.envelope_ms,
       torque=s.max_torque.round(6).tolist(),rms=np.sqrt(s.sum2/s.tick).round(6).tolist(),
       max_rad_s=s.peak_speed.round(5).tolist(),axis_ms=s.sat.tolist())
    if cfg.get('record'):
        np.savez_compressed(R/(cfg['record']+'.npz'),**{k:np.asarray(v) for k,v in zip(['ms','q','ctrl','torque','sensors','com','steps','phase'],zip(*s.states))})
    return row
def batch(cases,title,workers=3):
    with ProcessPoolExecutor(workers) as pool:
        rows=[]
        for r in pool.map(trial,cases):
            print(r['settings'].get('name'),*(r[k] for k in ['valid','x_mm','ok','peak_Nm','limit_ms','tilt_deg','fault','collision']),flush=True)
            rows.append(r)
    (R/(title+'.json')).write_text(json.dumps(rows,indent=1)+'\n')
    return rows
if __name__=='__main__':
    batch([dict(name='default',record='first'),dict(name='small',bouts=[1]),dict(name='C018',motor='C018'),
           dict(name='swing',arm=8),dict(name='wider',gait=[820,700,38,44,14]),dict(name='short',gait=[740,620,34,32,14])],'first')
