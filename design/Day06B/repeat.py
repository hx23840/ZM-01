"""One C001, one environment, three independent repeats per signed coverage row."""
from shared import *
import sys
def audit(rows,base):
 expected=read(X/'repeat-sheet.csv')
 index={(r['cell'],r['repeat']):r for r in expected}
 if not rows:return 'MISSING'
 if any(set(r)!=set(expected[0]) for r in rows):return 'INVALID'
 if any(r['model']!='ST-3250-C001' for r in rows):return 'WRONG_MODEL'
 keys=[(r['cell'],r['repeat']) for r in rows]
 if len(keys)!=len(set(keys)):return 'DUPLICATE'
 if set(keys)!=set(index):return 'UNCOVERED'
 flags=set();units=set();captures=set()
 for r,k in zip(rows,keys):
  if any(r[f]!=v for f,v in index[k].items() if v!=''):return 'MISMATCH'
  if any(not str(v or '').strip() for v in r.values()):return 'MISSING'
  units.add((r['unit'],r['lot'],r['environment_id']))
  try:
   q=[float(r[f]) for f in 'measured_from measured_through peak_Nm peak_U_Nm sustained_Nm sustained_U_Nm'.split()]
   lo,hi,p,u,h,w=q
   if not all(map(math.isfinite,q)) or min(q)<0 or min(u,w)<=0 or hi<lo:return 'INVALID'
   if lo>float(r['from_rad_s']) or hi<float(r['through_rad_s']):flags.add('UNCOVERED')
   if p-u<float(r['peak_lower_min_Nm']) or h-w<=float(r['rms_lower_gt_Nm']):flags.add('SHORTFALL')
   if r['result']!='REVIEWED':flags.add('HOLD')
   for f in ['raw_file','calibration']:
    path=base/r[f]
    if path.is_symlink() or path.resolve().parent!=base or not path.is_file() or not path.stat().st_size:flags.add('NO_FILES');continue
    if f=='raw_file':
     key=(r['cell'],digest(path))
     if key in captures:flags.add('REUSED_REPEAT')
     captures.add(key)
  except (OSError,TypeError,ValueError):return 'INVALID'
 if len(units)!=1:flags.add('MIXED')
 return '|'.join(sorted(flags)) or 'DOCUMENT_REVIEW_ONLY'
if __name__=='__main__':
 p=Path(sys.argv[1] if len(sys.argv)>1 else X/'repeat-sheet.csv').resolve()
 print(audit(read(p),p.parent))
