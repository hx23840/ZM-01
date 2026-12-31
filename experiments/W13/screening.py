"""Short full-body branches from a shared pre-impact state. Validate finalists from reset."""
from absorb import Absorb as Transfer
from walk13 import *
from copy import deepcopy

def fork(name):
    ref=json.loads((C/(name+'.json')).read_text())
    c=ref['settings']
    s=Platform(c)
    g=s.gait=Transfer(**c['balance'])
    s.advance(1000)
    g.go=True
    s.advance(ref['start_ms']-1000)
    assert s.began is None and not s.fault and g.phase=='Swing'
    saved=deepcopy({k:v for k,v in s.__dict__.items() if k not in ['model','gait']})
    gs=deepcopy(g.__dict__)
    def test(m,threshold=.25,verbose=False,ramp=30,dwell=100,release=230,frames=74):
        s.__dict__.update(deepcopy(saved))
        g.__dict__.update(deepcopy(gs))
        g.adjust=np.array(m)*.001
        g.threshold=threshold
        g.ramp,g.dwell,g.release=ramp,dwell,release
        s.max_torque[:]=0
        for i in range(frames):
            s.advance(5)
            if verbose:print(i*5+5, *np.round([g.rate[1],s.data.sensordata[3],g.pitch,s.data.actuator_force[g.leg* -5+7],s.slip],4))
        assert s.began==ref['start_ms']
        return [round(float(z),5) for z in [max(s.max_torque),max(s.max_torque[2:10:5]),s.steps[-1]["slip_mm"] if frames>125 else s.slip,g.pitch,s.peak]],g.triggers
    return test
def scan(name):
    test=fork(name)
    for h in [0,6,12,18]:
        for k in [-6,0,6]:
            for a in [0,6,12]:
                print(name,h,k,a,*test([h,k,a])[0],flush=True)
if __name__=='__main__':
    with ProcessPoolExecutor(2) as pool:
        list(pool.map(scan,('force_Swing_2_B','force_Swing_3_B')))
