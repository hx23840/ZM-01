"""Find the first sampled surface contact on the inward hip sweep, from home outwards."""
from detail import *
def first():
 q,tags=poses();lib=library();m=mesh()
 for w in (66,80):
  tr=transforms(q,w)
  for side in ['L','R']:
   for mode,keys in [('foot',['sole','footbed','toe','heel']),('calf',['calf_cover_a','calf_cover_b'])]:
    for step in range(1,19):
     angle=(-1 if side=='L' else 1)*step
     tag=side+'_hip_roll@'+str(angle);idx=tags.index(tag)
     u={}
     for prefix in 'LR':
      for key in keys:
       k=prefix+'_'+key
       p,r=tr[links[k]]
       u[k]=m[k]@r[idx].T+p[idx]
     pair,v=distance(lib,u,['L_'+k for k in keys],['R_'+k for k in keys],1.)
     yield dict(width_mm=w,moving=side,group=mode,angle_deg=angle,part1=pair[0],part2=pair[1],mm=round(v,7),state='AT_LEAST_1' if v>=1 else 'TOUCH_OR_INTERSECT' if v<1e-7 else 'GAP')
     if v<1e-7:break
if __name__=='__main__':write('inward.csv',first())
