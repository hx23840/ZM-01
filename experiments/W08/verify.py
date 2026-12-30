"""Verify W08 evidence and regenerate the comparison table. --repeat runs fresh physics."""
import argparse
from campaign import *
from checks import challenge
from extended import extended
from pairs import variants
from boundary import boundary
from cautious import cautious
from routes_test import candidates
from confirm15 import confirm
def read(k):return json.loads((R/(k+'.json')).read_text())
def check():
 assert __debug__
 for mode in ('flat','ridge'):
  xml=config(mode=mode)[0]
  assert xml.strip()==(M/(mode+'.xml')).read_text().strip()
  m=mj.MjModel.from_xml_string(xml)
  assert m.nu==15 and abs(m.body_mass.sum()-2.76865027)<1e-7
 assert read('reimport')=={'solids':481,'invalid':0}
 waist=read('waist')
 assert len([k for k in waist if 'lock' in k])==4
 assert not any(v['overlaps'] for v in waist.values() if type(v)==dict)
 assert not waist['pull_0'] and not waist['pull_1.5'] and waist['pull_1.75']==['chest_frame']
 for v in csv.DictReader((C/'fasteners.csv').open()):
  if 'waist_lock' in v['id']:assert abs(float(v['y']))==16 and float(v['z'])==41
 assert read('strength')['design']['W08']['axial_N']<29
 for k in ('crossing','endurance'):
  with np.load(R/(k+'.npz')) as a:
   assert np.all(np.diff(a['ms'])==20) and np.isfinite(a['q']).all() and a['q'].shape[1]==22
   assert a['steps'][-1]==(10 if k=='crossing' else 56)
 cases=[profile(x) for x in range(105,166,10)]+list(challenge())+list(extended())+list(variants())+list(boundary())+list(cautious())+list(candidates())+list(confirm())
 table={}
 for cfg in cases:
  k=cfg['name']
  r=read(k)
  assert r['settings']==cfg and k not in table,k
  assert r['valid']==sum(s['ok'] for s in r['steps'])
  if r['accepted']:
   assert r['valid']==sum(cfg['bouts']) and len(r['stops'])==len(cfg['bouts']) and all(s['ok'] for s in r['stops'])
   assert r['clean'] and not r['limit_ms'] and not r['fault'] and not r['collision']
   assert r['max_slip_mm']<=3 and r['tilt_deg']<10 and not r['invalid']
   if cfg['mode']=='ridge':assert r['past_mm']>0 and r['ridge_contact']
  table[k]=r
 assert all(table['ridge_'+str(x)]['accepted'] for x in range(105,166,5))
 assert all(table['six_'+str(x)]['clean'] for x in range(105,166,10))
 assert sum(table[f'no_gyro_{x}']['accepted'] for x in range(105,166,10))==2
 assert all(table[k]['accepted'] for k in ('flat','route','repeat135','flat_short'))
 assert table['repeat135']['steps']==table['ridge_135']['steps']
 assert table["route15_1"]["accepted"] and all(table[f"slow15_{x}"]["accepted"] for x in range(105,166,10))
 assert not table['height2']['accepted'] and not table['care_route']['accepted']
 with (R/'summary.csv').open('w',newline='') as f:
  writer=csv.writer(f)
  fields='valid clean ridge_contact past_mm accepted x_mm peak_Nm tilt_deg max_slip_mm limit_ms fault'.split()
  writer.writerow(['case','ridge_x_mm','height_mm','width_mm','gait','extra_roll_s','bouts']+fields)
  for key,r in sorted(table.items()):
   c=r['settings'];ridge=c['mode']=='ridge'
   writer.writerow([key,c.get('centers',c['ridge_x']) if ridge else '',c.get('height',1) if ridge else '',c.get('width',10) if ridge else '',c['gait'],c['roll_damping'],c['bouts']]+[r.get(k,'') for k in fields])
 print('Verified',len(table),'records including failures, CAD data, dynamics and stored traces.')
if __name__=='__main__':
 parser=argparse.ArgumentParser()
 parser.add_argument('--repeat',action='store_true')
 args=parser.parse_args()
 check()
 if args.repeat:
  ref=read('ridge_135')
  test=trial(ref['settings'])
  assert test['clean'] and test['ridge_contact'] and test['valid']==10
  assert abs(ref['x_mm']-test['x_mm'])<.2 and abs(test['peak_Nm']-ref['peak_Nm'])<.003
  print('Fresh 135 mm trial',test['x_mm'],test['peak_Nm'])
