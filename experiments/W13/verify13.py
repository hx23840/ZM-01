"""Day 5 regression. Passive observations never enter the controller."""
from validation import Candidate, OPTIONS, R, cases, Platform, AXES, np, json, trial, platform_test, sys, ProcessPoolExecutor
from walk13 import C,mj
T=R/'verified'
OPTIONS={**OPTIONS,'mid_swing':True}

def simulate(name,loss=0,indices=(2,7)):
    platform_test.Balance=Candidate
    orig=Platform.observe
    margin=np.full(15,np.inf)
    frac=margin.copy()
    selected=[]
    def observe(s):
        orig(s)
        if not selected:selected.append(s)
        f=s.data.actuator_force
        b=s.model.actuator_forcerange
        cap=np.where(f>=0,b[:,1],-b[:,0])
        gap=cap-np.abs(f)
        np.minimum(margin,gap,out=margin)
        np.minimum(frac,gap/np.maximum(cap,1e-12),out=frac)
    Platform.observe=observe
    try:r=trial(name,OPTIONS,loss,indices)
    finally:Platform.observe=orig
    g=selected[0].gait
    r.update(responses=g.triggers,active_targets=g.command_log,margin_Nm=margin.tolist(),
             margin_pct=(frac*100).tolist(),axis_limit_ms=selected[0].sat.tolist())
    return r

def execute(t):
    name,loss,indices=t
    folder=T if not loss else R/'derate'
    key=name if not loss else name+('_both_' if len(indices)==2 else '_right_')+str(loss)
    r=simulate(*t)
    (folder/(key+'.json')).write_text(json.dumps(r,indent=1,allow_nan=False)+'\n')
    print(key,r['pass'],r['valid'],r['slip_mm'],r['limit_ms'],r['peak_Nm'],r['peak_axis'],
          min(r['margin_pct']),r['responses'],flush=True)

if __name__=='__main__':
    T.mkdir(exist_ok=True)
    (R/'derate').mkdir(exist_ok=True)
    first=['force_Swing_2_B','force_Swing_3_B','saw_95_40','saw_130_35','stress_150_3_R_201','stress_150_2_L_201','level']
    tasks=[(n,0,(2,7)) for n in first+[n for n in cases() if n not in first]]
    tasks.extend((n,a,(2,7)) for a in [.003,.03,.05,.06,.07,.1] for n in first[:2])
    tasks.extend((first[0],a,(7,)) for a in [.002,.003,.005,.01,.02,.05,.06,.07,.1])
    if len(sys.argv)>1:
        name=sys.argv[1]
        if name not in cases():raise SystemExit('Unknown case')
        r=simulate(name)
        assert r==json.loads((T/(name+'.json')).read_text())
        print('Reproduced',name,r['valid'],r['peak_Nm'],r['slip_mm'],r['pass'])
    else:
        with ProcessPoolExecutor(5) as pool:list(pool.map(execute,tasks))
