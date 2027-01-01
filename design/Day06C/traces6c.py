"""Reconstruct continuous clearance windows with MuJoCo's pre-integration geometry."""
from pilot6c import *
import shared
import mujoco as mj
shared.X=Y
def arr(tag,n):
 return np.load(Y/"full"/(n+".npz")) if tag=="new" else np.load(Y/"pilot"/("source__"+n+".npz"))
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
 r=g.js((B/'midpoint' if tag=='old' else Y/'full')/(early+'.json'))
 step=r['steps'][3];print(tag,step,max(row['continuous_ms'] for row in out),max(row['right_low_mm'] for row in out))
 assert max(row['continuous_ms'] for row in out)==step['air_ms']
 assert abs(max(row['right_low_mm'] for row in out)-step['clearance_mm'])<.001
 return out
def hip(tag):
 z=dict(arr(tag,right))
 t=z['tick'];k=5
 # Pilot log stamped after the 5 ms clock increment. Final log uses the sample start.
 a=z['feedback'].copy()
 if tag=='old':a[:,0]-=5
 out=[]
 for j in np.flatnonzero((t>=5770)&(t<=6370)):
  f=z['torque'][j,k];lim=z['limit'][j,k]
  i=np.searchsorted(a[:,0],t[j],side='right')-1
  out.append(dict(version=tag,tick_ms=t[j],push_offset_ms=t[j]-5970,control_ms=a[i,0],rate_rad_s=a[i,2],roll_rad=a[i,4],bias_rad=a[i,3],request_rad=a[i,9+k],delivered_rad=z['command'][j,k],position_rad=z['q'][j,k+7],speed_rad_s=z['speed'][j,k],torque_Nm=f,cap_Nm=lim,reserve_pct=100*(1-abs(f)/lim)))
 r=g.js((B/'midpoint' if tag=='old' else Y/'full')/(right+'.json'))
 assert abs(min(row['reserve_pct'] for row in out)-r['margin_pct'][k])<1e-8
 return out
if __name__=='__main__':
 shared.write('right-hip.csv',hip('old')+hip('new'))
 shared.write('step4.csv',steps('old')+steps('new'))
