"""Capture original and revised stress runs at 1 kHz, using identical seeds."""
from final14 import *
from assess13 import read

def capture(name):
    a=simulate(name,{},legacy=True,trace=True)
    assert a==record(name),name
    print('baseline',name,flush=True)

def export(n):
    i=7 if n==K else 12
    b=record(n,T)
    a=record(n)
    start=a['start_ms']
    assert start==b['start_ms']
    for ver,src in [('W13',a),('W14',b)]:
        with np.load(R/'traces'/(ver+'_'+n+'.npz')) as f:
            z=dict(f)
        assert np.array_equal(np.arange(1,src['time_ms']+1),z['tick'])
        assert np.allclose(np.abs(z['torque']).max(axis=0),src['torque'],atol=1e-6,rtol=0)
        assert np.allclose((100*(1-abs(z['torque'])/z['limit'])).min(axis=0),src['margin_pct'])
        if ver=='W13':continue
        def packet(j):
            return dict(case=n,axis=AXES[i],tick_ms=j+1,from_push_ms=j+1-start,phase=z['phase'][j],
                joint_rad=z['q'][j,i+7],speed_rad_s=z['speed'][j,i],
                delivered_target_rad=z['command'][j,i],output_Nm=z['torque'][j,i],
                directional_limit_Nm=z['limit'][j,i],left_N=z['sensors'][j,0],right_N=z['sensors'][j,1])
        # Time-aligned target for an instrumented load emulator. No servo bus frames.
        save(R/(AXES[i]+'_window.csv'),(packet(j) for j in range(start-201,start+1500)))
if __name__=='__main__':
    if '--baseline' in sys.argv:
        with ProcessPoolExecutor(2) as pool:list(pool.map(capture,[K,S]))
    elif "--export" in sys.argv:
        for n in (K,S):export(n)
    else:
        for n in (K,S):
            r=simulate(n,configured(),trace=True)
            assert r==record(n,T)
            export(n)
