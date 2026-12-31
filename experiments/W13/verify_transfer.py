from absorb import *
def run(t):
    n,m,ramp,thr,dwell,release=t
    platform_test.Balance=Absorb
    options=dict(trim=m,threshold=thr,ramp=ramp,dwell=dwell,release=release)
    r=trial(n,options)
    print(n,m,ramp,thr,dwell,release,r['pass'],r['slip_mm'],r['limit_ms'],r['peak_Nm'],r['peak_axis'],max(r['torque'][2:10:5]),max(r['torque'][10:]),flush=True)
    (R/'coordinated'/(n+'_'+'_'.join(map(str,[*m,ramp,thr,dwell,release]))+'.json')).write_text(json.dumps(r,indent=1)+'\n')
if __name__=='__main__':
    (R/'coordinated').mkdir(exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(run,[(n,m,50,.21,125,180) for m in [(8,0,4,-75),(8,0,4,-45),(0,12,0,-75),(0,0,0,-75)] for n in ['force_Swing_2_B','force_Swing_3_B']]))
