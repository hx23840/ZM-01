from ctrl15 import *
from final14 import Platform,platform_test,AXES,record,T,R,ProcessPoolExecutor
from copy import deepcopy
def check(name):
    c=record(name,T if not name.startswith('new_') else R/'retest')
    platform_test.Balance=Slew
    s=Platform(c['settings'])
    g=s.gait
    s.advance(1000)
    g.go=True
    s.advance(c['start_ms']-1000)
    state=deepcopy({k:v for k,v in vars(s).items() if k not in ['model','gait']})
    gs=deepcopy(vars(g))
    for cap in [.020,.014,.013,.012,.011,.010,.009]:
        vars(s).update(deepcopy(state))
        vars(g).update(deepcopy(gs))
        g.pitch_step=cap
        s.advance(1330)
        f=s.steps[c['settings']['pulse'][1]]
        pct=100*(1-s.max_torque/s.rated)
        print(name,cap,g.adjustments,f['air_ms'],round(s.peak,3),s.envelope_ms,AXES[np.argmin(pct)],*np.round([np.min(pct),pct[1],pct[6],pct[7],pct[12]],2),flush=True)
if __name__=='__main__':
    names=['stress_150_3_R_'+str(i) for i in [101,23,47,607,11]]+['stress_150_2_L_83','new_stress_150_3_R_809']
    with ProcessPoolExecutor(7) as pool:list(pool.map(check,names))
