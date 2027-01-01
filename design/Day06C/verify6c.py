from audit6c import *
def main():
 checks=[]
 def log(k,value):
  checks.append(dict(check=k,actual=value,evidence='SIMULATION'))
 a=read(Y/'matched.csv');l=read(Y/'below5.csv')
 assert len(a)==124 and {r['case'] for r in a}==set(cases()) and all(r['screen']=='PASS' for r in a)
 log('124 unchanged inputs and controls',len(a))
 assert {r['case'] for r in a if r['before']=='False'}=={a0,a2,early}
 assert all(r['after']=='True' and r['expected']==r['steps'] and r['clip_ms']=='0' and r['collision']=='False' and r['invalid']=='0' for r in a)
 log('original walking gates',sum(r['after']=='True' for r in a))
 assert len(read(Y/'all-axes.csv'))==1860
 assert all(r['existing']=='True' and not r['axis'].endswith('hip_roll') for r in l)
 log('pre-existing low reserve only',len(l))
 for k,t in [('gap_mm',3),('R_hip_pct',5),('L_hip_pct',5)]:
  low=min(float(r[k]) for r in a);assert low>=t;log(k,low)
 for k in ['old','new']:
  data=[q for q in read(Y/'step4.csv') if q['version']==k]
  peak=max(int(q['continuous_ms']) for q in data)
  assert peak==(95 if k=='old' else 100)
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
 assert sum(int(r['samples_D6C']) for r in read(Y/'coverage.csv'))==10*sum(int(r['run_ms']) for r in a)
 log('signed coverage',len(read(Y/'coverage.csv')))
 with np.load(B/'t02_midpoint.npz') as x,np.load(Y/'t02_final.npz') as z:
  assert all(np.array_equal(x[k],z[k]) for k in x.files)
 log('T02 identical to 6B',len(np.load(Y/'t02_final.npz')['tick']))
 assert len(read(Y/'steps.csv'))==6 and int(read(Y/'continuous.csv')[0]['uncertified_intervals'])==0
 log('T02 linear bound mm',read(Y/'continuous.csv')[0]['linear_bound_mm'])
 for p in (Y/'pilot').glob('trim0.75*.json'):
  n=p.stem.split('__')[1];r=g.js(p);full=g.js(Y/'full'/(n+'.json'))
  assert all(full[k]==v for k,v in r.items() if k not in ('params','hip_activations'))
 assert len(list((Y/'pilot').glob('trim0.75*.json')))==8
 log('trim pilot matches replay',8)
 write('verification.csv',checks);print('verified',len(checks),'offline checks')
if __name__=='__main__':main()
