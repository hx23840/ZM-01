"""Offline evidence screening only. Never emits servo commands or a release decision."""
from common import *
from collections import Counter
def cells():
 for x in read(D/'leg-demand.csv'):
  top=float(x['speed_rad_s'])
  for lo in range(math.ceil(top)):
   for d in ['+','-']:
    for t in ['+','-']:
     yield dict(joint=x['joint'],model=C,bin_id=lo+1,above_rad_s=lo,through_rad_s=min(top,lo+1),speed_sign=d,torque_sign=t,mode='drive' if d==t else 'brake',peak_lower_min_Nm=x['peak_lower_screen_Nm'],rms_lower_gt_Nm=x['rms_Nm'])
def template():
 for r in cells():
  yield dict(r,**dict.fromkeys('unit lot trace calibration measured_from measured_through peak_Nm peak_U_Nm sustained_Nm sustained_U_Nm terminal_min_V terminal_max_V max_case_C safe_case_C backlash_deg delay_ms range_verified waveform_ok thermal_stable duty_ok supply_ok no_faults'.split(),''))
def key(r):return tuple(str(r[k]) for k in ('joint','bin_id','speed_sign','torque_sign'))
def evaluate(rows):
 expected={key(r):r for r in template()}
 if not rows:return 'UNCOVERED'
 if any(set(r)!=set(next(iter(expected.values()))) for r in rows):return 'INVALID'
 if any(r['model']!=C for r in rows):return 'MODEL_MISMATCH'
 if len(set(map(key,rows)))!=len(rows):return 'DUPLICATE'
 if set(map(key,rows))!=set(expected):return 'UNCOVERED'
 flags=set();units=set()
 for r in rows:
  ref=expected[key(r)]
  if any(str(r[k])!=str(v) for k,v in ref.items() if v!=''):return 'RANGE_MISMATCH'
  if any(not str(v).strip() for v in r.values()):flags.add('MISSING');continue
  units.add((r['unit'],r['lot']))
  try:
   lo,hi,pk,u,rms,ur,vlo,vhi,hot,limit,lash,delay=values=[float(r[k]) for k in 'measured_from measured_through peak_Nm peak_U_Nm sustained_Nm sustained_U_Nm terminal_min_V terminal_max_V max_case_C safe_case_C backlash_deg delay_ms'.split()]
  except (TypeError,ValueError):return 'INVALID'
  if min(values)<0 or not all(map(math.isfinite,values)) or min(u,ur,delay)<=0 or hi<lo or vlo>vhi:return 'INVALID'
  if lo>float(ref['above_rad_s']) or hi<float(ref['through_rad_s']) or r['range_verified']!='yes':flags.add('UNCOVERED')
  if any(r[k]!='yes' for k in 'waveform_ok thermal_stable duty_ok supply_ok no_faults'.split()) or hot>=limit or vlo<6 or vhi>12:flags.add('HOLD')
  if pk-u<float(ref['peak_lower_min_Nm']) or rms-ur<=float(ref['rms_lower_gt_Nm']):flags.add('SHORTFALL')
  if lash>.16 or delay>27:flags.add('REMODEL')
 if len(units)>1:return 'MIXED_UNITS'
 return '|'.join(sorted(flags)) or 'REVIEW_ONLY'
def check(path):
 with Path(path).open(encoding='utf-8-sig',newline='') as f:
  rd=csv.DictReader(f)
  if not rd.fieldnames or len(rd.fieldnames)!=len(set(rd.fieldnames)):return 'INVALID'
  return evaluate(list(rd))
def tests():
 # Synthetic numbers exercise decisions only. Never saved as measurements.
 a=list(template());assert len(a)==100
 fake=[dict(x,unit='TEST',lot='TEST',trace='synthetic',calibration='synthetic',measured_from=x['above_rad_s'],measured_through=x['through_rad_s'],peak_Nm=2,peak_U_Nm=.01,sustained_Nm=1,sustained_U_Nm=.01,terminal_min_V=10,terminal_max_V=11,max_case_C=25,safe_case_C=45,backlash_deg=.1,delay_ms=25,range_verified='yes',waveform_ok='yes',thermal_stable='yes',duty_ok='yes',supply_ok='yes',no_faults='yes') for x in a]
 cases=[('blank',a,'MISSING'),('full synthetic',fake,'REVIEW_ONLY'),('cutoff 3',[x for x in fake if x['bin_id']!=4],'UNCOVERED'),('missing reverse',[x for x in fake if x['speed_sign']=='+'],'UNCOVERED'),('missing brake',[x for x in fake if x['mode']=='drive'],'UNCOVERED'),('duplicate',fake+[fake[0]],'DUPLICATE')]
 for k,v,e in [('model','ST-3215-C018','MODEL_MISMATCH'),('peak_Nm',1,'SHORTFALL'),('measured_through',.1,'UNCOVERED'),('sustained_Nm',.1,'SHORTFALL'),('peak_U_Nm',-1,'INVALID'),('measured_from','nan','INVALID'),('thermal_stable','no','HOLD'),('delay_ms',32,'REMODEL'),('trace','','MISSING'),('unit','other','MIXED_UNITS'),('through_rad_s',4,'RANGE_MISMATCH')]:
  cases.append((k,[dict(fake[0],**{k:v})]+fake[1:],e))
 for label,x,expect in cases:
  actual=evaluate(x);assert actual==expect,(label,actual,expect)
  yield dict(synthetic_fixture=label,expected=expect,observed=actual)
if __name__=='__main__':
 if len(sys.argv)>1:
  state=check(sys.argv[1]);print(state);sys.exit(0 if state=='REVIEW_ONLY' else 1)
 write('bench-coverage.csv',cells())
 if not (D/'bench-input.csv').exists():write('bench-input.csv',template())
 write('bench-tests.csv',tests())
 print(len(list(cells())),check(D/'bench-input.csv'),len(read(D/'bench-tests.csv')))
