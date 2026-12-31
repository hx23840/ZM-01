"""Positive pitch unloading using only W11's gyro estimate and stance state."""
from walk13 import *
import platform_test
from balance import Balance
class Guard(Balance):
    def __init__(self,*a,gain=.012,**kw):
        super().__init__(*a,**kw)
        self.trim=0.
        self.gain=gain
        self.triggers=0
        self.hold=0
        self.index=0
    def update(self,load,gyro):
        q=super().update(load,gyro)
        if self.phase=='Swing' and self.pitch>.004 and self.rate[1]>.43 and load[1-self.leg]>8 and not self.hold:
            self.hold=17
            self.index=(1-self.leg)*5+3
            self.triggers+=1
        if self.hold:
            self.trim=min(self.gain,self.trim+self.gain/2)
            self.hold-=1
        else:
            self.trim=max(0,self.trim-self.gain/22)
        q[self.index]-=self.trim
        return q

def run(t):
    n,g=t
    platform_test.Balance=Guard
    params=dict(raise_mm=9,bias_mm=19,gain=g)
    r=trial(n,params,verbose=True)
    (R/'gate'/(n+'_'+str(g)+'.json')).write_text(json.dumps(r,indent=1)+'\n')

if __name__=='__main__':
    (R/'gate').mkdir(exist_ok=True)
    with ProcessPoolExecutor(2) as pool:
        list(pool.map(run,[(n,g) for g in [.012] for n in ('force_Swing_3_F','force_Swing_2_F','force_Swing_2_B','force_Swing_3_B')]))
