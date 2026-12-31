"""Test stance-ankle roll correction when a disturbance tips the torso toward support."""
from gate import Guard,platform_test
from walk13 import *
class Roll(Guard):
    def __init__(self,*a,ankle=.02,**kw):
        super().__init__(*a,**kw)
        self.ankle=ankle
        self.acc=0.
        self.sgn=0
        self.start_roll=None
        self.roll_events=[]
    def update(self,load,gyro):
        q=super().update(load,gyro)
        sign=1-2*self.leg
        if self.phase=='Swing' and self.start_roll is None and sign*self.rate[0]>.30 and load[1-self.leg]>8:
            self.start_roll=self.ms
            self.sgn=sign
            self.af=5*(1-self.leg)+4
            self.roll_events.append([self.ms,self.leg])
        if self.start_roll is not None:
            t=self.ms-self.start_roll
            x=min(1,t/40,max(0,(380-t)/200))
            q[self.af]+=self.sgn*self.ankle*x
            if t>=380:self.start_roll=None
        return q

def run(t):
    n,a=t
    platform_test.Balance=Roll
    r=trial(n,dict(raise_mm=9,bias_mm=19,ankle=a))
    print(n,a,r['pass'],r['fault'],r['tilt_deg'],r['slip_mm'],r['limit_ms'],r['peak_Nm'],r['y_mm'],flush=True)
    (R/'roll'/(n+'_'+str(a)+'.json')).write_text(json.dumps(r,indent=1)+'\n')
if __name__=='__main__':
    (R/'roll').mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        list(pool.map(run,[(n,a) for a in [.008,.016,.028] for n in ['limit_2_R5','edge_550_2_R','edge_150_2_R']]))
