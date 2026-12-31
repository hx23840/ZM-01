from gate import Guard,platform_test
from walk13 import *
from walker import smooth
class Stabilise(Guard):
    def __init__(self,*a,seek=6,side_gain=0,cap_switch=1.3,**kw):
        super().__init__(*a,**kw)
        self.seek=seek
        self.side_gain=side_gain
        self.cap_switch=cap_switch
        self.hand=None
        self.side_start=0
        self.leg_id=0
        self.shift=0.
        self.extra=0.
        previous=self.inverse
        self.pair=0
        def target(x,y,z):
            self.pair=1-self.pair
            return previous(x,y+self.shift,z-(self.extra if 1-self.pair==self.leg_id else 0.))
        self.inverse=target
    def update(self,load,gyro):
        old=self.phase
        if old=='Swing':
            sign=2*self.leg-1
            if self.hand is None and sign*self.rate[0]<-.37 and sign*self.roll<-.012:
                self.hand=self.ms
                self.leg_id=self.leg
            if self.hand is not None:
                self.shift=sign*self.side_gain*.001*smooth((self.ms-self.hand)/180)
                if self.age>=105 and load[self.leg]<1:
                    self.extra=min(self.seek*.001,self.extra+.000105)
        if old=='Shift' or old=='Center':
            self.hand=None
            self.shift*=.976
            self.extra=max(0.,self.extra-.00006)
        q=super().update(load,gyro)
        if old=='Settle' and self.phase=='Shift' and self.cautious and len(self.history)>1:
            h=self.history
            if not h[-1]['short'] and h[-2]['short']:
                self.turn=np.clip(self.turn,-self.cap_switch,self.cap_switch)
        return q
def run(t):
    n,s,b=t
    platform_test.Balance=Stabilise
    params=dict(raise_mm=9,bias_mm=19,seek=s,side_gain=b)
    r=trial(n,params)
    print(n,s,b,r['pass'],r['fault'],r['tilt_deg'],r['slip_mm'],r['limit_ms'],r['peak_Nm'],r['peak_yaw_deg'],r['y_mm'],flush=True)
    (R/'stabilise'/(n+'_'+str(s)+'_'+str(b)+'.json')).write_text(json.dumps(r,indent=1)+'\n')
if __name__=='__main__':
    (R/'stabilise').mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        list(pool.map(run,[(n,s,b) for s,b in [(6,0),(6,8),(6,-8)] for n in ['limit_2_R5','edge_550_2_R']]))
