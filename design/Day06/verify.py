"""Independent checks on the evidence. A passing check means file integrity, not hardware acceptance."""
from common import *
from collections import Counter
import xml.etree.ElementTree as ET
import mujoco as mj
from PIL import Image
import geometry as geo,loads,bench,timing
def check():
 checks=[]
 def test(i,title,result):
  if not result:raise AssertionError((i,title))
  checks.append(dict(deliverable=i,assertion=title,status='PASS'))
 x=read(D/'interfaces.csv')
 test('01','40 unique CAD IDs, C001 only',len(set(v['cad_id'] for v in x))==len(x)==40 and all(v['model']==C and v['inspection']=='MISSING' for v in x))
 test('01','2 housing and 2 center retainers per axis',Counter((v['joint'],v['type']) for v in x)==Counter({(j,t):2 for j in names for t in ('housing','retainer')}))
 test('01','10 rear lengths not asserted',sum(v['candidate_length_mm']=='UNKNOWN' for v in x)==10)
 test('01','blind housing/retainer substitution excluded',len(set(v['motor'] for v in x))==10 and all(v['cad_id'] in geo.links for v in x))
 p=read(D/'pelvis.csv')
 test('02','nominal and moved holes',Counter((v['width_mm'],v['decision']) for v in p)=={('66','NOMINAL'):8,('80','RELOCATE'):8} and sorted(float(r['offset_to_nearest_hole_mm']) for r in p[8:])==[4]*4+[7]*4)
 q,tags=geo.poses()
 test('03','pose count and order',len(q)==9731 and len(set(tags))==len(tags) and [v['pose'] for v in read(D/'poses.csv')]==tags)
 mod=mj.MjModel.from_xml_path(str(M/'model/flat.xml'));data=mj.MjData(mod)
 test('03','joint IDs and ranges match W12',all(mod.joint(i+1).name==j[0] and np.allclose(mod.jnt_range[i+1],np.radians(j[-1])) for i,j in enumerate(geo.J)))
 # Independent FK via MuJoCo. All T02 samples, zero, home and sweep.
 tr=geo.transforms(q,66);worst=0
 pos=np.stack([tr[mod.body(i).name][0] for i in range(1,mod.nbody)],axis=1)
 rot=np.stack([tr[mod.body(i).name][1] for i in range(1,mod.nbody)],axis=1)
 data.qpos[:7]=[0,0,0,1,0,0,0]
 for j,z in enumerate(q):
  data.qpos[7:]=z;mj.mj_kinematics(mod,data)
  worst=max(worst,np.max(abs(data.xpos[1:]*1000-pos[j])),np.max(abs(data.xmat[1:].reshape(-1,3,3)-rot[j])))
 test('03','MuJoCo vs independent FK max error below 1e-8 mm or matrix units',worst<1e-8)
 print('Max FK discrepancy',worst)
 raw=read(H/'T02.csv')
 test('03','pose timestamps and all 15 angles match T02',len(raw)==8660 and all(int(v['tick_ms'])==5*(i+1) for i,v in enumerate(raw)) and np.max(abs(np.array([[float(r[j[0]+'_rad']) for j in geo.J] for r in raw])-q[:8660]))<5.1e-10)
 test('03','mesh ring approximation below 0.00124 mm on 32 measured circles',len(read(D/'mesh-error.csv'))==32 and max(float(r['chord_plus_rounding_mm']) for r in read(D/'mesh-error.csv'))<.00124)
 z=read(D/'clearance.csv');assert len(z)==2616
 for width in ['66','80']:
  a=[r for r in z if r['width_mm']==width]
  test('03',width+' mm, four sections and 327 pairs',len({(v['section'],v['part_a'],v['part_b']) for v in a})==1308)
  test('03',width+' mm, T02 screens and independent limit cases',sum(int(r['samples']) for r in a if r['section']=='T02')==327*8660 and not any(int(r['overlaps']) for r in a if r['section']=='T02') and sum(int(r['overlaps'])>0 for r in a if r['section']=='sweep')==22)
  rows=[v for v in read(D/'wires.csv') if v['width_mm']==width and v['section']=='T02']
  test('03',width+' mm, leg routes and archived worst overlaps',len(rows)==10 and all(int(v['samples'])==8660 and float(v['residual_mm'])>=0 for v in rows) and sorted(int(v['overlaps']) for v in rows if int(v['overlaps']))==([] if width=='66' else [634,676]))
  test('03',width+' mm, access before and after staging',sum(v['width_mm']==width and v['pose']=='home' and v['screen']=='CHECK_SEQUENCE' for v in read(D/'access.csv'))==28 and sum(v['width_mm']==width and v['state']=='STAGE_CLEAR' for v in read(D/'sequence.csv'))==40)
  sole=next(r for r in read(D/'soles.csv') if r['width_mm']==width)
  test('03',width+' mm, signed bound vs triangle distance',sole['worst']=='t31130' and 0<=float(sole['sole_mesh_min_mm'])-float(sole['sat_lower_mm'])<.003 and int(sole['mesh_queries'])+int(sole['bound_pruned'])==8660)
  test('03',width+' mm, inward sole intersection on both sides',sorted(int(r['angle_deg']) for r in read(D/'inward.csv') if r['group']=='foot' and r['width_mm']==width and r['state']=='TOUCH_OR_INTERSECT')==([-2,2] if width=='66' else [-5,5]))
 z=read(D/'leg-runs.csv')
 test('04','1240 unique joint/case combinations',len(z)==len(set((v['case'],v['joint']) for v in z))==1240 and Counter(v['series'] for v in z)=={'comparison':1000,'retest':80,'holdout':160})
 for r in z:
  a=record(r['case']);i=names.index(r['joint'])
  assert all(float(r[k])==a[f][i] for k,f in fields.items())
 test('04','10 separate derating trials and one failure at 70 ms',len(read(D/'derating.csv'))==100 and [int(r['axis_limit_ms']) for r in read(D/'derating.csv') if r['walk']=='False' and r['joint']=='R_knee']==[70])
 ev=read(D/'events.csv')
 test('04','40 linked events',len(ev)==40 and all((P/v['source']).is_file() for v in ev))
 k=next(v for v in ev if v['metric']=='speed_rad_s' and v['joint']=='R_knee')
 test('04','knee speed and signed torque at 7811 ms',k['tick_ms']=='7811' and abs(float(k['torque_Nm'])+.2770199307)<1e-8 and abs(float(k['speed_rad_s'])+3.009605336)<1e-8)
 for f in ['bench-coverage.csv','bench-input.csv']:
  test('05',f+' complete 25 bins x 4 quadrants',Counter(bench.key(x) for x in read(D/f))==Counter(bench.key(x) for x in bench.cells()))
 test('05','synthetic rejection tests and empty input',list(bench.tests())==read(D/'bench-tests.csv') and bench.check(D/'bench-input.csv')=='MISSING')
 test('06','24 timings including bounds and timeout cases',read(D/'timing-scenarios.csv')==[{k:str(v) for k,v in r.items()} for r in timing.scenarios()])
 t=read(D/'timing.csv');test('06','4 wire budgets recomputed',len(t)==4 and all(int(r['wire_floor_us'])==(8+37*int(r['axes']))*10==int(r['period_us'])-int(r['best_slack_us']) for r in t))
 for key in ['fit-66-80','worst-poses','datum','loads','timing']:
  ET.parse(D/(key+'.svg'))
  with Image.open(D/(key+'.png')) as a:a.verify()
 test('07','5 SVG and PNG pairs readable',True)
 if (D/'review.md').exists():
  import re
  for n in ('review.md','review.en.md','RUN.md'):
   for url in re.findall(r'\]\(([^)]+)\)',(D/n).read_text()):
    assert (D/url).is_file(),url
  test('07','bilingual links, measurements and review row paths',len(read(D/'measurements.csv'))>=7 and len(read(P/'plan/day06-review.csv'))==7 and all((D/n).is_file() for r in read(P/'plan/day06-review.csv') for n in list(r.values())[8].split('|')))
 write('verification.csv',checks)
 print('Integrity checks passed',len(checks))
if __name__=='__main__':check()
