"""Read-only checks against recorded evidence. Writes one verification ledger."""
import re,sys
from compare import *
import numpy as np
import bus,repeat,intake
def audit():
 out=[]
 def ok(k,e):
  out.append(dict(check=k,observed=e,status='CHECKED_OFFLINE'))
 assert __debug__
 for row in (D/'SHA256SUMS').read_text().splitlines():
  h,p=row.split('  ',1)
  assert digest(P/p)==h,p
 ok('unchanged_day06','all original manifest hashes')
 for p in X.glob('*.md'):
  for url in re.findall(r'\]\(([^()]+)\)',p.read_text()):
   if url!='verification.csv' and not url.startswith('https://'):assert (X/url.split('#')[0]).is_file(),(p,url)
 ok('local_markdown_targets','resolved')
 assert len(set(names))==124
 pilot=read(X/'t02.csv');assert len(pilot)==5
 for tag in ['balanced','candidate','midpoint']:
  pilot+=read(X/(tag+'-t02.csv'))
  w=read(X/(tag+'-wires.csv'));b=read(X/(tag+'-whole.csv'))
  assert len(w)==10 and len(b)==327 and not any(int(i['overlaps']) for i in w+b)
  assert len(read(X/(tag+'-steps.csv')))==6
  ok(tag+'_geometry',f"327 proxy pairs, 10 routes, min cable {min(float(i['gap_mm']) for i in w):.6f} mm")
 for r in pilot:
  d=np.load(X/("t02_"+r['trial']+'.npz'))
  assert np.isfinite(d['values']).all() and d['values'].shape==(len(d['tick']),73)
  assert abs(min(d['gap'])-float(r['gap_mm']))<1e-8
  assert r['T02']=='PASS' and float(r['mesh_mm'])>=float(r['gap_mm'])
 assert abs(float(pilot[0]['mesh_mm'])-.99584836776)<1e-6
 assert len(read(X/'steps.csv'))==30
 for r in read(X/'interpolation.csv'):
  assert int(r['pairs'])==25 and (r['trial']=='0')==(int(r['uncertified_intervals'])>0)
 ok('T02','8 trials, raw 1 ms, 5 ms gates, 4 interval checks')
 rows=read(X/'matched.csv')
 assert len(rows)==744
 for s in read(X/'summary.csv'):
  tag=s['trial'];data=get(tag)
  rs=[r for r in rows if r['trial']==tag]
  assert {r['case'] for r in rs}==set(names)
  assert int(s['pass_n'])==sum(r['pass'] for r in data.values())
  assert int(s['below3_n'])==sum(r['gap_mm']<3 for r in data.values())
  assert float(s['min_mm'])==min(r['gap_mm'] for r in data.values())
  assert int(s['clipping_ms'])==sum(r['limit_ms'] for r in data.values())
  for n,r in data.items():
   assert len(r['torque'])==len(r['margin_pct'])==15 and len(r['events'])>=30
   assert r['settings']==js(P/'experiments/W15/results/release'/(n+'.json'))['settings']
   if tag in ('candidate','midpoint','balanced','stance') or not r['pass'] or r['gap_mm']<3:
    with np.load(X/tag/(n+'.npz')) as z:
     i=z['gap'].argmin()
     assert min(z['gap'])==r['gap_mm'] and z['tick'][i]==r['at_ms']
  ok(tag+'_comparisons',f"{len(rs)} cases, {124-int(s['pass_n'])} failed walking, {s['below3_n']} below 3 mm")
 for file in ['profiles.csv','candidate-profiles.csv','midpoint-profiles.csv']:
  a=read(X/file);assert len(a)==len(set((r['joint'],r['metric']) for r in a))==40
  for r in a:
   p=X/r['reference'];assert digest(p)==r['sha256']
   z=np.loadtxt(p,delimiter=',',skiprows=1)
   assert np.all(np.diff(z[:,0])==1) and np.isfinite(z).all() and len(z)==int(r['samples'])
   i=int(r['tick_ms'])-int(r['start_ms'])
   assert z[i,1]==0 and abs(z[i,3]-float(r['speed_rad_s']))<1e-8 and abs(z[i,4]-float(r['torque_Nm']))<1e-8
   if r['metric']=='rms_Nm':assert abs(np.sqrt(np.mean(z[:,4]**2))-float(r['recomputed']))<1e-7
   else:assert len(z)==1701
  ok(file,f"40 events, {len(set(r['reference'] for r in a))} distinct traces")
 cells=read(X/'coverage.csv');sheet=read(X/'repeat-sheet.csv')
 assert len(sheet)==3*len(cells) and len(cells)>=100
 assert repeat.audit(sheet,X)=='MISSING' and repeat.audit(sheet[1:],X)=='UNCOVERED'
 assert repeat.audit(sheet+[sheet[0]],X)=='DUPLICATE'
 assert intake.check(X)=='MISSING'
 assert len(list(intake.bench.tests()))>=17
 ok('bench_inputs',f"{len(cells)} signed cells, no physical evidence")
 assert len(read(X/'intake-tests.csv'))>=18
 assert len(read(X/'ports.csv'))==15 and len(read(X/'interlock-tests.csv'))==135
 assert bus.check(read(X/'capture-blank.csv'))=='INHIBIT'
 assert bus.check(read(X/'capture-synthetic.csv'))=='REVIEW_ONLY'
 for r in bus.cycles():
  if r['turn_wait_us']==200 and r['lost_id']:
   assert r['result']=='INHIBIT_ALL' and r['slack_us']>=980
 ok('bus','15/15 loss positions, inhibit at h=200 us. No electrical measurements')
 assert len(read(X/'M5.csv'))==4 and len(read(X/'M5-tests.csv'))==12
 ok('metrology_inputs','unmeasured, not released')
 write('verification.csv',out)
 assert read(X/'verification.csv')==out
 print(len(out),'offline audit checks completed')
if __name__=='__main__':audit()
