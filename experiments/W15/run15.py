"""One free-base simulation per job. Run in independent processes, never threads."""
from ctrl15 import *
from final14 import record, cases, T, R, Platform, AXES, json, ProcessPoolExecutor
import argparse,contextlib,io
HIP='stress_150_3_R_101'
ROLL='stress_390_2_L_307'
ANKLE='saw_120_45'
EXTRAS=[p.stem for p in sorted((R/'retest').glob('*.json'))]
NEW=['test_'+k.rsplit('_',1)[0]+'_'+str(i) for i in [1123,1237,1367,1483] for k in [HIP,base.S,ROLL,'stress_390_3_R_401']]
def baseline(n):
    if n in NEW:
        src=n[5:].rsplit('_',1)[0]
        return record(next(k for k in cases() if k.startswith(src+'_')),T)
    return record(n,T if n not in EXTRAS else R/'retest')
def replay(n,options,data=False,loss=0):
    orig=run14.trial,run14.Clearance,Platform.observe
    rows=[]
    edits=[]
    def trial(name,params,cut,axes):
        c=baseline(name)['settings']
        c['balance'].update(params)
        if name in NEW:c.update(name=name,rep=int(name.split('_')[-1]))
        init=Platform.__init__
        def wrap(s,c,measured=None):
            init(s,c,measured)
            edits.append(s.gait)
            s.rated[list(axes)]*=1-cut
            s.stall[list(axes)]*=1-cut
        Platform.__init__=wrap
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                r=base.platform_test.evaluate(c,False)
        finally:Platform.__init__=init
        r['w13_derating']=dict(loss=cut,axes=[AXES[i] for i in axes])
        return r
    def observe(s):
        orig[2](s)
        d=s.data
        rows.append((s.tick,d.qpos.copy(),d.qvel[6:].copy(),d.ctrl.copy(),d.actuator_force.copy(),
                     np.where(d.actuator_force>=0,s.model.actuator_forcerange[:,1],-s.model.actuator_forcerange[:,0]),d.sensordata.copy(),s.gait.phase))
    run14.trial=trial
    run14.Clearance=Slew
    if data:Platform.observe=observe
    try:
        r=base.simulate(n,dict(base.configured(),**options),loss)
    finally:run14.trial,run14.Clearance,Platform.observe=orig
    r['edits']=edits[0].adjustments
    z=dict(zip('tick q speed command torque limit sensors phase'.split(),map(np.array,zip(*rows)))) if data else None
    return r,z

def job(args):
    name,opt,path,loss=args
    trace=name in (HIP,ROLL,ANKLE,base.K,base.S,'level') and not loss
    r,z=replay(name,opt,trace,loss)
    if trace:
        tick=r.get('start_ms',r['peak_ms'][8])
        if name=='level':
            idx=slice(900,13201,20)
        else:idx=slice(tick-201,tick+1500)
        np.savez_compressed(path/(name+'.npz'),**{k:v[idx] for k,v in z.items()})
    fname=name+('_'+str(loss) if loss else '')
    (path/(fname+'.json')).write_text(json.dumps(r,indent=1,allow_nan=False)+'\n')
    i=np.argmin(r['margin_pct'])
    print(fname,r['pass'],r['valid'],r['edits'],r['limit_ms'],r['tilt_deg'],r['slip_mm'],AXES[i],*np.round([r['margin_pct'][j] for j in (i,6,7,12)],3),flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('batch',choices=['early','other','all','extra','new','loss','one'])
    ap.add_argument('--name',choices=cases()+EXTRAS+NEW)
    ap.add_argument('--folder',default='release')
    ap.add_argument('--workers',type=int,default=7)
    a=ap.parse_args()
    out=OUT/a.folder
    out.mkdir(exist_ok=True)
    opt=json.loads((HERE/(a.folder+'.json')).read_text())
    if a.batch=='one':
        assert a.name and replay(a.name,opt)[0]==record(a.name,out)
        print('exact match',a.name)
        sys.exit()
    names=[HIP,base.S,base.K,ROLL,ANKLE,'level']
    names+= [k for k in cases() if k not in names]
    if a.batch in ['early','other']:names=[k for k in names if bool(baseline(k)['early_catches'])==(a.batch=='early')]
    if a.batch=='extra':names=EXTRAS
    if a.batch=='new':names=NEW
    tasks=[(n,opt,out,0) for n in names]
    if a.batch=='loss':tasks=[(n,opt,out,v) for n in [base.K,base.S] for v in [.05,.075,.10,.15,.20]]
    with ProcessPoolExecutor(a.workers) as pool:list(pool.map(job,tasks))
