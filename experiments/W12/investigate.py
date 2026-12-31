"""Keep individual foot outcomes for locating slips. Tune only on holdout_1."""
from replay12 import OUT, RECORDS, REVISED, json, Platform, evaluate, ProcessPoolExecutor, write_csv
from platform_test import trial

def study(cap):
    c=json.loads((RECORDS/'holdout_1.json').read_text())['settings']
    c['balance']={'cap':cap}
    s=Platform(c)
    r=trial(c,s)
    rows=[dict(i=i+1,**v,**{k:w for k,w in info.items() if k not in ('step','ms')})
          for i,(v,info) in enumerate(zip(s.steps,s.gait.history))]
    write_csv('steps_'+str(cap)+'.csv',rows)
    print(cap,r['valid'],max(x['slip_mm'] for x in rows),[x for x in rows if not x['ok']],s.yaw_peak,s.data.qpos[1]*1000,flush=True)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:list(pool.map(study,[2.6,2.0,1.5] if REVISED else [2.6]))
