"""Use supporting-axis lower bounds to prune sole-to-sole mesh distance calls."""
from detail import *
def solve():
 lib=library();m=mesh();q,tags=poses()
 for w in (66,80):
  tr=transforms(q[:8660],w)
  blocks=np.empty((8660,2,15));group=['L_sole','R_sole']
  for i,k in enumerate(group):
   p,r=tr[links[k]];low=m[k].min((0,1));high=m[k].max((0,1))
   blocks[:,i,:3]=p+r@((low+high)*.5)
   blocks[:,i,3:12]=r.transpose(0,2,1).reshape(-1,9)
   blocks[:,i,12:]=(high-low)*.5
  bound=np.empty(8660);pair=np.array([0,1],'i')
  lib.clearance(8660,2,1,blocks.ctypes.data,pair.ctypes.data,bound.ctypes.data)
  best=50.;worst=None;checks=0
  assert bound.min()>0
  for idx in bound.argsort():
   if bound[idx]>best+1e-6:break
   u={}
   for k in group:
    p,r=tr[links[k]];u[k]=m[k]@r[idx].T+p[idx]
   _,v=distance(lib,u,group[:1],group[1:],best)
   if v<best:best=v;worst=idx
   checks+=1
  yield dict(width_mm=w,samples=8660,mesh_queries=checks,bound_pruned=8660-checks,sole_mesh_min_mm=best,worst=tags[worst],sat_lower_mm=min(bound))
if __name__=='__main__':write('soles.csv',solve())
