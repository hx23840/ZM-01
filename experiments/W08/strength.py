"""Waist joint demand. Rigid upper bodies, four equal springs and no preload credit."""
from physics import *
from routes import wiring
import mujoco as mj
def upper():
    parts=json.loads((M/'parts.json').read_text())
    leads=json.loads((M/'wire_estimate.json').read_text())
    for name,(_,path) in wiring().items():
        mass=leads[name]['grams']/2
        for b,u in [path[0],path[-1]]:
            parts.append(dict(link=b,com=u,g=mass,I=np.eye(3)*mass*4))
    # Cut the welded base just below the chest. Separately articulated arms and head follow.
    props=matrix(parts)
    top=[x for x in parts if x['link']!='base' or x['com'][2]>65]
    props['base']=matrix(top)['base']
    return {n:props[n] for n in ['base',*names[10:]]}
def samples(q):
    bodies=upper()
    m=mj.MjModel.from_xml_path(str(M/'flat.xml'))
    d=mj.MjData(m)
    ids=[m.body(k).id for k in bodies]
    n=len(q)
    positions=np.empty((n,len(ids),3))
    T=np.empty((n,len(ids),3,3))
    for i,state in enumerate(q):
        d.qpos[:]=state
        mj.mj_kinematics(m,d)
        positions[i]=d.xpos[ids]
        T[i]=d.xmat[ids].reshape(-1,3,3)
    kg=np.array([a['kg'] for a in bodies.values()])
    c=np.array([a['com_m'] for a in bodies.values()])
    I=np.array([a['inertia_kg_m2'] for a in bodies.values()])
    world=positions+np.einsum('nbij,bj->nbi',T,c)
    lever=world-(positions[:,0]+.065*T[:,0,:,2])[:,None,:]
    return kg,world,T,T@I@T.swapaxes(-1,-2),lever
def envelope(q,dt=.020):
    kg,w,A,I,lever=samples(q)
    # Frame derivatives at 50 Hz. Endpoint frames are excluded.
    acc=np.diff(w,n=2,axis=0)/dt**2
    forces=(acc+[0,0,9.81])*kg[None,:,None]
    skew=((A[2:]-A[:-2])/(2*dt))@A[1:-1].swapaxes(-1,-2)
    skew=(skew-skew.swapaxes(-1,-2))/2
    omega=skew[:,:,[2,0,1],[1,2,0]]
    H=np.einsum('nbij,nbj->nbi',I[1:-1],omega)
    torque=np.cross(lever[2:-2],forces[1:-1])+(H[2:]-H[:-2])/(2*dt)
    def local(v):return np.einsum('nji,nj->ni',A[2:-2,0],v.sum(axis=1))
    return local(forces[1:-1]),local(torque)
def demand(F,Mm,b,eng):
    # Sum absolute moment contributions. Count all axial force as tensile.
    bolt=abs(F[:,2])/4+abs(Mm[:,0])/(4*b)+abs(Mm[:,1])/(4*.018)
    shear=np.linalg.norm(F[:,:2],axis=1)/4+abs(Mm[:,2])/(4*math.hypot(.018,b))
    return dict(axial_N=float(bolt.max()),transverse_N=float(shear.max()),
        thread_proxy_MPa=float(bolt.max()/(math.pi*2.5*eng)),
        head_pressure_MPa=float(bolt.max()/(math.pi/4*(4.4**2-2.9**2))),
        pocket_net_mm=30-math.hypot(18,b*1000)-(4 if eng>4 else 1.45))
def calculate():
    q=np.array([[0.,0.,.32,1,0,0,0,*home]])
    kg,w,A,I,lever=samples(q)
    cg=kg@lever[0]/kg.sum()
    rows={}
    for key,gravity in [('static',[[0,0,1]]),('design',[[x,y,z] for x in [-1,1] for y in [-1,1] for z in [-3,3]])]:
        F=np.array(gravity)*9.81*kg.sum()
        rows[key]=(F,np.cross(cg,F))
    for tag in ['endurance','crossing']:
        if (R/(tag+'.npz')).exists():
            with np.load(R/(tag+'.npz')) as log:
                assert np.all(np.diff(log['ms'])==20)
                rows[tag]=envelope(log['q'])
    out=dict(upper_kg=float(kg.sum()),com_from_joint_mm=(cg*1000).tolist())
    for k,(F,T) in rows.items():
        out[k]=dict(max_abs_N=abs(F).max(0).tolist(),max_abs_Nm=abs(T).max(0).tolist(),
                 W07_layout=demand(F,T,.010,4),W08=demand(F,T,.016,6.5))
    (R/'strength.json').write_text(json.dumps(out,indent=2))
    print(json.dumps(out['design']),flush=True)
if __name__=='__main__':calculate()
