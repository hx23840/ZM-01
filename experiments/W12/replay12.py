"""W11 replay with a passive load recorder. Simulated SI units unless marked."""
from concurrent.futures import ProcessPoolExecutor
import csv, json, sys
from pathlib import Path
import mujoco as mj
import numpy as np

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'results'
sys.path.insert(0,str(ROOT.parent/'W11'))
from platform_test import Platform, evaluate, OUT as RECORDS
from skeleton import J
import physics

REVISED = "--revised" in sys.argv
if REVISED:
    physics.M=ROOT/"model"
    OUT=OUT/"revised"

CASES = ('level','holdout_0','stress_150_3_R_201','stress_150_2_L_201',
         'force_Swing_2_B','trimmed_combined_47_holdout_0','cap85_150_3_R_201')
LIMITED = '--limited' in sys.argv
if LIMITED:
    assert REVISED
    OUT=ROOT/'results/limited'
    CASES=(*CASES,'holdout_1')
AXES = [j[0] for j in J]


def write_csv(name, rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def run(name):
    expected=json.loads((RECORDS/(name+'.json')).read_text())
    original=Platform.observe
    original_measure=Platform.measure
    foot_log=[]
    def measure(s):
        step=len(s.steps)+1
        idx=1-s.monitor_leg
        original_measure(s)
        if step in (9,10):
            delta=(s.sample()[0][idx]-s.origin[idx])*1000
            foot_log.append(dict(step=step,ms=s.tick,dx=delta[0],dy=delta[1],slip=np.linalg.norm(delta),
                load=s.data.sensordata[idx],turn=s.gait.turn,leg='LR'[idx]))
    if name=='holdout_1':Platform.measure=measure
    samples=[]
    traces=[]
    def record(s):
        original(s)
        d,m=s.data,s.model
        if s.tick==1:
            assert [m.body(i).name for i in range(2,m.nbody)]==AXES
            assert np.array_equal(m.actuator_trnid[:,0],np.arange(1,16))
            assert np.array_equal(m.jnt_bodyid[1:],np.arange(2,17))
            assert m.opt.timestep==.001
        mj.mj_rnePostConstraint(m,d)
        force=d.cfrc_int[2:,3:]
        axial=abs((force*d.xaxis[1:]).sum(1))
        # Use instantaneous one-sided limit, including speed and unit variation.
        tau=d.actuator_force
        cap=np.where(tau>=0,m.actuator_forcerange[:,1],-m.actuator_forcerange[:,0])
        samples.append(np.stack((d.qpos[7:],d.qvel[6:],tau,cap,
                                 np.linalg.norm(force,axis=1),axial)))
        if s.tick%10==0 or s.tick==1:
            traces.append(np.r_[s.tick,d.qpos,d.ctrl,d.sensordata[:2],tau,s.tilt])
    Platform.observe=record
    try:
        settings=expected['settings'].copy()
        if LIMITED:settings['balance']={**settings.get('balance',{}),'cap':2.0}
        actual=evaluate(settings,False)
    finally:
        Platform.observe=original
        Platform.measure=original_measure
    if foot_log:write_csv('contact.csv',foot_log)
    if LIMITED or name=='holdout_1' and REVISED:
        assert actual==json.loads((OUT/(name+'.json')).read_text())
    elif REVISED:
        (OUT/(name+'.json')).write_text(json.dumps(actual,indent=1,allow_nan=False)+'\n')
    elif actual!=expected:
        raise RuntimeError((name,[k for k in actual if actual[k]!=expected.get(k)]))
    q,v,t,cap,F,A=np.stack(samples,axis=1)
    tr=np.array(traces)
    np.savez_compressed(OUT/(name+'.npz'),ms=tr[:,0].astype(int),q=tr[:,1:23],
                        ctrl=tr[:,23:38],foot=tr[:,38:40],Nm=tr[:,40:55],tilt=tr[:,55])
    rows=[]
    for i,key in enumerate(AXES):
        u=abs(t[:,i])
        j=u.argmax()
        # W07 sizing model, with 1 ms concurrent force and torque rather than mixed maxima.
        lever=32.75 if key=='neck' else 29
        thickness=3 if key.endswith('knee') or REVISED and key.endswith('ankle_pitch') else 2
        m2=F[:,i]/2+(u*1000+lever*F[:,i])/20.5
        h=m2.argmax()
        rows.append(dict(case=name,axis=key,ms=len(q),min_deg=np.degrees(q[:,i].min()),
            max_deg=np.degrees(q[:,i].max()),peak_Nm=u[j],peak_ms=j+1,
            rms_Nm=np.mean(u*u)**.5,peak_rad_s=abs(v[:,i]).max(),at_peak_rad_s=v[j,i],
            min_reserve_Nm=(cap[:,i]-u).min(),limit_ms=int(np.sum(cap[:,i]-u<=1e-6)),
            peak_N=F[:,i].max(),axial_N=A[:,i].max(),M2_N=m2[h],M2_ms=h+1,
            N_at_M2=F[h,i],Nm_at_M2=u[h],bearing_MPa=m2[h]/(2*thickness),
            horn_N=((F[:,i]+u/.007)/4).max()))
    summary={'case':name,'exact_W11':actual==expected,**{k:actual[k] for k in
        ('pass','valid','x_mm','slip_mm','tilt_deg','limit_ms','peak_Nm')}}
    print(summary,flush=True)
    return summary,rows


if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    if '--contact' in sys.argv:
        _,rows=run('holdout_1')
        write_csv('contact_loads.csv',rows)
        sys.exit()
    if REVISED and not LIMITED:
        xml,bodies=physics.config()
        (ROOT/'model/flat.xml').write_text(xml.replace('W08','W12'))
        print('revised kg',sum(r['kg'] for r in bodies.values()),flush=True)
    with ProcessPoolExecutor(4) as pool:
        runs=list(pool.map(run,CASES))
    write_csv('runs.csv',[r for r,_ in runs])
    write_csv('loads.csv',[row for _,rows in runs for row in rows])
