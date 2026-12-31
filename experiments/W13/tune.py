"""Short full-body branches from a shared pre-impact state. Validate finalists from reset."""
from transfer import Transfer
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
    def test(m,threshold=.21,verbose=False):
        s.__dict__.update(deepcopy(saved))
        g.__dict__.update(deepcopy(gs))
        g.adjust=np.array(m)*.001
        g.threshold=threshold
        s.max_torque[:]=0
        for i in range(56):
            s.advance(5)
            if verbose:print(i*5+5, *np.round([g.rate[1],s.data.sensordata[3],g.pitch,s.data.actuator_force[g.leg* -5+7],s.slip],4))
        assert s.began==ref['start_ms']
        return [round(float(z),5) for z in [max(s.max_torque),max(s.max_torque[2:10:5]),s.slip,g.pitch,s.peak]],g.triggers
    return test
if __name__=='__main__':
    test=fork('force_Swing_2_B')
    print(test([0,0,0],verbose=True),flush=True)
    for gain in [(0,0,8),(0,0,15),(10,0,0),(-10,0,10),(5,5,5),(-5,10,5),(-6,15,0),(0,10,0),(0,15,5),(0,15,-5)]:
        print(gain,test(gain),flush=True)
