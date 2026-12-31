"""Export repeatable bench demands around the new extrema. No motor I/O."""
from final14 import AXES, T, R, record, Platform, simulate, configured, ProcessPoolExecutor, save
from bench14 import read
import sys
JOBS = {
    "terrain": ("saw_130_35", 7),
    "shoulder": ("stress_150_3_R_11", 12),
    "knee": ("stress_390_3_R_11", 7),
    "hip": ("stress_150_3_R_101", 6),
    "early": ("stress_150_3_R_47", 7),
}
def source(key):
    name, i = JOBS[key]
    ref = record(name, T)
    return name, i, ref, ref.get('start_ms', ref['peak_ms'][i])
def check(key):
    name, i, ref, zero = source(key)
    rows = read(R / (key+'_load.csv'))
    field = 'from_push_ms' if 'start_ms' in ref else 'from_peak_ms'
    assert len(rows)==1701
    for k,row in enumerate(rows):
        assert row['case']==name and row['axis']==AXES[i] and int(row[field])==k-200
        assert int(row['tick_ms'])==zero+k-200
    peak=max(rows,key=lambda v:abs(float(v['output_Nm'])))
    assert int(peak['tick_ms'])==ref['peak_ms'][i]
    assert abs(abs(float(peak['output_Nm']))-ref['torque'][i])<1e-6
    print(key, name, peak[field],peak["output_Nm"],flush=True)
def capture(key):
    name,i,ref,zero=source(key)
    before=Platform.observe
    rows=[]
    field='from_push_ms' if 'start_ms' in ref else 'from_peak_ms'
    def observe(s):
        before(s)
        if -200<=s.tick-zero<=1500:
            d=s.data
            u=d.actuator_force[i]
            b=s.model.actuator_forcerange[i]
            rows.append(dict(case=name,axis=AXES[i],tick_ms=s.tick,**{field:s.tick-zero},
                phase=s.gait.phase,joint_rad=d.qpos[7+i],speed_rad_s=d.qvel[6+i],
                delivered_target_rad=d.ctrl[i],output_Nm=u,directional_limit_Nm=b[1] if u>=0 else -b[0],
                left_N=d.sensordata[0],right_N=d.sensordata[1]))
    Platform.observe=observe
    try:
        actual=simulate(name,configured())
    finally:
        Platform.observe=before
    assert actual==ref
    save(R/(key+'_load.csv'),rows)
    check(key)
if __name__=='__main__':
    if '--export' in sys.argv:
        with ProcessPoolExecutor(4) as p:list(p.map(capture,JOBS))
    else:
        for key in JOBS:check(key)
