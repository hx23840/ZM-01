from walk13 import *
def test(t):
 name,h,b=t
 try:r=trial(name,dict(raise_mm=h,bias_mm=b))
 except Exception as e:print(e);return
 print(name,h,b,r["pass"],r['fault'],r['slip_mm'],r['tilt_deg'],r['limit_ms'],r['peak_axis'],r['peak_Nm'],max(r['torque'][2:10:5]),r['peak_yaw_deg'],r['y_mm'],flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(5) as pool:list(pool.map(test,[(n,h,b) for n in ['force_Swing_3_F','force_Swing_2_B','stress_150_3_R_201','stress_390_2_L_307','force_Swing_3_B','force_Swing_2_F'] for h,b in [(9,17),(9,18),(8,18),(8,17),(10,18)]]))
