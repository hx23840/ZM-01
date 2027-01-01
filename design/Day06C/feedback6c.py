"""Day 6C sensor-only extension of the Day 6B midpoint controller."""
from pathlib import Path
import sys
Y=Path(__file__).resolve().parent
B=Y.parent/'Day06B'
sys.path.insert(0,str(B))
from pilot import stance
Parent=stance(1.625,1.625)
def policy(trim=1.,lift=0.,hip=0.,rate=.24,begin=320):
 class Feedback(Parent):
  def __init__(self,*a,**kw):
   super().__init__(*a,**kw)
   self.drift*=trim
   self.toe+=lift*.001
   self.guard=None
   self.diag=(0,0,0)
  def update(self,load,gyro):
   age=self.age*5
   phase=self.phase;leg=self.leg;sign=2*leg-1
   q=super().update(load,gyro)
   if self.guard is None and phase=='Swing' and self.start14 is None and begin<=age<=550 and sign*self.rate[0]>rate and sign*self.roll>0 and load[1-leg]>5:
    self.guard=(self.ms,leg)
   bias=0.
   if self.guard is not None:
    start,k=self.guard;t=self.ms-start
    bias=(1-2*k)*hip*.001*min(1.,max(0.,(100-t)/60))
    q[5*(1-k)]+=bias
    if t>=100:self.guard=None
   self.diag=(age,self.rate[0],bias)
   return q
 return Feedback
