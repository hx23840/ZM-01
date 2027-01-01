"""Reconstruct continuous clearance windows with MuJoCo's pre-integration geometry."""
from simulate6d import *
import shared
import mujoco as mj
shared.X=Y
def arr(tag,n):
 return np.load(Y/"full"/(n+".npz")) if tag=="new" else np.load(C/"full"/(n+".npz"))
def steps(tag):
 z=arr(tag,early)
 t=z['tick'];q=z['q'];s=z['sensors']
 ids=np.flatnonzero((t%5==0)&(t>7230)&(t<=7700))
 assert np.all(t[ids]-t[ids-1]==1)
 tr=g.transforms(q[ids-1,7:],66)
 p,r=tr['R_ankle_roll']
 out=[];length=0
 for i,j in enumerate(ids):
  a=np.empty(9);mj.mju_quat2Mat(a,q[j-1,3:7]);up=a[6:9]
  normal=up@r[i]
  low=float(q[j-1,2]*1000+up@p[i]+normal@[16,0,-60]-abs(normal)@[56,28,4])
  ok=bool(s[j,0]>5 and s[j,1]<.5 and low>3)
  length=length+5 if ok else 0
  out.append(dict(version=tag,tick_ms=t[j],left_N=s[j,0],right_N=s[j,1],right_low_mm=low,simultaneous=ok,continuous_ms=length))
 r=g.js((C/'full' if tag=='old' else Y/'full')/(early+'.json'))
 step=r['steps'][3];print(tag,step,max(row['continuous_ms'] for row in out),max(row['right_low_mm'] for row in out))
 assert max(row['continuous_ms'] for row in out)==step['air_ms']
 assert abs(max(row['right_low_mm'] for row in out)-step['clearance_mm'])<.001
 return out
def matched(n,k,at):
 rows=[]
 for tag,root in [('old',C),('new',Y)]:
  z=dict(arr(tag,n));a=z['feedback']
  times=z['tick'];r=g.js(root/'full'/(n+'.json'))
  indices=np.where(abs(times-at)<=120)[0]
  assert np.array_equal(times[indices],np.arange(at-120,at+121))
  for i in indices:
   tick=int(times[i]);b=a[(tick-1)//5]
   assert b[0]<tick<=b[0]+5
   torque=z['torque'][i,k];cap=z['limit'][i,k]
   corr=0 if tag=='old' or b[23 if k==7 else 25]!=k else b[24 if k==7 else 26]
   rows.append(dict(version=tag,case=n,joint=AXES[k],tick_ms=tick,control_ms=int(b[0]),left_N=b[5],right_N=b[6],pitch_gyro_rad_s=b[8],filtered_pitch_rad_s=b[27] if tag=='new' else '',extra_rad=corr,request_rad=b[9+k],delivered_rad=z['command'][i,k],position_rad=z['q'][i,k+7],speed_rad_s=z['speed'][i,k],torque_Nm=torque,cap_Nm=cap,reserve_pct=100*(1-abs(torque)/cap)))
  peak=min((x for x in rows if x['version']==tag),key=lambda x:x['reserve_pct'])
  assert abs(peak['reserve_pct']-r['margin_pct'][k])<1e-9
  print(tag,n,peak)
 return rows
if __name__=='__main__':
 shared.write('step4.csv',steps('old')+steps('new'))
 shared.write('knee.csv',matched(K,7,5847))
 shared.write('ankle.csv',matched(A,8,27086))
