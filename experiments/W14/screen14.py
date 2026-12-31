from setup14 import *
from lateral import Lateral
from copy import deepcopy
def fork(n):
    a=record(n)
    cfg=a['settings']
    platform_test.Balance=Lateral
    s=Platform(cfg)
    g=s.gait
    s.advance(1000)
    g.go=True
    s.advance(a['start_ms']-1000)
    assert s.began is None and g.phase=='Swing'
    state=deepcopy({k:v for k,v in vars(s).items() if k not in ['model','gait']})
    gs=deepcopy(vars(g))
    def branch(tau,mm,decay=0,duration=1400,keep=0):
        vars(s).update(deepcopy(state))
        vars(g).update(deepcopy(gs))
        g.keep_mm=keep
        g.arm_tau=tau
        g.extra=mm*.001
        if decay>0:g.retreat=g.nominal_retreat=decay
        if decay<0:g.late_mm=-decay
        s.advance(duration)
        assert s.began==a['start_ms']
        pct=100*(1-s.max_torque/s.rated)
        print(n,tau,mm,decay,keep,s.fault or '-',s.envelope_ms,round(s.peak,3),len(s.steps),s.steps[-1]['slip_mm'],AXES[int(np.argmin(pct))],*np.round([min(pct),*pct[[7,12,2,10,6,1,5,0]]],2),flush=True)
    return branch
def run(n):
    branch=fork(n)
    for a in [0,15,35]:
        for m in [0,.6,1,1.5,2,2.5]:
            branch(a,m)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:list(pool.map(run,[K,S,'stress_150_3_R_201']))
