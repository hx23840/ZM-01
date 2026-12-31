"""Paired, millisecond force and actuator traces. W12 and W13 each run from reset."""
from verify13 import *
from balance import Balance
from fit13 import save
NAMES=['force_Swing_2_B','force_Swing_3_B','stress_150_3_R_201','stress_150_2_L_201']
def capture(arg):
    name,rev=arg
    new=rev=='W13'
    platform_test.Balance=Candidate if new else Balance
    reference=json.loads(((T if new else C)/(name+'.json')).read_text())
    samples=[]
    saved=Platform.observe
    def observe(s):
        saved(s)
        d=s.data
        m=s.model
        mj.mj_rnePostConstraint(m,d)
        tau=d.actuator_force
        cap=np.where(tau>=0,m.actuator_forcerange[:,1],-m.actuator_forcerange[:,0])
        samples.append((d.qpos.copy(),d.qvel[6:].copy(),tau.copy(),cap,
                        np.linalg.norm(d.cfrc_int[2:,3:],axis=1),d.ctrl.copy(),d.sensordata.copy(),s.gait.phase))
    Platform.observe=observe
    try:result=trial(name,OPTIONS if new else {})
    finally:Platform.observe=saved
    for key,value in result.items():
        if key!='w13_derating':assert value==reference[key],(key,name)
    q,v,t,c,f,cmd,sensors,ph=map(np.array,zip(*samples))
    t0=result['start_ms']
    rows=[]
    for i,a in enumerate(AXES):
        u=np.abs(t[:,i])
        j=u.argmax()
        hole=f[:,i]/2+(u*1000+f[:,i]*(32.75 if a=='neck' else 29))/20.5
        rows.append(dict(version=rev,case=name,joint=a,peak_Nm=u[j],relative_ms=j+1-t0,
             q_deg=np.degrees(q[j,i+7]),rad_s=v[j,i],rms_Nm=np.mean(u**2)**.5,
             min_margin_Nm=(c[:,i]-u).min(),min_margin_pct=100*np.min((c[:,i]-u)/c[:,i]),
             peak_reaction_N=f[:,i].max(),mount_N=hole.max(),
             bearing_MPa=hole.max()/(6 if a.endswith(('ankle_pitch','knee')) else 4)))
    ms=np.arange(1,len(q)+1)-t0
    section=(ms>=-200)&(ms<=950)
    np.savez_compressed(R/'traces'/(rev+'_'+name+'.npz'),ms=ms[section],q=q[section],vel=v[section],
                        Nm=t[section],bound=c[section],F=f[section],ctrl=cmd[section],
                        sensordata=sensors[section],phase=ph[section])
    return rows
if __name__=='__main__':
    (R/'traces').mkdir(exist_ok=True)
    with ProcessPoolExecutor(2) as pool:
        sets=pool.map(capture,[(n,v) for n in NAMES for v in ['W12','W13']])
        save(R/'loads.csv',[row for data in sets for row in data])
