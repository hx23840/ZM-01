"""Secondary demand windows for the five-axis bench plan, checked against archived trials."""
from run15 import *
from bench14 import save,read
jobs={'hip_peak':('stress_150_3_R_23',6),'shoulder_peak':('stress_150_3_R_11',12),
      'knee_peak':('saw_130_35',7),'late_knee':('test_stress_390_3_R_1237',7)}
def build(key):
    n,j=jobs[key]
    r=record(n,OUT/'release')
    r2,z=replay(n,json.loads((HERE/'release.json').read_text()),True)
    assert r==r2
    t0=r.get('start_ms',r['peak_ms'][j])
    def row(t):
        k=t-1
        return dict(case=n,axis=AXES[j],tick_ms=t,offset_ms=t-t0,phase=z['phase'][k],joint_rad=z['q'][k,7+j],
                    speed_rad_s=z['speed'][k,j],delivered_target_rad=z['command'][k,j],output_Nm=z['torque'][k,j],
                    directional_limit_Nm=z['limit'][k,j],left_N=z['sensors'][k,0],right_N=z['sensors'][k,1])
    save(OUT/(key+'.csv'),[row(t) for t in range(t0-200,t0+1501)])
def check():
    for key,(n,j) in jobs.items():
        r=record(n,OUT/'release')
        rows=read(OUT/(key+'.csv'))
        assert len(rows)==1701
        origin=r.get('start_ms',r['peak_ms'][j])
        for i,row in enumerate(rows):
            assert int(row['offset_ms'])==i-200 and int(row['tick_ms'])==origin+i-200
            assert row['case']==n and row['axis']==AXES[j]
        peak=max(rows,key=lambda r:abs(float(r['output_Nm'])))
        assert abs(abs(float(peak['output_Nm']))-r['torque'][j])<1e-6
        assert int(peak['tick_ms'])==r['peak_ms'][j]
        print(key,peak['output_Nm'],peak['offset_ms'])
if __name__=='__main__':
    if '--export' in sys.argv:
        with ProcessPoolExecutor(4) as pool:list(pool.map(build,jobs))
    check()
