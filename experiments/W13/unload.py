from walk13 import *
from balance import Balance
import platform_test
class YieldKnee(Balance):
    def __init__(self,*a,relief_gain=.012,**kw):
        super().__init__(*a,**kw)
        self.kg=relief_gain
        self.hold=0
        self.delta=0.
        self.idx=2
        self.activations=[]
    def update(self,load,gyro):
        q=super().update(load,gyro)
        if self.phase=='Swing' and self.age<115 and self.rate[1]<-.31 and load[1-self.leg]>8 and self.delta==0:
            self.hold=15
            self.idx=(1-self.leg)*5+2
            self.activations.append([self.ms,self.idx])
        if self.hold:
            self.hold-=1
            self.delta=min(self.kg,self.delta+self.kg/3)
        else:self.delta=max(0.,self.delta-self.kg/26)
        q[self.idx]+=self.delta
        return q
def run(t):
    name,g=t
    platform_test.Balance=YieldKnee
    r=trial(name,dict(relief_gain=g),verbose=True)
    (R/'unload'/(name+'_'+str(g)+'.json')).write_text(json.dumps(r,indent=1)+'\n')
if __name__=='__main__':
    (R/'unload').mkdir(exist_ok=True)
    with ProcessPoolExecutor(2) as pool:
        list(pool.map(run,[(n,g) for g in [.005,.012,.022] for n in ('force_Swing_2_B','force_Swing_3_B')]))
