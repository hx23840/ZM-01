from gate import Guard,platform_test
from walk13 import *
def run(t):
    n,rough=t
    platform_test.Balance=Guard
    r=trial(n,dict(raise_mm=9,bias_mm=19,rough=rough))
    print(n,rough,r['pass'],r['fault'],r['tilt_deg'],r['slip_mm'],r['limit_ms'],r['peak_Nm'],r['y_mm'],max(r['torque'][2:10:5]),flush=True)
    (R/'rough'/(n+'_'+str(rough)+'.json')).write_text(json.dumps(r,indent=1)+'\n')
if __name__=='__main__':
    (R/'rough').mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        list(pool.map(run,[(n,a) for a in [3,4,5] for n in ['limit_2_R5','edge_550_2_R','edge_150_2_R','stress_150_3_R_201','force_Swing_2_B']]))
