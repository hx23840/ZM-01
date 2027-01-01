"""One frozen W15 T02 screen. No changes to geometry, gait or controller settings."""
from pathlib import Path
import sys,json,math,csv,contextlib,io
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
W=ROOT/'experiments/W15'
sys.path.insert(0,str(W))
from run15 import Slew,base,Platform,AXES
import mujoco
def run():
    old=json.loads((W/'results/release/level.json').read_text())
    cfg=dict(old['settings'],hold=30000,bouts=[6],name='T02_flat_30s')
    assert old['settings'].get('hold',1000)==1000
    assert cfg['balance']['pitch_step']==.012
    trace=[]
    class Recorder(Platform):
        def observe(self):
            super().observe()
            d=self.data
            pos,low,load=self.sample()
            p=self.gait
            trace.append((self.tick,p.phase,p.leg if p.phase=='Swing' else -1,*load[:2],*(low*1e3),
                          *(pos.ravel()*1e3),*(d.qpos[:3]*1e3),math.degrees(math.acos(np.clip(d.xmat[1,8],-1,1))),
                          *d.qpos[7:],*d.qvel[6:],*d.actuator_force,*d.ctrl))
    m=base.platform_test
    prev=m.Platform,m.Balance
    m.Platform,m.Balance=Recorder,Slew
    try:
        with contextlib.redirect_stdout(io.StringIO()):r=m.evaluate(cfg,False)
    finally:m.Platform,m.Balance=prev
    assert abs(r['kg']-old['kg'])<1.e-10
    fields='tick_ms phase swing left_N right_N left_low_mm right_low_mm left_x_mm left_y_mm right_x_mm right_y_mm x_mm y_mm z_mm tilt_deg'.split()
    fields.extend(j+'_'+u for u in ['rad','rad_s','Nm','delivered_rad'] for j in AXES)
    assert len(fields)==len(trace[0])
    with (HERE/'T02.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(fields)
        for t in trace:
            if t[0]%5==0:w.writerow([*t[:3],*map(lambda a:round(float(a),9),t[3:])])
    r.update(mujoco=mujoco.__version__,rate_Hz=200)
    (HERE/'T02.json').write_text(json.dumps(r,indent=1,allow_nan=False)+'\n')
    print({k:r[k] for k in ['kg','time_ms','stood','valid','pass','tilt_deg','invalid','limit_ms','stops','fault']},flush=True)
if __name__=='__main__':run()
