"""Screen straight bit entry at staged subassembly before shells and opposite limbs."""
from detail import *
def sequence():
 m=mesh();lib=library();q,tags=poses()
 access=read(D/'access.csv')
 for w in (66,80):
  tr=transforms(q,w);u=placed(m,w,tr,8661)
  for r in read(D/'interfaces.csv'):
   k=r['cad_id'];j=r['joint'];side=j[:2];b=links[r['motor']]
   orig=next(v for v in access if v['pose']=='home' and v['width_mm']==str(w) and v['part']==k)
   if r['type']=='housing':
    # Check motor bank in its cradle before the outer panels, toe and opposing forks.
    keys=[z for z in u if links[z]==b and (z==r['support'] or z.startswith(side+'M')) and z!=k]
    stage='A cradle + motors'
   else:
    # Attach hubs and their center screws before installing radial screws and forks.
    hub=side+'hub'+r['motor'][-1]
    keys=[z for z in u if z.startswith(hub) or (links[z]==b and (z==r['support'] or z.startswith(side+'M'))) or (z.endswith('keeper') and z.startswith(k.rsplit('_',2)[0]+'_') and z!=k)]
    stage='B hub + cradle bank'
   assert k not in keys and r['motor'] in keys
   t=tree(u,lib,keys)
   x=r['tool_direction'];axis='XYZ'.index(x[1]);sign=1 if x[0]=='+' else -1
   cen=(m[k].min((0,1))+m[k].max((0,1)))*.5
   cen[axis]=(m[k].max if sign>0 else m[k].min)((0,1))[axis]
   p,rot=tr[links[k]];start=rot[8661]@cen+p[8661]+offsets(w).get(k,0);v=rot[8661,:,axis]*sign
   a,idx=query(lib,t,[[start+v*1.5,start+v*58.5]],12);lib.release(t)
   yield dict(width_mm=w,joint=j,cad_id=k,assembled_screen=orig['screen'],assembled_nearest=orig['nearest'],stage=stage,probe_mm=3,length_mm=60,staged_gap_mm=round(a[0]-1.5,6),censored=idx[0]<0,nearest=keys[idx[0]] if idx[0]>=0 else '',state='STAGE_CLEAR' if a[0]>1.50001 else 'CHECK_SEQUENCE',included_parts=' '.join(keys))
if __name__=='__main__':write('sequence.csv',sequence())
