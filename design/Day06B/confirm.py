import sys, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from replay import *
from pilot import setup,stance
MODE='balanced' if 'balanced' in sys.argv else 'stance'
def confirm(n):
 if MODE=='balanced':run.Slew=stance(1.75,1.75)
 else:setup('stance')
 r,z=run.replay(n,g.js(W/'release.json'),True)
 gap=clearance(z['q'][:,7:])
 i,j=np.unravel_index(gap.argmin(),gap.shape)
 out=X/MODE
 r.update(stance_each_mm=1.75,gap_mm=float(gap.min()),at_ms=int(z['tick'][i]),parts=[keys[k] for k in pairs[j]],events=events(z))
 save(out/(n+'.json'),r)
 idx=np.abs(z['tick']-z['tick'][i])<=180
 np.savez_compressed(out/(n+'.npz'),gap=gap.min(axis=1)[idx],**{k:v[idx] for k,v in z.items()})
 print(n,r['pass'],r['valid'],round(r['gap_mm'],4),r['limit_ms'],min(r['margin_pct']),flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(5) as ex:list(ex.map(confirm,cases()))
