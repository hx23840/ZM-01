from final14 import *
from clearance14 import Clearance
from copy import deepcopy

def probe(pair):
    n,seed=pair
    ref=record(n) if not seed else record('new_'+n.rsplit('_',1)[0]+'_'+str(seed),R/'unseen')
    platform_test.Balance=Clearance
    c=ref['settings']
    c['balance'].update(configured())
    s=Platform(c)
    g=s.gait
    s.advance(1000)
    g.go=True
    s.advance(ref['start_ms']-1000)
    state=deepcopy({k:v for k,v in vars(s).items() if k not in ['model','gait']})
    gs=deepcopy(vars(g))
    for value in [.36,.38,.4,.42,.48,.50,.52,.55,.6]:
        vars(s).update(deepcopy(state))
        vars(g).update(deepcopy(gs))
        g.toe=value*.001
        s.advance(1170)
        foot=s.steps[c['pulse'][1]]
        pct=100*(1-s.max_torque/s.rated)
        print(n,seed,value,foot['air_ms'],foot['clearance_mm'],round(s.peak,4),s.envelope_ms,
              AXES[int(np.argmin(pct))],*np.round([min(pct),pct[7],pct[12]],2),flush=True)

if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:list(pool.map(probe,[(K,809),(S,0),('stress_150_3_R_47',0),('stress_150_3_R_101',0),('stress_150_3_R_23',0)]))
