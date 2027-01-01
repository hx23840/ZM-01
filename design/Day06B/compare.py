from shared import *
import collections
axes=[r['joint'] for r in read(H/'axes-124.csv')]
assert len(axes)==15
names=list(dict.fromkeys(r['case'] for r in read(D/'leg-runs.csv')))
assert len(names)==124
def get(tag):
 return {n:js(X/tag/(n+'.json')) for n in names}
def report(data):
 rows=[];overview=[]
 for tag,runs in data.items():
  for n,r in runs.items():
   orig=js(P/'experiments/W15/results/release'/(n+'.json'))
   assert r['settings']==orig['settings'] and r['kg']==orig['kg']
   if tag=='results0':assert all(r[k]==v for k,v in orig.items()),n
   fails=[]
   for k,limit in [('tilt_deg',10),('slip_mm',3),('limit_ms',0),('invalid',0)]:
    if r[k]>limit:fails.append(k)
   if r['settings'].get('lane'):
    for k,limit in [('peak_yaw_deg',5),('yaw_deg',1),('y_mm',10),('max_mid_mm',15)]:
     if abs(r[k])>limit:fails.append(k)
   if any(not s['ok'] for s in r['steps']):fails.append('step')
   if r['collision'] or r['fault']:fails.append('collision_or_fault')
   if not r['pass'] and not fails:fails.append('see_record')
   if r['gap_mm']<3:fails.append('gap')
   k=min(range(15),key=lambda i:r['margin_pct'][i])
   rows.append(dict(trial=tag,case=n,group=r['settings']['group'],walk=r['pass'],valid=r['valid'],gap_mm=r['gap_mm'],tick_ms=r['at_ms'],pair='/'.join(r['parts']),**{z:r.get(z) for z in ['x_mm','y_mm','yaw_deg','peak_yaw_deg','tilt_deg','slip_mm','recovery_ms','limit_ms']},margin_axis=axes[k],min_reserve_pct=r['margin_pct'][k],flags=' '.join(fails)))
  a=rows[-124:];worst=min(a,key=lambda q:q['gap_mm'])
  overview.append(dict(trial=tag,pass_n=sum(x['walk'] for x in a),below3_n=sum(x['gap_mm']<3 for x in a),min_mm=worst['gap_mm'],case=worst['case'],tick_ms=worst['tick_ms'],clipping_ms=sum(x['limit_ms'] for x in a),below5_n=sum(x['min_reserve_pct']<5 for x in a),worst_reserve_pct=min(x['min_reserve_pct'] for x in a),max_tilt_deg=max(x['tilt_deg'] for x in a),max_lane_yaw_deg=max(r['peak_yaw_deg'] for r in runs.values() if r['settings'].get('lane')),max_slip_mm=max(x['slip_mm'] for x in a)))
 write('matched.csv',rows);write('summary.csv',overview);write('failures.csv',[x for x in rows if not x['walk'] or x['limit_ms']])
def demands(tag,runs):
 table=[];limits=[];events=[]
 for k,j in enumerate(axes):
  for metric,field,extreme in [('peak_Nm','torque',max),('speed_rad_s','max_rad_s',max),('reserve_pct','margin_pct',min),('rms_Nm','rms',max)]:
   n=extreme(runs,key=lambda n:runs[n][field][k]);r=runs[n]
   if k>=10:continue
   event={'peak_Nm':'peak','speed_rad_s':'speed','reserve_pct':'fraction','rms_Nm':'peak'}[metric]
   e=next(e for e in r['events'] if e[:2]==[k,event])
   events.append(dict(joint=j,metric=metric,value=r[field][k],case=n,cursor='peak_in_RMS_run' if metric=='rms_Nm' else 'event',tick_ms=e[2],speed_rad_s=e[3],shaft_Nm=e[4],cap_Nm=e[5],walk=r['pass']))
  for n,r in runs.items():
   if r['margin_pct'][k]<5:limits.append(dict(case=n,joint=j,reserve_pct=r['margin_pct'][k],walk=r['pass'],peak_Nm=r['torque'][k],clip_ms=r['axis_limit_ms'][k]))
  if k>=10:continue
  groups=collections.defaultdict(list)
  for n,r in runs.items():
   for e in r['events']:
    if e[0]==k:groups[e[1]].append((n,*e[2:]))
  speed=max(abs(e[2]) for e in groups['speed'])
  peak=max(abs(e[3]) for e in groups['peak'])
  rms=max(r['rms'][k] for r in runs.values())
  for b in range(int(speed)+1):
   for signs in ['++','+-','-+','--']:
    values=groups[str(b)+signs];n,t,v,f,c,count=max(values,key=lambda u:abs(u[3]),default=('',)*6)
    table.append(dict(joint=j,model='ST-3250-C001',from_rad_s=b,to_rad_s=min(b+1,speed),v_sign=signs[0],Nm_sign=signs[1],mode='drive' if signs[0]==signs[1] else 'brake',samples=sum(e[-1] for e in values),case=n,tick_ms=t,signed_rad_s=v,signed_Nm=f,local_screen_Nm=abs(f)/.95 if values else '',W14_conservative_Nm=peak/.95,continuous_gt_Nm=rms))
 assert len(events)==40
 assert sum(r['samples'] for r in table)==10*sum(r['time_ms'] for r in runs.values())
 write(tag+'-cells.csv',table);write(tag+'-events.csv',events);write(tag+'-low.csv',limits)
if __name__=='__main__':
 for tag in ['results0','balanced']:
  if len(list((X/tag).glob('*.json')))==124:demands(tag,get(tag))
 if len(list((X/'balanced').glob('*.json')))==124:report({tag:get(tag) for tag in ['results0','results','stance','balanced']})
