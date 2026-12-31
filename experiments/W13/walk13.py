"""Re-run the W12 free-base plant with a revised stance. No change to pass criteria."""
from pathlib import Path
import sys,json,csv,contextlib,io
from concurrent.futures import ProcessPoolExecutor
ROOT=Path(__file__).resolve().parent
R=ROOT/'results'
BASE=ROOT.parent/'W12'
C=BASE/'results/limited'
sys.path.insert(0,str(BASE))
from replay12 import Platform,evaluate,physics,AXES,np,mj
physics.M=BASE/'model'

def cases():
    return [r['name'] for r in csv.DictReader((C/'comparison.csv').open())]

def trial(name,params,loss=0,indices=(2,7),verbose=False):
    c=json.loads((C/(name+'.json')).read_text())['settings']
    c['balance'].update(params)
    original=Platform.__init__
    def init(s,c,measured=None):
        original(s,c,measured)
        s.rated[list(indices)]*=1-loss
        s.stall[list(indices)]*=1-loss
    Platform.__init__=init
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            r=evaluate(c,False)
    finally:Platform.__init__=original
    r['w13_derating']={'loss':loss,'axes':[AXES[i] for i in indices]}
    if verbose:print(name,r['pass'],r['valid'],r['fault'],r['slip_mm'],r['tilt_deg'],r['peak_axis'],r['peak_Nm'],r['limit_ms'],r['peak_yaw_deg'],r['y_mm'],flush=True)
    return r

def batch(t):
    tag,name,params,loss=t
    r=trial(name,params,loss,verbose=True)
    (R/tag/(name+'.json')).write_text(json.dumps(r,indent=1,allow_nan=False)+'\n')

if __name__=='__main__':
    tag=sys.argv[1]
    params=json.loads(sys.argv[2])
    loss=float(sys.argv[3]) if len(sys.argv)>3 else 0.
    (R/tag).mkdir(exist_ok=True)
    names=sys.argv[4:] or cases()
    with ProcessPoolExecutor(5) as pool:
        list(pool.map(batch,[(tag,n,params,loss) for n in names]))
