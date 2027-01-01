"""C001 evidence intake, offline only. No motion, no approval."""
from shared import *
import sys
import numpy as np
sys.path.insert(0,str(D))
import bench
MODEL='ST-3250-C001'
refs={r['reference']:r for p in [X/'profiles.csv',X/'candidate-profiles.csv',X/'midpoint-profiles.csv'] if p.exists() for r in read(p)}
fields='from_cursor_us joint_rad speed_rad_s shaft_Nm terminal_V current_A case_C fault'.split()
meta='origin model lot serial operator utc reviewer fixture firmware trigger calibration calibration_sha256 frames frames_sha256 raw raw_sha256 reference reference_sha256'.split()
limits='min_V max_V max_abs_A max_C max_abs_Nm max_abs_rad_s min_rad max_rad uncertainty_Nm angle_budget_rad speed_budget_rad_s torque_budget_Nm'.split()
signoff='identity calibration_valid axis_alignment guarding isolated_estop regen_path limits_reviewed independent_encoder anti_alias trigger_verified operator_approval'.split()
def template():return dict.fromkeys(meta+limits+signoff,'')
def review(r,a,ref):
 if r['origin']!='MEASURED':return 'NON_PHYSICAL'
 if r['model']!=MODEL:return 'WRONG_MODEL'
 if any(not str(r[k]).strip() for k in template()):return 'MISSING'
 if any(r[k]!='yes' for k in signoff):return 'HOLD'
 lo,hi,current,temp,cap,speed,q0,q1,u,dq,dv,dt=[float(r[k]) for k in limits]
 if not all(math.isfinite(float(r[k])) for k in limits) or not (6<=lo<hi<=12 and q0<q1 and min(current,temp,cap,speed,u,dq,dv,dt)>0):return 'BAD_LIMIT'
 if a.ndim!=2 or a.shape[1]!=8 or not np.isfinite(a).all():return 'INVALID'
 t,q,v,f,V,I,C,fault=a.T
 if len(a)!=2*len(ref)-1 or not np.all(np.diff(t)==500) or not np.array_equal(t[::2],ref[:,1]*1000):return 'TIMEBASE'
 if fault.any() or V.min()<lo or V.max()>hi or abs(I).max()>=current or max(C)>=temp or abs(f).max()+u>=cap or abs(v).max()>=speed or q.min()<=q0 or q.max()>=q1:return 'HOLD'
 if max(abs(q[::2]-ref[:,2]))>dq or max(abs(v[::2]-ref[:,3]))>dv or max(abs(f[::2]-ref[:,4]))+u>dt:return 'TRACKING'
 return 'WAVE_REVIEW_ONLY'
def check(folder):
 p=Path(folder).resolve()
 try:
  r=js(p/'record.json')
  if not isinstance(r,dict) or set(r)!=set(template()) or any(not isinstance(v,str) or not v.strip() for v in r.values()):return 'MISSING'
  if r['origin']!='MEASURED' or r['reference'] not in refs:return 'NO_EVIDENCE'
  ref=X/r['reference']
  if refs[r['reference']]['sha256']!=r['reference_sha256'] or digest(ref)!=r['reference_sha256']:return 'REFERENCE_MISMATCH'
  hashes=set()
  for k in ('raw','calibration','frames'):
   file=p/r[k]
   if file.is_symlink() or file.resolve().parent!=p or not file.is_file() or not file.stat().st_size:return 'MISSING'
   h=digest(file)
   if h!=r[k+'_sha256'] or h in hashes or h in [x['sha256'] for x in refs.values()]:return 'INVALID_FILE'
   hashes.add(h)
  raw=p/r['raw']
  with raw.open() as f:
   if f.readline().strip()!=','.join(fields):return 'SCHEMA'
  return review(r,np.loadtxt(raw,delimiter=',',skiprows=1,ndmin=2),np.loadtxt(ref,delimiter=',',skiprows=1))
 except (OSError,ValueError,KeyError,TypeError,IndexError):return 'INVALID'
def test():
 (X/'record.json').write_text(json.dumps(template(),indent=2)+'\n')
 (X/'raw-template.csv').write_text(','.join(fields)+'\n')
 assert check(X)=='MISSING'
 assert 'MISSING' in bench.check(D/'bench-input.csv')
 outcomes={'empty_record':check(X),'W15_100_cells':bench.check(D/'bench-input.csv')}
 # Unit fixtures exist only in memory. Never load simulated files as evidence.
 r=dict.fromkeys(template(),'yes');r.update(origin='MEASURED',model=MODEL)
 r.update(zip(limits,[7,11,2,40,3,5,-2,2,.01,.01,.02,.03]))
 a=np.array([[t,0,0,.5,10,.1,25,0] for t in range(0,2500,500)],float)
 ref=np.array([[t,t,0,0,.5,1] for t in range(3)])
 def case(k,expected,x=r,y=a):
  v=review(x,y,ref);assert v==expected,(k,v);outcomes[k]=v
 case('aligned_unit_fixture','WAVE_REVIEW_ONLY')
 for k,v,e in [('origin','SIM','NON_PHYSICAL'),('model','C018','WRONG_MODEL'),('isolated_estop','no','HOLD'),('operator_approval','','MISSING'),('max_C','nan','BAD_LIMIT'),('uncertainty_Nm',0,'BAD_LIMIT')]:
  case(k,e,dict(r,**{k:v}))
 for k,v,e in [(0,1,'TIMEBASE'),(1,1,'TRACKING'),(2,1,'TRACKING'),(3,-.5,'TRACKING'),(4,12,'HOLD'),(5,-2,'HOLD'),(6,40,'HOLD'),(7,1,'HOLD'),(4,np.nan,'INVALID')]:
  b=a.copy();b[2,k]=v;case(fields[k]+str(v),e,y=b)
 case('dropped_sample','TIMEBASE',y=a[:-1])
 rows=read(D/'bench-input.csv');assert len(rows)==100
 assert bench.evaluate(rows[:-1])=='UNCOVERED';outcomes['missing_direction']='UNCOVERED'
 write('intake-tests.csv',[dict(synthetic=k,result=v) for k,v in outcomes.items()])
if __name__=='__main__':
 if len(sys.argv)==1:test()
 else:print(check(sys.argv[1]))
