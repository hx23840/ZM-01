"""Unpowered measurement requirements only. Bounds in mm, never defaults for actual values."""
from shared import *
import sys
budget=read(X/'interpolation.csv')
fields='left_inward_mm right_inward_mm left_flex_mm right_flex_mm pair_uncertainty_mm motion_error_mm'.split()
proof='unit lot fixture calibration raw_evidence reference_pose reviewer'.split()
def review(r):
 if r.get('trial') not in {b['trial'] for b in budget}:return 'UNKNOWN_REVISION'
 if any(not str(r.get(k) or '').strip() for k in fields+proof):return 'MISSING'
 try:v=[float(r[k]) for k in fields]
 except (TypeError,ValueError):return 'INVALID'
 if not all(math.isfinite(x) and x>=0 for x in v) or v[4]<=0:return 'INVALID'
 g=float(next(b['linear_bound_mm'] for b in budget if b['trial']==r['trial']))
 if g<3 or g-sum(v)<1:return 'HOLD'
 return 'DIMENSION_REVIEW_ONLY'
if __name__=='__main__':
 if len(sys.argv)>1:
  for r in read(sys.argv[1]):print(r.get('trial'),review(r))
 else:
  rows=[];checks=[]
  for b in budget:
   g=float(b['linear_bound_mm'])
   r=dict(trial=b['trial'],critical_ms=b['interval_start_ms'],lower_mm=g,total_loss_ceiling_mm=g-1,**dict.fromkeys(fields+proof,''))
   assert review(r)=='MISSING';rows.append(r)
   for label,values,expected in [('example',[.4,.4,.4,.4,.2,.2],'DIMENSION_REVIEW_ONLY' if g>=3 else 'HOLD'),('unknown',[.4,.4,.4,.4,0,.2],'INVALID'),('excess',[1,1,1,1,.2,.2],'HOLD')]:
    sample={**r,**dict.fromkeys(proof,'SYNTHETIC'),**dict(zip(fields,map(str,values)))}
    result=review(sample);assert result==expected
    checks.append(dict(trial=r['trial'],test=label,result=result))
  write('M5.csv',rows);write('M5-tests.csv',checks)
