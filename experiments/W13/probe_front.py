from walk13 import *
def run(t):
 n,p=t
 r=trial(n,dict(raise_mm=9,bias_mm=19,**p))
 print(n,p,r['pass'],r['slip_mm'],r['peak_axis'],r['peak_Nm'],r['limit_ms'],r['tilt_deg'],flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:list(pool.map(run,[(n,dict(impact=p)) for n in ('force_Swing_3_F','force_Swing_2_F','force_Swing_2_B') for p in [0,.03,.045]]))
