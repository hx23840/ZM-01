"""Symmetric changes to the 6C gait. No plant or input configuration changes."""
from pathlib import Path
import sys,json
OUT6=Path(__file__).resolve().parent
C=OUT6.parent/'Day06C'
sys.path.insert(0,str(C))
from feedback6c import policy as prior_policy
params=json.loads((C/'policy.json').read_text())
Base=prior_policy(**params)

def policy(knee_mrad=0.,pitch_threshold=.50,ankle_mrad=0.):
 class Transfer(Base):
  def __init__(self,*a,**kw):
   super().__init__(*a,**kw)
   self.adjust[1]+=knee_mrad*.001
   self.change6d=(-1,0.,-1,0.,0.)
  def update(self,load,gyro):
   shift=self.phase=='Shift'
   support=1-self.leg
   q=super().update(load,gyro)
   knee=ankle=-1
   dk=da=0.
   if self.hit is not None:
    elapsed=self.ms-self.hit
    knee=self.idx+1
    dk=.001*knee_mrad*min(1.,(elapsed+5)/self.ramp,max(0.,1-(elapsed-self.dwell)/self.release))
   if shift and load[support]>22. and load[1-support]<5. and self.rate[1]>pitch_threshold:
    ankle=5*support+3
    da=-min(.001*ankle_mrad,.012*(self.rate[1]-pitch_threshold)*load[support]/max(1.,sum(load)))
    q[ankle]+=da
   self.change6d=(knee,dk,ankle,da,self.rate[1])
   return q
 return Transfer
