"""Run each complete scenario from reset using W12 CAD properties and W11 acceptance."""
from absorb import *
T=R/'final'
OPTIONS=dict(trim=[6,3,3,-60,-15],threshold=.21,ramp=45,dwell=175,release=500)

class Candidate(Absorb):
    def __init__(self,**kw):
        super().__init__(**kw)
        self.command_log=[]
    def update(self,load,gyro):
        q=super().update(load,gyro)
        if self.hit is not None:self.command_log.append([self.ms,*np.round(q,7)])
        return q

def execute(t):
    name,loss=t
    folder=T if not loss else R/'loss'
    key=name if not loss else name+'_'+str(loss)
    platform_test.Balance=Candidate
    orig=Platform.observe
    selected=[]
    def observe(s):
        orig(s)
        if not selected:selected.append(s)
    Platform.observe=observe
    try:r=trial(name,OPTIONS,loss)
    finally:Platform.observe=orig
    g=selected[0].gait
    r.update(responses=g.triggers,active_targets=g.command_log)
    (folder/(key+'.json')).write_text(json.dumps(r,indent=1,allow_nan=False)+'\n')
    print(key,r['pass'],r['valid'],r['slip_mm'],r['limit_ms'],r['peak_Nm'],r['peak_axis'],g.triggers,flush=True)

if __name__=='__main__':
    T.mkdir(exist_ok=True)
    (R/'loss').mkdir(exist_ok=True)
    names=cases()
    back=['force_Swing_2_B','force_Swing_3_B']
    tasks=[(n,0) for n in back+['level']+[n for n in names if n not in back+['level']]]
    if '--loss' in sys.argv:
        tasks=[(n,a) for a in [.003,.03,.05,.06,.07,.1] for n in back]
    with ProcessPoolExecutor(4) as pool:list(pool.map(execute,tasks))
