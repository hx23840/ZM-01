"""All foot-linked parts, plus a conservative bound for the interpolated path."""
from gait import *
from shared import write
def models():
 m=g.mesh();bounds=[];parts=[]
 for s in 'LR':
  body=s+'_ankle_roll'
  other=[k for k in m if g.links[k]==body and k not in keys]
  for group in [[k] for k in keys if k[0]==s]+[other]:
   points=np.concatenate([m[k].reshape(-1,3) for k in group])
   lo=points.min(0);hi=points.max(0)
   bounds.append((body,lo,hi))
   parts.append(dict(link=body,parts=' '.join(group),count=len(group),lo_mm=' '.join(map(str,lo)),hi_mm=' '.join(map(str,hi))))
 write('foot-parts.csv',parts)
 assert len(bounds)==10 and sum(k['count'] for k in parts)==34
 return bounds
def screen(tag,bounds,lib):
 z=np.load(X/f't02_{tag}.npz');q=z['values'][:,13:28]
 idx=np.array(list(itertools.product(range(5),range(5,10))),'i')
 extra=np.where((idx[:,0]==4)|(idx[:,1]==9))[0]
 min_gap=np.empty(len(q));spare=np.empty(len(q))
 for a in range(0,len(q),4096):
  x=q[a:a+4096];tr=g.transforms(x,66);n=len(x)
  buf=np.empty((n,10,15))
  for k,(name,lo,hi) in enumerate(bounds):
   p,r=tr[name];buf[:,k,:3]=p+r@((lo+hi)/2)
   buf[:,k,3:12]=r.transpose(0,2,1).reshape(-1,9);buf[:,k,12:]=(hi-lo)/2
  out=np.empty((n,len(idx)))
  lib.clearance(n,10,len(idx),buf.ctypes.data,idx.ctypes.data,out.ctypes.data)
  min_gap[a:a+n]=out.min(axis=1);spare[a:a+n]=out[:,extra].min(axis=1)
 assert np.allclose(min_gap,np.minimum(z['gap'],spare),rtol=0,atol=1e-7)
 radii=[]
 for s in 'LR':
  r=max(np.linalg.norm(np.maximum(abs(lo),abs(hi))) for b,lo,hi in bounds if b[0]==s)
  vectors=[np.linalg.norm(v) for k,_,v,_,_ in g.J if k.startswith(s+'_')][:5]
  radii.extend([sum(vectors[i+1:])+r for i in range(5)])
 # Each half-interval lies within half the total path bound of an endpoint.
 travel=np.sum(abs(np.diff(q[:,:10],axis=0))*radii,axis=1)
 lower=np.minimum(min_gap[:-1],min_gap[1:])-.5*travel
 i=int(lower.argmin())
 return dict(trial=tag,samples=len(q),pairs=len(idx),all_mm=min_gap.min(),hardware_to_opposite_mm=spare.min(),interval_start_ms=i+1,endpoint_min_mm=min(min_gap[i:i+2]),travel_bound_mm=travel[i],linear_bound_mm=lower[i],uncertified_intervals=int(sum(lower<3)),goal_mm=3,decision='CERTIFIED_LINEAR_ONLY' if min(lower)>=3 else 'BELOW_OR_UNCERTIFIED')
if __name__=='__main__':
 b=models();lib=g.library()
 rows=[screen(k,b,lib) for k in [0,'balanced','candidate','midpoint']]
 write('interpolation.csv',rows)
 print([(r['trial'],r['linear_bound_mm']) for r in rows])
