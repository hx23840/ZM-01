from gait import *
def events(z):
 v=z['speed'][:,:10];t=z['torque'][:,:10];c=z['limit'][:,:10]
 assert np.all(np.diff(z['tick'])==1) and np.isfinite([v,t,c]).all()
 rows=[]
 def point(k,i,kind,mask):
  return [k,kind,int(z['tick'][i]),float(v[i,k]),float(t[i,k]),float(c[i,k]),int(mask.sum())]
 for k in range(10):
  w=v[:,k];f=t[:,k]
  for kind,y in [('peak',abs(f)),('speed',abs(w)),('fraction',abs(f)/c[:,k])]:
   rows.append(point(k,y.argmax(),kind,y>=.95*y.max()))
  for b in range(int(abs(w).max())+1):
   zone=(abs(w)>=b)&(abs(w)<b+1)
   for s in [1,-1]:
    for d in [1,-1]:
     m=zone&((w>=0)==(s>0))&((f>=0)==(d>0))
     if m.any():rows.append(point(k,np.where(m,abs(f),-1).argmax(),str(b)+('+' if s>0 else '-')+('+' if d>0 else '-'),m))
 return rows
def job(args):
 mm,n=args
 run.Slew=controller(mm) if mm else Slew
 r,z=run.replay(n,g.js(W/'release.json'),True)
 gap=clearance(z['q'][:,7:])
 i,j=np.unravel_index(gap.argmin(),gap.shape)
 out=X/('results'+(str(mm) if mm!=3 else ''))
 r.update(mm=mm,gap_mm=float(gap.min()),at_ms=int(z['tick'][i]),parts=[keys[k] for k in pairs[j]],events=events(z))
 save(out/(n+'.json'),r)
 if not r['pass'] or gap.min()<3 or r['limit_ms'] or n in (run.HIP,run.ROLL,run.ANKLE,run.base.K,'level'):
  idx=np.abs(z['tick']-z['tick'][i])<=180
  np.savez_compressed(out/(n+'.npz'),gap=gap.min(axis=1)[idx],**{k:v[idx] for k,v in z.items()})
 print(n,r['pass'],r['valid'],round(r['gap_mm'],4),r['limit_ms'],min(r['margin_pct']),flush=True)
def cases():
 names=list(dict.fromkeys(r['case'] for r in g.read(D/'leg-runs.csv')))
 assert len(names)==124
 first=[run.HIP,run.ROLL,run.ANKLE,run.base.K,run.base.S]
 return first+[n for n in names if n not in first]
if __name__=='__main__':
 mm=int(sys.argv[1])
 with ProcessPoolExecutor(6) as ex:list(ex.map(job,[(mm,n) for n in cases()]))
