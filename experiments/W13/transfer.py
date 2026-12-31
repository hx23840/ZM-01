from walk13 import *
from balance import Balance
import platform_test

class Transfer(Balance):
    def __init__(self,*a,trim=(0,0,0),threshold=.31,**kw):
        super().__init__(*a,**kw)
        self.adjust=np.array(trim)*.001
        self.threshold=threshold
        self.hit=None
        self.triggers=[]
    def update(self,load,gyro):
        q=super().update(load,gyro)
        if self.phase=='Swing' and self.age<115 and self.rate[1]<-self.threshold and load[1-self.leg]>8 and self.hit is None:
            self.hit=self.ms
            self.idx=(1-self.leg)*5+1
            self.triggers.append(self.hit)
        if self.hit is not None:
            t=self.ms-self.hit
            q[self.idx:self.idx+3]+=self.adjust*min(1.,(t+5)/15,max(0.,(190-t)/130))
            if t>=190:self.hit=None
        return q

def run(t):
    n,m=t
    platform_test.Balance=Transfer
    r=trial(n,dict(trim=m))
    print(n,m,r['pass'],r['fault'],r['tilt_deg'],r['slip_mm'],r['limit_ms'],r['peak_axis'],r['peak_Nm'],max(r['torque'][2:10:5]),flush=True)
    (R/'transfer'/(n+'_'+'_'.join(map(str,m))+'.json')).write_text(json.dumps(r,indent=1)+'\n')
if __name__=='__main__':
    (R/'transfer').mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        list(pool.map(run,[('force_Swing_2_B',m) for m in [(0,0,10),(0,0,-10),(10,0,0),(-10,0,0),(-8,16,-8),(8,-16,8),(10,0,-10),(-10,0,10)]]))
