"""Short pulse of coordinated support-leg compliance on abrupt rearward rotation."""
from walk13 import *
from balance import Balance
import platform_test
class Absorb(Balance):
    def __init__(self,*a,trim=(6,3,7),threshold=.25,ramp=30,dwell=100,release=230,mid_swing=False,**kw):
        super().__init__(*a,**kw)
        self.adjust=np.array(trim)*.001
        self.threshold=threshold
        self.mid_swing=mid_swing
        self.hit=None
        self.ramp,self.dwell,self.release=ramp,dwell,release
        self.triggers=[]

    def update(self,load,gyro):
        q=super().update(load,gyro)
        # Raw vs filtered gyro separates a rapid rearward impulse from a slow lean.
        if (self.phase=='Swing' and self.age<115 and gyro[1]<-self.threshold
            and self.rate[1]-gyro[1]>.095 and self.rate[1]<-.11 and load[1-self.leg]>8
            and (not self.mid_swing or (not self.cautious and 20<=self.age<80 and load[self.leg]<1.))
            and self.hit is None):
            self.hit=self.ms
            self.idx=(1-self.leg)*5+1
            self.triggers.append([self.hit,self.leg])
        if self.hit is not None:
            t=self.ms-self.hit
            gain=min(1.,(t+5)/self.ramp,max(0.,1-(t-self.dwell)/self.release))
            q[self.idx:self.idx+3]+=self.adjust[:3]*gain
            if len(self.adjust)>3:q[[10,12]]+=self.adjust[3]*gain
            if len(self.adjust)>4:q[7-self.idx]+=self.adjust[4]*gain
            if t>=self.dwell+self.release:self.hit=None
        return q
