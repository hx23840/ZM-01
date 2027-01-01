"""Offline W15 demand only. Preserve the absolute simulation clock."""
from shared import *
import numpy as np
def extract(r):
 p=P/r['source']
 if p.suffix=='.csv':
  a=read(p);rows=[[float(x[k]) for k in ('tick_ms','joint_rad','speed_rad_s','output_Nm')]+[float(x.get('directional_limit_Nm',x.get('directional_cap_Nm')))] for x in a]
  t,q,v,f,c=np.array(rows).T
 else:
  with np.load(p) as z:
   j=list(z['joints']).index(r['joint'])
   t=z['tick_ms'];q,v,f,c=[z[k][:,j] for k in ['position_rad','speed_rad_s','output_Nm','cap_Nm']]
 tick=int(r['tick_ms']);i=tick-int(t[0]);assert t[i]==tick
 assert max(abs(v[i]-float(r['speed_rad_s'])),abs(f[i]-float(r['torque_Nm'])))<1e-8
 if r['metric']=='rms_Nm':
  assert t[0]==1 and t[-1]==int(r['run_ms']) and abs(np.sqrt(np.mean(f*f))-float(r['recomputed']))<1e-8
  start=0;stop=len(t)
 else:
  start=min(max(0,i-200),len(t)-1701);stop=start+1701
 assert start>=0 and np.all(np.diff(t)==1) and np.isfinite([t,q,v,f,c]).all()
 return np.column_stack((t,t-tick,q,v,f,c))[start:stop]
def main():
 index=[];seen={}
 for j,r in enumerate(read(D/'events.csv')):
  a=extract(r)
  key=(r['joint'],r['case'],int(a[0,0]),int(a[-1,0]),r['tick_ms'])
  if key not in seen:
   path='profiles/W15-%02d.csv'%(j+1)
   np.savetxt(X/path,a,delimiter=',',fmt=['%d','%d']+['%.12g']*4,header='tick_ms,from_cursor_ms,joint_rad,speed_rad_s,output_Nm,directional_cap_Nm',comments='')
   seen[key]=path
  path=seen[key]
  index.append(dict(event=j+1,model='ST-3250-C001',**{k:r[k] for k in ['joint','metric','case','recomputed','tick_ms','speed_rad_s','torque_Nm','reserve_at_tick_pct']},start_ms=int(a[0,0]),end_ms=int(a[-1,0]),samples=len(a),reference=path,sha256=digest(X/path),source=r['source']))
 write('profiles.csv',index)
 print(len(index),len(seen))
if __name__=='__main__':main()
