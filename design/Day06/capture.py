"""Recover only missing synchronized extrema. Preserve the archived controller and case settings."""
from common import *
from concurrent.futures import ProcessPoolExecutor
sources={(7,'speed_rad_s'):H/'knee_speed.csv',(7,'rms_Nm'):H/'knee_rms.csv',(6,'peak_Nm'):H/'hip_peak.csv',(8,'speed_rad_s'):H/'ankle_speed.csv',(7,'peak_Nm'):R/'knee_peak.csv',(7,'reserve_pct'):R/'late_knee.csv',(5,'peak_Nm'):R/'R_hip_roll.csv',(5,'reserve_pct'):R/'R_hip_roll.csv',(8,'peak_Nm'):R/'R_ankle_pitch.csv',(8,'reserve_pct'):R/'R_ankle_pitch.csv'}
def need(n):return [i for i,metrics in jobs()[n].items() if any((i,k) not in sources for k in metrics)]
def target(n):return D/'traces'/(n+'.npz')
def run(n):
 sys.path.insert(0,str(W))
 from run15 import replay,AXES
 assert list(AXES[:10])==names
 ind=need(n)
 result,z=replay(n,js(W/'release.json'),True)
 assert result==record(n),n
 assert np.array_equal(z['tick'],np.arange(1,result['time_ms']+1))
 np.savez_compressed(target(n),joints=np.array(names)[ind],tick_ms=z['tick'].astype('i4'),speed_rad_s=z['speed'][:,ind],output_Nm=z['torque'][:,ind],cap_Nm=z['limit'][:,ind],position_rad=z['q'][:,np.array(ind)+7])
 print(n,ind,result['time_ms'],flush=True)
if __name__=='__main__':
 todo=sorted([n for n in jobs() if need(n) and not target(n).exists()],key=lambda n:-record(n)['time_ms'])
 print('Missing',[(k,record(k)['time_ms']) for k in todo],flush=True)
 with ProcessPoolExecutor(3) as pool:list(pool.map(run,todo))
