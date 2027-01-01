"""Downstream gates and case-level regression reasons. Does not promote a controller."""
from compare import *
def main():
 rows=[];pairs=[];slack=[]
 original=get('results0')
 for tag in ['balanced','candidate','midpoint']:
  data=get(tag)
  for n,r in data.items():
   b=original[n]
   notes=[]
   for i,s in enumerate(r['steps']):
    if not s['ok']:
     notes.append(f"step {i+1} {s['leg']} air={s['air_ms']} ms, dx={s['advance_mm']} mm, slip={s['slip_mm']} mm")
   if r['settings'].get('lane'):
    for key,cap in [('y_mm',10),('peak_yaw_deg',5),('yaw_deg',1),('max_mid_mm',15)]:
     if abs(r[key])>cap:notes.append(f"{key}={r[key]}, abs max {cap}")
   if r['tilt_deg']>=10:notes.append('tilt_deg='+str(r['tilt_deg']))
   if r['limit_ms']:notes.append('clipping_ms='+str(r['limit_ms']))
   if not r['pass'] and not notes:notes.append('inspect raw JSON')
   if r['gap_mm']<3:notes.append('below 3 mm')
   rec=dict(trial=tag,case=n,original_walk=b['pass'],walk=r['pass'],original_gap_mm=b['gap_mm'],gap_mm=r['gap_mm'],change_mm=r['gap_mm']-b['gap_mm'],original_side_mm=b['y_mm'],side_mm=r['y_mm'],original_peak_deg=b['peak_yaw_deg'],peak_deg=r['peak_yaw_deg'],original_reserve_pct=min(b['margin_pct']),reserve_pct=min(r['margin_pct']),reason=' | '.join(notes),source=tag+'/'+n+'.json')
   pairs.append(rec)
   if notes:rows.append(rec)
  t=read(X/(tag+'-t02.csv'))[0]
  y=min((r['gap_mm'],k) for k,r in data.items())
  s=min((v,k,axes[i]) for k,r in data.items() for i,v in enumerate(r['margin_pct']))
  j=min((v,k,axes[i]) for k,r in data.items() for i,v in enumerate(r['margin_pct'][:10]))
  slack.append(dict(trial=tag,T02=t['T02'],T02_mesh_mm=t['mesh_mm'],all_case_gap_min_mm=y[0],case=y[1],screen='PASS' if y[0]>=3 else 'HOLD',walk_failures=sum(not r['pass'] for r in data.values()),worst_all_pct=s[0],worst_axis=s[2],worst_case=s[1],worst_leg_pct=j[0],leg_axis=j[2],leg_case=j[1],physical='UNKNOWN',adoption='HOLD'))
 write('paired.csv',pairs);write('exceptions.csv',rows);write('gates.csv',slack)
if __name__=='__main__':main()
