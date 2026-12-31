"""Run from reset with the W13 plant. All observations here are write-only telemetry."""
from setup14 import *
from lateral import Lateral
from reload14 import Reload
from clearance14 import Clearance
from walk13 import trial
from functools import partial
import argparse
T=R/'verified'
STRESS=R/'derate'
KIN=[7,12]
def early(case):
    return any(ev[2]<320 for ev in record(case).get('catches',[]))
def configured():
    return json.loads((ROOT/'policy.json').read_text())
def simulate(name,param,loss=0,legacy=False,trace=False):
    orig=Platform.observe
    old=platform_test.Balance
    cfg={**OPTIONS,**param}
    controller=Clearance if "toe_mm" in param else Reload if "keep_mm" in param else Lateral
    platform_test.Balance=Candidate if legacy else controller
    reserve=np.full(15,np.inf)
    ratios=reserve.copy()
    peak=np.zeros(15)
    ticks=np.zeros(15,dtype=int)
    selected=[]
    series=[]
    def observe(s):
        orig(s)
        if not selected:selected.append(s)
        f=s.data.actuator_force
        b=s.model.actuator_forcerange
        cap=np.where(f>=0,b[:,1],-b[:,0])
        gap=cap-np.abs(f)
        np.minimum(reserve,gap,out=reserve)
        np.minimum(ratios,gap/np.maximum(cap,1e-12),out=ratios)
        ticks[abs(f)>peak]=s.tick
        np.maximum(peak,abs(f),out=peak)
        if trace:
            d=s.data
            series.append((s.tick,d.qpos.copy(),d.qvel[6:].copy(),d.ctrl.copy(),f.copy(),cap,d.sensordata.copy(),s.gait.phase))
    Platform.observe=observe
    try:
        r=trial(name,cfg,loss,tuple(KIN) if loss else (2,7))
    finally:
        Platform.observe=orig
        platform_test.Balance=old
    s=selected[0]
    g=s.gait
    assert np.array_equal(s.max_torque,peak)
    r.update(responses=g.triggers,active_targets=g.command_log,margin_Nm=reserve.tolist(),
             margin_pct=(ratios*100).tolist(),axis_limit_ms=s.sat.tolist())
    if not legacy:
        r.update(early_catches=g.lateral,peak_ms=ticks.tolist())
    if trace:
        folder=R/'traces'
        folder.mkdir(exist_ok=True)
        np.savez_compressed(folder/(('W13_' if legacy else ("W14_" if "toe_mm" in param else "mid_" if "keep_mm" in param else "initial_"))+name+'.npz'),
            **dict(zip('tick q speed command torque limit sensors phase'.split(),map(np.array,zip(*series)))))
    return r

def run(task):
    name,mode,loss=task
    if mode=='control':
        # A missed early catch invalidates this split. The policy must remain dormant.
        params={}
    else:params=configured()
    r=simulate(name,params,loss)
    if mode=='control':
        assert not r['early_catches'] and all(r[k]==v for k,v in record(name).items()),name
    p=STRESS/(name+'_'+str(loss)+'.json') if loss else T/(name+'.json')
    p.write_text(json.dumps(r,indent=1,allow_nan=False)+'\n')
    i=int(np.argmin(r['margin_pct']))
    print(name,loss,r['pass'],r['valid'],r['fault'] or '-',r['limit_ms'],r['tilt_deg'],r['slip_mm'],
          AXES[i],*np.round([r['margin_pct'][j] for j in [i,7,12]],3),flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('group',choices=['control','active','loss','all','one'])
    parser.add_argument('--name',choices=cases())
    parser.add_argument('--workers',type=int,default=5)
    a=parser.parse_args()
    T.mkdir(exist_ok=True)
    STRESS.mkdir(exist_ok=True)
    if a.group=='one':
        assert a.name
        r=simulate(a.name,configured())
        base=record(a.name,T)
        assert r.pop('settings')['balance']==dict(record(a.name)['settings']['balance'],**configured())
        base.pop('settings')
        assert r==base
        print(a.name,'exact replay',r['valid'],r['pass'])
    else:
        tasks=[]
        if a.group in ('control','all'):
            tasks.extend((n,'control',0) for n in cases() if not early(n))
        if a.group in ('active','all'):
            priority=[K,S,'stress_150_3_R_201','stress_150_3_R_47','cap85_150_3_R_201']
            tasks.extend((n,'active',0) for n in priority+[n for n in cases() if early(n) and n not in priority])
        if a.group in ('loss','all'):
            tasks.extend((n,'loss',loss) for n in (K,S) for loss in [.05,.075,.10,.15,.20])
        with ProcessPoolExecutor(a.workers) as pool:list(pool.map(run,tasks))
