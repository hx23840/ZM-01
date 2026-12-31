"""Additional bias and timing draws after locking final.json. Same 5 N, 80 ms push."""
from mid14 import *
from hashlib import sha256
import run14,contextlib,io
FROZEN=sha256((ROOT/'final.json').read_bytes()).hexdigest()
SEEDS=(701,809,907,1009)
def sample(job):
    n,seed=job
    assert seed not in {record(k)['settings'].get('rep') for k in cases()}
    orig=run14.trial
    def inject(name,params,loss,indices):
        assert not loss
        c=record(name)['settings']
        assert c['errors']=='joint' and c['pulse'][2]==150
        c.update(name='new_'+name.rsplit('_',1)[0]+'_'+str(seed),rep=seed)
        c['balance'].update(params)
        with contextlib.redirect_stdout(io.StringIO()):
            r=platform_test.evaluate(c,False)
        r.update(policy_sha256=FROZEN)
        return r
    run14.trial=inject
    try:r=simulate(n,configured())
    finally:run14.trial=orig
    tag=r['settings']['name']
    (R/'unseen'/(tag+'.json')).write_text(json.dumps(r,indent=1,allow_nan=False)+'\n')
    print(tag,r['pass'],r['valid'],r['tilt_deg'],r['margin_pct'][7],r['margin_pct'][12],flush=True)
    return dict(case=tag,seed=seed,passed=r['pass'],steps=r['valid'],tilt_deg=r['tilt_deg'],slip_mm=r['slip_mm'],
        fault=r['fault'],limit_ms=r['limit_ms'],recovery_ms=r.get('recovery_ms'),
        knee_pct=r['margin_pct'][7],shoulder_pct=r['margin_pct'][12])
if __name__=='__main__':
    (R/'unseen').mkdir(exist_ok=True)
    with ProcessPoolExecutor(2) as pool:save(R/'unseen.csv',pool.map(sample,[(n,i) for i in SEEDS for n in (K,S)]))
