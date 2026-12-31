"""Final W14 policy, uniform across the entire suite. Baseline has no access to the policy."""
from run14 import *
T=R/'release'
STRESS=R/'sensitivity'
def configured():
    return json.loads((ROOT/'release.json').read_text())

def evaluate(task):
    name,loss=task
    trace=(not loss and name in (K,S))
    r=simulate(name,configured(),loss,trace=trace)
    if not early(name):
        ref=record(name)
        assert not r['early_catches'] and all(r[k]==v for k,v in ref.items() if k!='settings')
    p=STRESS/(name+'_'+str(loss)+'.json') if loss else T/(name+'.json')
    p.write_text(json.dumps(r,indent=1,allow_nan=False)+'\n')
    i=int(np.argmin(r['margin_pct']))
    print(name,loss,r['pass'],r['valid'],r['fault'] or '-',r['limit_ms'],r['tilt_deg'],r['slip_mm'],
          AXES[i],*np.round([r['margin_pct'][j] for j in [i,7,12]],3),flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('group',choices=['active','all','one','rest','loss','resume'])
    ap.add_argument('--workers',type=int,default=5)
    ap.add_argument('--name',choices=cases())
    args=ap.parse_args()
    for f in (T,STRESS):f.mkdir(exist_ok=True)
    if args.group=='one':
        assert args.name
        actual=simulate(args.name,configured())
        frozen=record(args.name,T)
        assert actual==frozen
        print('exact match',args.name,actual['pass'],actual['valid'])
    else:
        priority=[K,S,'stress_150_3_R_11','stress_150_3_R_47','stress_150_3_R_201','stress_150_2_L_201']
        names=priority+[n for n in cases() if n not in priority]
        tasks=[]
        if args.group in ('active','all','resume'):
            tasks.extend((n,0) for n in names if early(n))
        if args.group in ('loss','all','resume'):
            tasks.extend((n,loss) for n in [K,S] for loss in [.05,.075,.10,.15,.20])
        if args.group in ('rest','all','resume'):
            tasks.extend((n,0) for n in names if not early(n))
        if args.group=='resume':
            tasks=[(n,l) for n,l in tasks if not (STRESS/(n+'_'+str(l)+'.json') if l else T/(n+'.json')).exists()]
        with ProcessPoolExecutor(args.workers) as pool:list(pool.map(evaluate,tasks))
