from audit6d import *
def main():
 checks=[]
 def log(k,value):
  checks.append(dict(check=k,actual=value,evidence='SIMULATION'))
 a=read(Y/'matched.csv');l=read(Y/'below5.csv')
 assert len(a)==124 and {r['case'] for r in a}==set(cases()) and all(r['screen']=='PASS' for r in a)
 log('124 matched inputs and frozen 6D policy',len(a))
 assert all(r['before']=='True' for r in a)
 assert all(r['after']=='True' and r['expected']==r['steps'] and r['clip_ms']=='0' and r['collision']=='False' and r['invalid']=='0' for r in a)
 log('original walking gates',sum(r['after']=='True' for r in a))
 axes=read(Y/'all-axes.csv')
 assert len(axes)==len(set((r['case'],r['joint']) for r in axes))==1860
 assert {(r['case'],r['joint']) for r in axes if float(r['old_pct'])<5}=={(K,AXES[7]),(A,AXES[8])}
 assert not l and not read(Y/'full-low.csv')
 assert all(float(r['new_pct'])>=5 and not int(r['clip_ms']) for r in axes)
 log('sub-5 pairs',len(l))
 for k in (7,8):
  v,n=min((float(r['new_pct']),r['case']) for r in axes if r['joint']==AXES[k])
  assert n==(K if k==7 else A)
  log(AXES[k]+'_min_pct',v)
 assert g.js(Y/'full/level.json')['settings']['bouts']==[50,6]
 log('steps including 50+6',sum(int(r['steps']) for r in a))
 log('physics samples',sum(int(r['run_ms']) for r in a))
 for k,t in [('gap_mm',3),('R_hip_pct',5),('L_hip_pct',5)]:
  low=min(float(r[k]) for r in a);assert low>=t;log(k,low)
 for k in ['old','new']:
  data=[q for q in read(Y/'step4.csv') if q['version']==k]
  peak=max(int(q['continuous_ms']) for q in data)
  assert peak==100
  log(k+'_step4_ms',peak)
 raw=read(Y/'profiles.csv')
 assert len(raw)==40
 for r in raw:
  p=Y/r['reference'];assert sha(p)==r['sha256']
  z=np.loadtxt(p,delimiter=',',skiprows=1)
  assert np.isfinite(z).all() and (np.diff(z[:,0])==1).all() and len(z)==int(r['samples'])
  i=int(r['tick_ms'])-int(r['start_ms'])
  assert z[i,1]==0 and abs(z[i,3]-float(r['speed_rad_s']))<1e-8 and abs(z[i,4]-float(r['torque_Nm']))<1e-8
  if r['metric']=='rms_Nm':assert abs(np.sqrt(np.mean(z[:,4]**2))-float(r['recomputed']))<1e-7
  else:assert len(z)==1701
 log('same-tick events',len(raw));log('unique traces',len({r['reference'] for r in raw}))
 assert sum(int(r['samples_D6D']) for r in read(Y/'coverage.csv'))==10*sum(int(r['run_ms']) for r in a)
 streams={r['case']:r for r in read(Y/'streams.csv')}
 assert len(streams)==len(a)
 for r in a:
  b=streams[r['case']]
  assert int(b['leg_samples'])==10*int(r['run_ms']) and int(b['below_5'])==0 and float(b['minimum_pct'])>=5
 log('leg joint samples independently checked',sum(int(b['leg_samples']) for b in streams.values()))
 log('signed coverage',len(read(Y/'coverage.csv')))
 with np.load(B/'t02_midpoint.npz') as x,np.load(Y/'t02_final.npz') as z:
  assert all(np.array_equal(x[k],z[k]) for k in x.files)
 log('T02 identical to 6B',len(np.load(Y/'t02_final.npz')['tick']))
 assert len(read(Y/'steps.csv'))==6 and int(read(Y/'continuous.csv')[0]['uncertified_intervals'])==0
 log('T02 linear bound mm',read(Y/'continuous.csv')[0]['linear_bound_mm'])
 identical=0
 for n in cases():
  r=g.js(Y/'full'/(n+'.json'));old=g.js(C/'full'/(n+'.json'))
  if not (r['knee_ticks'] or r['ankle_ticks']):
   assert all(old[k]==r[k] for k in old if k not in ('controller','revision')),n
   identical+=1
 log('unchanged case outcomes',identical)
 for n in tests:
  tag='reduce' if n in tests[:2] else 'initial'
  pilot=g.js(Y/'pilot'/(tag+'__'+n+'.json'));final=g.js(Y/'full'/(n+'.json'))
  assert all(final[k]==v for k,v in pilot.items() if k not in ('controller','dk_ticks','da_ticks')),n
 log('matched pilot cases',len(tests))
 old=read(C/'coverage.csv');new=read(Y/'coverage.csv')
 def key(r):return tuple(r[k] for k in ('joint','bin_id','speed_sign','torque_sign'))
 lookup={key(r):r for r in new}
 assert len(lookup)==len(new)
 for b in old:
  d=lookup[key(b)]
  assert all(float(d[k])>=float(b[k]) for k in ['peak_lower_min_Nm','rms_lower_gt_Nm','through_rad_s'])
 log('retained prior cells',len(old))
 for name in ('knee','ankle'):
  a=read(Y/(name+'.csv'))
  assert len(a)==482
  assert [r['tick_ms'] for r in a[:241]]==[r['tick_ms'] for r in a[241:]]
  assert all(abs(float(r['reserve_pct'])-100*(1-abs(float(r['torque_Nm']))/float(r['cap_Nm'])))<1e-9 for r in a)
  log(name+'_paired_ticks',241)
 write('verification.csv',checks);print('verified',len(checks),'offline checks')
if __name__=='__main__':main()
