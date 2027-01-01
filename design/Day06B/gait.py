"""66 mm swing clearance experiment. Offline only."""
from pathlib import Path
import sys,math,csv,json,io,contextlib,itertools
from concurrent.futures import ProcessPoolExecutor
import numpy as np
X=Path(__file__).resolve().parent
P=X.parents[1]; W=P/'experiments/W15'; H=X.parent/'W15-handoff';D=X.parent/'Day06'
sys.path.insert(0,str(W))
import run15 as run
from run15 import Slew,base,Platform,AXES
sys.path.insert(0,str(D))
import geometry as g
from functools import lru_cache

def controller(mm):
 class Swing(Slew):
  def __init__(self,*args,**kw):
   super().__init__(*args,**kw)
   prev=self.inverse
   self.slot=0
   def shift(x,y,z):
    j=self.slot
    self.slot=1-j
    if self.phase=='Swing' and self.leg==j:
     t=(self.age-1)*.005
     def ramp(x):
      v=min(1,max(0,x))
      return v*v*(3-2*v)
     y+=(1-2*j)*mm*.001*ramp(t/.18)*ramp((self.swing-t)/.36)
    return prev(x,y,z)
   self.inverse=shift
 return Swing

keys=[s+'_'+k for s in 'LR' for k in ['sole','footbed','toe','heel']]
pairs=np.array(list(itertools.product(range(4),range(4,8))),'i')
@lru_cache
def boxes():
 m=g.mesh()
 return [(m[k].min((0,1)),m[k].max((0,1))) for k in keys]
def clearance(q):
 lib=g.library();out=np.empty((len(q),16))
 for a in range(0,len(q),4096):
  chunk=q[a:a+4096];n=len(chunk)
  tr=g.transforms(chunk,66)
  b=np.empty((n,8,15))
  for i,(lo,hi) in enumerate(boxes()):
   p,r=tr[g.links[keys[i]]]
   b[:,i,:3]=p+r@((lo+hi)/2)
   b[:,i,3:12]=r.transpose(0,2,1).reshape(-1,9)
   b[:,i,12:]=(hi-lo)/2
  lib.clearance(n,8,16,b.ctypes.data,pairs.ctypes.data,out[a:].ctypes.data)
 assert np.isfinite(out).all()
 return out
def save(p,r):
 p.write_text(json.dumps(r,indent=1,allow_nan=False)+'\n')
def t02(mm,control=None):
 cfg=g.js(H/'T02.json')['settings']
 trace=[]
 class Recorder(Platform):
  def observe(self):
   super().observe()
   d=self.data
   pos,low,load=self.sample();p=self.gait
   trace.append((self.tick,p.phase,p.leg if p.phase=='Swing' else -1,*load[:2],*(low*1e3),
           *(pos.ravel()*1e3),*(d.qpos[:3]*1e3),math.degrees(math.acos(np.clip(d.xmat[1,8],-1,1))),
           *d.qpos[7:],*d.qvel[6:],*d.actuator_force,*d.ctrl))
 m=base.platform_test;prev=m.Platform,m.Balance
 m.Platform,m.Balance=Recorder,control or controller(mm)
 try:
  with contextlib.redirect_stdout(io.StringIO()):r=m.evaluate(cfg,False)
 finally:m.Platform,m.Balance=prev
 a=np.asarray([x[2:] for x in trace],float)
 gap=clearance(a[:,13:28]);i,j=np.unravel_index(gap.argmin(),gap.shape)
 tag='t02_'+str(mm)
 r.update(mm=mm,gap_mm=float(gap.min()),at_ms=trace[i][0],parts=[keys[k] for k in pairs[j]])
 save(X/(tag+'.json'),r)
 np.savez_compressed(X/(tag+'.npz'),tick=np.array([x[0] for x in trace]),phase=np.array([x[1] for x in trace]),values=a,gap=gap.min(axis=1))
 print(mm,r['gap_mm'],r['at_ms'],r['pass'],r['valid'],r['tilt_deg'],r['limit_ms'],r['parts'],flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(4) as ex:list(ex.map(t02,[0,3,5,7]))
