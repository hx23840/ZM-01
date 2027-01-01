"""Paired whole-body gates, independent of scenario name at control time."""
from simulate6d import *
import shared
shared.X=Y
from shared import write,read
def audit():
 names=cases()
 assert len(names)==len(set(names))==124
 assert set(names)=={p.stem for p in (Y/'full').glob('*.json')}
 runs=[];low=[];joints=[];changes=[]
 expected=version()
 for n in names:
  old=g.js(C/'full'/(n+'.json'));r=g.js(Y/'full'/(n+'.json'))
  assert r['controller']==g.js(Y/'policy.json') and r['revision']==expected
  for f in ['kg','settings','w13_derating']:assert r[f]==old[f],(n,f)
  c=r['settings'];z=dict(np.load(Y/'full'/(n+'.npz')))
  assert len(z['feedback'])*5==r['time_ms']
  assert (np.diff(z['tick'])>0).all() and np.isfinite(z['feedback']).all()
  assert abs(z['gap'].min()-r['gap_mm'])<1e-8
  score=(1-abs(z['torque'])/z['limit'])*100
  assert np.isfinite(score).all() and (z["limit"]>0).all()
  for k in range(15):
   i=score[:,k].argmin()
   assert z['tick'][i]==r['min_ms'][k] and abs(score[i,k]-r['margin_pct'][k])<1.e-8
   if k in (0,5,7,8):
    joints.append(dict(case=n,axis=AXES[k],tick_ms=int(z['tick'][i]),speed_rad_s=z['speed'][i,k],torque_Nm=z['torque'][i,k],cap_Nm=z['limit'][i,k],old_min_pct=old['margin_pct'][k],new_min_pct=score[i,k]))
  fb=z['feedback']
  assert np.array_equal(fb[:,0],np.arange(0,r['time_ms'],5))
  assert np.isfinite(z['speed']).all()
  assert np.max(np.abs(fb[:,[24,26]]))<=.0015
  for j in [0,1]:
   m=fb[:,25]==5*j+3
   f=fb[m]
   assert np.all((f[:,5+j]>22)&(f[:,6-j]<5)&(f[:,27]>.5))
   assert np.allclose(f[:,26],-np.minimum(.0015,.012*(f[:,27]-.5)*f[:,5+j]/f[:,5:7].sum(1)),rtol=0,atol=1e-10)
  flags=[]
  if not r['pass'] or not r['stood'] or r['fault'] or r['collision'] or r['invalid'] or r['limit_ms']:flags.append('walk')
  if r['valid']!=sum(c['bouts']) or any(not s['ok'] for s in r['steps']) or not all(s['ok'] for s in r['stops']):flags.append('steps')
  if r['tilt_deg']>=10 or r['slip_mm']>3:flags.append('motion')
  if c.get('lane') and (abs(r['y_mm'])>10 or abs(r['yaw_deg'])>1 or r['peak_yaw_deg']>5 or r['max_mid_mm']>15):flags.append('tracking')
  if c.get('pulse') and (r['force_ms']!=c['pulse'][-1] or r['recovery_ms'] is None or r['recovery_ms']>2500 or r['valid']-c['pulse'][1]<3):flags.append('recovery')
  if r['gap_mm']<3:flags.append('gap')
  for k,pct in enumerate(r['margin_pct']):
   if pct>=5:continue
   existing=old['margin_pct'][k]<5
   low.append(dict(case=n,axis=AXES[k],min_ms=r['min_ms'][k],before_pct=old['margin_pct'][k],after_pct=pct,existing=existing))
   flags.append(AXES[k])
  for k in range(15):
   i=score[:,k].argmin()
   changes.append(dict(case=n,joint=AXES[k],min_ms=int(z['tick'][i]),at_min_rad_s=z['speed'][i,k],at_min_Nm=z['torque'][i,k],at_min_cap_Nm=z['limit'][i,k],old_pct=old['margin_pct'][k],new_pct=r['margin_pct'][k],old_peak_Nm=old['torque'][k],new_peak_Nm=r['torque'][k],rms_Nm=r['rms'][k],max_rad_s=r['max_rad_s'][k],clip_ms=r['axis_limit_ms'][k]))
  runs.append(dict(case=n,group=c['group'],before=old['pass'],after=r['pass'],expected=sum(c['bouts']),steps=r['valid'],run_ms=r['time_ms'],old_y_mm=old['y_mm'],y_mm=r['y_mm'],final_yaw_deg=r['yaw_deg'],peak_yaw_deg=r['peak_yaw_deg'],old_gap_mm=old['gap_mm'],gap_mm=r['gap_mm'],gap_time_ms=r['at_ms'],gap_pair='/'.join(r['parts']),L_hip_pct=r['margin_pct'][0],R_hip_pct=r['margin_pct'][5],min_pct=min(r['margin_pct']),worst=AXES[int(np.argmin(r['margin_pct']))],slip_mm=r['slip_mm'],tilt_deg=r['tilt_deg'],recovery_ms=r.get('recovery_ms'),clip_ms=r['limit_ms'],invalid=r['invalid'],collision=bool(r['collision']),hip_bias_ms=5*r['bias_ticks'],early_response_ms=5*r['early_ticks'],knee_ms=5*r['knee_ticks'],ankle_ms=5*r['ankle_ticks'],screen=' '.join(flags) or 'PASS'))
 write('matched.csv',runs);write('paired.csv',joints);write('all-axes.csv',changes)
 if low:write('below5.csv',low)
 else:(Y/'below5.csv').write_text('case,axis,min_ms,before_pct,after_pct,existing\n')
 errors=[r for r in runs if r['screen']!='PASS']
 print('exceptions',[(r['case'],r['screen']) for r in errors])
 print('sub-5',low)
 for k in ('gap_mm','L_hip_pct','R_hip_pct'):
  print(k,min((r[k],r['case']) for r in runs))
 print('time_ms',sum(r['run_ms'] for r in runs))
 assert not errors and not low
 assert [r['steps'] for r in runs if r['case']=='level']==[56]
 assert len(joints)==496 and len(changes)==1860
 assert g.read(Y/'T02.csv')[0]['T02']=='PASS' and float(g.read(Y/'continuous.csv')[0]['linear_bound_mm'])>=3.
if __name__=='__main__':audit()
