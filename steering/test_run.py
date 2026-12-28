"""Free-base switching, drive, brake, return to pads, unfold while stationary."""
import csv
from model import *

def smooth(t,a,b):
    x=max(0,min(1,(t-a)/(b-a)))
    return x*x*(3-2*x)

def gaps(m,d,s):
    z=[]
    for label in ['Pad0','Pad1','Tire','Front']:
        g=m.geom(s+label).id
        normal=d.geom_xmat[g].reshape(3,3)[2]
        sizes=m.geom_size[g]
        if label.startswith('Pad'):
            radius=np.abs(normal)@sizes
        elif m.geom_type[g]==mj.mjtGeom.mjGEOM_CYLINDER:
            radius=np.hypot(*normal[:2])*sizes[0]+abs(normal[2])*sizes[1]
        else:
            radius=sizes[0]
        z.append((d.geom_xpos[g,2]-radius)*1000)
    return min(z[:2]),min(z[2:])

def measure(m,d):
    forces=dict.fromkeys([s+k for s in 'LR' for k in ('Pad','Tire','Front')],0.)
    extra=0
    for i,c in enumerate(d.contact):
        g=m.geom(int(max(c.geom))).name
        key=g[:4] if 'Pad' in g else g
        if 0 in c.geom and key in forces:
            w=np.zeros(6)
            mj.mj_contactForce(m,d,i,w)
            forces[key]+=w[0]
        else:
            extra+=1
    tilt=np.degrees(np.arccos(np.clip(d.xmat[1,8],-1,1)))
    com=d.subtree_com[1]*1000
    # Rear support line from two pad rear edges in double stance.
    direction=d.xmat[1].reshape(3,3)[:2,0].copy()
    direction/=np.linalg.norm(direction)
    rear=max((d.geom(s+'Pad0').xpos[:2]*1000-48*d.geom(s+'Pad0').xmat.reshape(3,3)[:2,0])@direction for s in 'LR')
    return [d.time,*com,com[:2]@direction-rear,tilt,max(abs(d.actuator_force[:10])),
            *[d.joint(s+'Slide').qpos[0]*1000 for s in 'LR'],
            *[v for s in 'LR' for v in gaps(m,d,s)],*forces.values(),
            np.degrees(d.joint('Pivot').qpos[0]),d.actuator('Deploy').force[0],
            max(abs(d.actuator_force[[11,13]])),max(abs(d.actuator_force[[10,12]])),extra,
            *[d.qpos[i]*1000 for i in (0,1,2)],d.qvel[0]*1000,np.degrees(np.arctan2(direction[1],direction[0]))]
fields='time_s comX_mm comY_mm comZ_mm padRearXmargin_mm tilt_deg leg_Nm Lslide_mm Rslide_mm LpadGap_mm LwheelGap_mm RpadGap_mm RwheelGap_mm Lpad_N Lrear_N Lfront_N Rpad_N Rrear_N Rfront_N tray_deg tray_Nm pad_N drive_Nm extra baseX_mm baseY_mm baseZ_mm vx_mm_s yaw_deg'.split()

def run(name,turn=0,round_tire=False,load=35,offset=32,lag=0,speed=100,stiff=False,step=.0005):
    m=build(load,offset,round_tire=round_tire,export=name=='nominal',stiff=stiff,step=step)
    d=initial(m)
    rows=[];states=[]
    for i in range(round(8/step)):
        t=i*step
        for s,h in [('L',0),('R',lag)]:
            d.actuator(s+'Lift').ctrl[0]=.006*(smooth(t-h,.6,1.4)-smooth(t-h,4.3,5.1))
            d.actuator(s+'Drive').ctrl[0]=((speed-turn) if s=="L" else (speed+turn))/12*(smooth(t,1.7,2.45)-smooth(t,3.2,3.95))
        d.actuator('Deploy').ctrl[0]=np.pi/2*smooth(t,5.65,7.25)
        mj.mj_step(m,d)
        if (i+1)%round(.005/step)==0:
            mj.mj_forward(m,d)
            rows.append(measure(m,d))
            states.append(d.qpos.copy())
    a=np.array(rows)
    assert np.isfinite(a).all() and abs(d.time-8)<1e-6
    with (ROOT/(name+'.csv')).open('w') as out:
        w=csv.writer(out);w.writerow(fields);w.writerows(a.round(7))
    if name=='nominal':
        np.save(ROOT/'poses.npy',states)
    return {k:v for k,v in zip(fields,a.T)}

if __name__=='__main__':
    a=run('nominal')
    for k,v in a.items():
        print(k,np.round([v.min(),v.max(),*v[[99,319,550,829,1079,1599]]],4))
