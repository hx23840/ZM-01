"""Recover synchronized samples for the five revised extrema, with exact archive checks."""
from pathlib import Path
import sys,json,csv
import numpy as np
HERE=Path(__file__).resolve().parent
W=HERE.parents[1]/'experiments/W15'
sys.path.insert(0,str(W))
from run15 import replay,record,OUT,AXES,ProcessPoolExecutor
JOBS={'hip_peak':('test_stress_150_3_R_1237',6,'torque'),
      'shoulder_peak':('test_stress_150_3_R_1367',12,'torque'),
      'knee_speed':('test_stress_390_3_R_1367',7,'speed'),
      'knee_rms':('test_stress_150_3_R_1483',7,'rms'),
      'ankle_speed':('new_stress_150_3_R_907',8,'speed')}
def extract(key):
    n,i,field=JOBS[key]
    r,z=replay(n,json.loads((W/'release.json').read_text()),True)
    assert r==record(n,OUT/'release')
    u=z['torque'][:,i];v=z['speed'][:,i]
    assert abs(max(abs(u))-r['torque'][i])<1e-6 and abs(max(abs(v))-r['max_rad_s'][i])<1e-5
    assert abs(np.sqrt(np.mean(u*u))-r['rms'][i])<1e-6
    j=int(np.argmax(abs(v if field=='speed' else u)))
    with (HERE/(key+'.csv')).open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow('tick_ms from_push_ms phase joint_rad delivered_rad speed_rad_s output_Nm directional_cap_Nm left_N right_N'.split())
        for k,t in enumerate(z['tick']):
            out.writerow([t,t-r['start_ms'],z['phase'][k],*[round(float(x),10) for x in (z['q'][k,i+7],z['command'][k,i],v[k],u[k],z['limit'][k,i],*z['sensors'][k,:2])]])
    print(key,n,j+1,u[j],v[j],flush=True)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:list(pool.map(extract,JOBS))
