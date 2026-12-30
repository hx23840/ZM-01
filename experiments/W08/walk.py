"""W01. Independent, intentionally simplified floating-base ZM-01 stance and step study.
No imported policy, no external support, no root resets after initialization. SI units.
"""
from pathlib import Path
from math import sin,cos,atan2,acos,pi,hypot
import json
import numpy as np
import mujoco as mj
HERE=Path(__file__).resolve().parent
def xml(span,friction=.8,limit=.98,kp=75):
    legs='';act=''
    for tag,sign in [('L',1),('R',-1)]:
        joints=[tag+'_'+k for k in ['hip_roll','hip_pitch','knee','ankle_pitch','ankle_roll']]
        act+=''.join(f'<position joint="{j}" kp="{kp}" kv="1.5" forcerange="{-limit} {limit}"/>' for j in joints)
        legs+=f"""
      <body name="{tag}_thigh" pos="0 {span*sign/2000} 0">
        <joint name="{joints[0]}" axis="1 0 0" range="-25 25"/>
        <joint name="{joints[1]}" axis="0 1 0" range="-70 25"/>
        <geom type="capsule" fromto="0 0 0 0 0 -.10" size=".018" mass=".155"/>
        <body name="{tag}_shin" pos="0 0 -.10">
          <joint name="{joints[2]}" axis="0 1 0" range="0 100"/>
          <geom type="capsule" fromto="0 0 0 0 0 -.10" size=".016" mass=".140"/>
          <body name="{tag}_foot" pos="0 0 -.10">
            <joint name="{joints[3]}" axis="0 1 0" range="-38 38"/>
            <joint name="{joints[4]}" axis="1 0 0" range="-22 22"/>
            <geom type="box" pos="0 0 -.022" size=".016 .018 .022" mass=".065" rgba=".15 .20 .24 1"/>
            <geom type="box" name="{tag}_sole" pos=".016 0 -.054" size=".056 .028 .010" mass=".060" rgba=".91 .46 .16 1"/>
          </body>
        </body>
      </body>"""
    return f"""<mujoco model="ZM01_W01_{span}">
  <compiler angle="degree"/>
  <option timestep=".001" integrator="implicitfast" cone="elliptic" gravity="0 0 -9.81"/>
  <default><joint damping=".07" armature=".001"/><geom friction="{friction} .002 .0001" solref=".006 1" rgba=".91 .85 .75 1" contype="1" conaffinity="2"/></default>
  <worldbody>
    <geom name="floor" type="plane" size="2 2 .1" rgba=".43 .48 .47 1" contype="2" conaffinity="1"/>
    <body name="base" pos="0 0 .244">
      <freejoint/>
      <geom type="box" pos="0 0 .016" size=".030 .056 .021" mass=".198"/>
      <geom type="box" pos="0 0 .103" size=".047 .067 .057" mass=".52" rgba=".95 .45 .10 1"/>
      <geom type="box" pos="0 0 .212" size=".047 .075 .044" mass=".180"/>
      {legs}
    </body>
  </worldbody>
  <actuator>{act}</actuator>
</mujoco>"""
def smooth(t):
    u=max(0,min(1,t))
    return u*u*u*(10+u*(-15+6*u))
def ik(dx,dy,lift):
    z=.18-lift
    roll=atan2(dy,z)
    flex=acos(hypot(dx,hypot(z,dy))/.2)
    pitch=-atan2(dx,hypot(z,dy))-flex
    return [roll,pitch,2*flex,-pitch-2*flex,-roll]
def reference(span,time,steps=6,amplitude=.65,step=.024,lift=.012):
    stance=span*.001*amplitude
    foot=[0.,0.];height=[0.,0.];y=0.;body=0.
    for i in range(steps):
        if time<=0: break
        k=i%2
        y+=((-1 if k==0 else 1)*stance-y)*smooth(time/1.4)
        body+=(sum(foot)/2-body)*smooth(time/1.4)
        u=max(0,min(1,(time-1.4)/.9))
        height[k]=lift*sin(pi*u)**2
        foot[k]+=(foot[1-k]+step-foot[k])*smooth(u)
        time-=2.3
    if time>0:
        y*=1-smooth(time/1.4)
        body+=(sum(foot)/2-body)*smooth(time/1.4)
    return np.array(ik(foot[0]-body,-y,height[0])+ik(foot[1]-body,-y,height[1]))
def trial(span,friction=.8,limit=.98,kp=75,delay=0,steps=6,amplitude=.65,idle=30,seed=None,period=20,save=None):
    model=mj.MjModel.from_xml_string(xml(span,friction,limit,kp));d=mj.MjData(model)
    d.qpos[7:]=d.ctrl[:]=reference(span,0);mj.mj_forward(model,d)
    assert abs(model.body_mass.sum()-1.738)<1e-6
    ids=[model.geom(t+'_sole').id for t in 'LR']
    out=[];peak=0.;sat=0;maxcmd=0.;bad=0;force=np.zeros(6)
    first=None
    rng=np.random.default_rng(seed)
    frames=[];pending={}
    stand_z=[];unloaded=0
    initial_z=d.qpos[2]
    for i in range(round((idle+2.3*steps+3)*1000)):
        if save and i%10==0:frames.append(d.qpos.copy())
        if i%period==0:
            command=reference(span,i/1000-idle,steps=steps,amplitude=amplitude)
            lag=delay if seed is None else rng.integers(15,31)
            pending[i+lag]=command
            maxcmd=max(maxcmd,float(np.max(np.abs(command))))
            bad+=int(np.any(command<model.jnt_range[1:,0]-1e-9) or np.any(command>model.jnt_range[1:,1]+1e-9))
        if i in pending:d.ctrl[:]=pending.pop(i)
        mj.mj_step(model,d)
        peak=max(peak,float(max(abs(d.actuator_force))))
        sat+=int(max(abs(d.actuator_force))>=limit-.00001)
        if i%10: continue
        load=[0.,0.]
        for j,contact in enumerate(d.contact):
            if 0 not in contact.geom:continue
            for k,g in enumerate(ids):
                if g in contact.geom:
                    mj.mj_contactForce(model,d,j,force);load[k]+=float(force[0])
        tilt=np.degrees(np.arccos(np.clip(d.xmat[1,8],-1,1)))
        pos=d.geom_xpos[ids]
        # Height of lowest sole corner, not the sole center.
        low=[pos[k,2]-np.dot(abs(d.geom_xmat[g].reshape(3,3)[2]),model.geom_size[g]) for k,g in enumerate(ids)]
        out.append([i/1000,*d.xpos[1],tilt,*d.subtree_com[0],*load,*low,*pos[:,0],*pos[:,1],max(abs(d.actuator_force))])
        if tilt>30 or d.xpos[1,2]<.16:
            first=i/1000;break
    if save:np.save(HERE/(save+'.npy'),np.array(frames))
    a=np.array(out)
    assert np.isfinite(a).all()
    contacts=[]
    for i in range(steps):
        k=i%2;t0=idle+2.3*i+1.4
        mask=(a[:,0]>=t0-.1)&(a[:,0]<=t0+1.05)
        before=a[a[:,0]<t0]
        after=a[a[:,0]>=t0+1.0]
        if not mask.any():break
        seg=a[mask]
        good=(seg[:,10+k]>.003)&(seg[:,8+k]<.5)&(seg[:,9-k]>5)
        durations=np.diff(np.flatnonzero(np.r_[1,~good,1]))-1
        air=round(float(max(durations))*.01,3)
        advance=round(float(1000*(after[0,12+k]-before[-1,12+k])),2) if len(after) else None
        slip=round(float(1000*np.max(np.linalg.norm(seg[:,[13-k,15-k]]-seg[0,[13-k,15-k]],axis=1))),2)
        contacts.append(dict(leg='LR'[k],air_s=air,advance_mm=advance,stance_slip_mm=slip,peak_clearance_mm=round(float(seg[:,10+k].max()*1000),2),ok=bool(air>=.1 and advance is not None and advance>10 and slip<=3)))
    res=a[(a[:,0]>=.2)&(a[:,0]<idle)]
    steady=np.max(np.abs(a[-100:,1:3]-a[-1,1:3]))*1000
    stand_ok=bool(len(res)>0 and res[-1,0]>=idle-.011 and res[:,4].max()<5 and res[:,8:10].min()>1)
    summary=dict(lag_seed=seed,period_ms=period,sway_mm=round(span*amplitude,3),stand_ok=stand_ok,rest_xy_mm=round(float(steady),4),span_mm=span,friction=friction,torque_limit_Nm=limit,kp=kp,delay_ms=delay,requested_steps=steps,initial_hold_s=idle,peak_tilt_deg=round(float(a[:,4].max()),3),end_x_mm=round(float(1000*a[-1,1]),2),end_y_mm=round(float(1000*a[-1,2]),2),abort_at_s=first,peak_Nm=round(peak,4),saturation_ms=sat,invalid_cmd_frames=bad,steps=contacts,valid_steps=sum(r['ok'] for r in contacts),stop_drift_mm=round(float(np.ptp(a[a[:,0]>=a[-1,0]-1,1])*1000),3),end_load_N=a[-1,8:10].round(3).tolist())
    summary['screen_ok']=bool(stand_ok and not first and not bad and summary['valid_steps']==steps and min(summary['end_load_N'])>1 and steady<1 and summary['peak_tilt_deg']<10)
    return summary,a
def main():
    results={}
    for span in [66,80,96]:
        (HERE/f'flat-{span}.xml').write_text(xml(span))
        cases=[('base',{}),('same43',dict(amplitude=43/span,idle=1)),('same52',dict(amplitude=52/span,idle=1)),('low_grip',dict(friction=.4,idle=1)),('reduced',dict(limit=.70,idle=1)),('fastloop',dict(period=5,idle=1))]
        cases+=[('lag'+str(seed),dict(seed=seed,idle=1)) for seed in range(5)]
        for name,kw in cases:
            key=f'{span}_{name}'
            save=key if name=='base' else None
            s,a=trial(span,save=save,**kw)
            if save:
                np.savetxt(HERE/(save+'.tsv'),a,fmt='%.7f',delimiter='\t',header='t_s base_x_m base_y_m base_z_m tilt_deg com_x_m com_y_m com_z_m L_N R_N L_clear_m R_clear_m L_x_m R_x_m L_y_m R_y_m peak_Nm'.replace(' ','\t'),comments='')
            print(key,s['valid_steps'],s['saturation_ms'],s['peak_tilt_deg'],s['end_x_mm'],s['screen_ok'],flush=True)
            results[key]=s
    (HERE/'results.json').write_text(json.dumps(results,indent=2)+'\n')
if __name__=='__main__':main()
