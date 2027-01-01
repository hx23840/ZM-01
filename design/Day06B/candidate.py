from confirm import *
import os
MODE='midpoint' if 'midpoint' in sys.argv else 'candidate'
def selected():
 if MODE=='midpoint':return 1.625
 for d in (1.5,1.625,2.):
  r=g.js(X/'pilot'/('heading_'+str(d)+'.json'))
  if r['pass'] and r['gap_mm']>=3:return d
 raise ValueError('No heading candidate')
def trial(n):
 d=selected();run.Slew=stance(d,d)
 r,z=run.replay(n,g.js(W/'release.json'),True)
 gap=clearance(z['q'][:,7:]);i,j=np.unravel_index(gap.argmin(),gap.shape)
 out=X/MODE
 r.update(each_mm=d,gap_mm=float(gap.min()),at_ms=int(z['tick'][i]),parts=[keys[k] for k in pairs[j]],events=events(z))
 save(out/(n+'.json'),r)
 idx=np.abs(z['tick']-z['tick'][i])<=180
 np.savez_compressed(out/(n+'.npz'),gap=gap.min(axis=1)[idx],**{k:v[idx] for k,v in z.items()})
 assert np.array_equal(z['tick'],np.arange(1,len(gap)+1))
 np.save(Path(os.environ['T'])/(('case-' if MODE=='candidate' else 'midpoint-')+n+'.npy'),np.stack([z['q'][:,7:17],z['speed'][:,:10],z['torque'][:,:10],z['limit'][:,:10]],axis=2))
 print(n,r['pass'],r['valid'],round(r['gap_mm'],4),r['limit_ms'],min(r['margin_pct']),flush=True)
if __name__=='__main__':
 print('selected',selected(),flush=True)
 names=cases()
 names=sorted(names,key=lambda n: (n not in ['trimmed_combined_83_holdout_2','saw_120_45','varied_95_40','wave_95_40','saw_130_35'],-g.record(n)['time_ms']))
 with ProcessPoolExecutor(5) as ex:list(ex.map(trial,names))
