"""W06, millimetres, XYZ forward/left/up. No actuator selection in kinematics."""
from pathlib import Path
import json,csv,math
import numpy as np
P=Path(__file__).resolve().parent
C=P/'cad'; M=P/'model'; R=P/'results'
for f in [C,M,R,P/'media']:f.mkdir(exist_ok=True)
axes=np.eye(3)
def chain():
    for h,sign in [('L',1),('R',-1)]:
        a,b,c,d,e=[h+'_'+n for n in ('hip_roll','hip_pitch','knee','ankle_pitch','ankle_roll')]
        yield a,'base',[0,sign*33,0],0,[-18,18]
        yield b,a,[0,0,-38],1,[-60,20]
        yield c,b,[0,0,-100],1,[0,90]
        yield d,c,[0,0,-100],1,[-38,28]
        yield e,d,[0,0,-38],0,[-15,15]
    for h,sign in [('L',1),('R',-1)]:
        yield h+'_shoulder','base',[0,sign*106,137],1,[-50,45]
        yield h+'_elbow',h+'_shoulder',[0,0,-90],1,[-85,0]
    yield 'neck','base',[0,0,170],2,[-45,45]
J=list(chain())
names=[j[0] for j in J]
home=np.radians([-0.,-25.84193276,51.68386552,-25.84193276,0]*2+[7,-22,7,-22,0])
def rot(i,q):
    u=axes[i];x,y,z=u
    return np.eye(3)*np.cos(q)+(1-np.cos(q))*np.outer(u,u)+np.sin(q)*np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
def frames(q=home,origin=(0,0,320),rotation=None):
    f={'base':(np.array(origin,float),np.eye(3) if rotation is None else rotation)}
    for (name,parent,v,axis,lim),a in zip(J,q):
        p,r=f[parent];f[name]=(p+r@v,r@rot(axis,a))
    return f
def descendants(n):
    parts={n}
    for a,b,*_ in J:
        if b in parts:parts.add(a)
    return parts
def study():
    with (M/'joints.csv').open('w',newline='') as out:
        w=csv.writer(out);w.writerow(['link','parent','x_mm','y_mm','z_mm','axis','low_deg','high_deg','home_deg'])
        for (n,b,v,k,lim),q in zip(J,home):w.writerow([n,b,*v,'XYZ'[k],*lim,round(math.degrees(q),4)])
    f=frames()
    for side in 'LR':
        p,r=f[side+'_ankle_roll']
        assert abs(p[2]-64)<1e-4 and np.max(abs(r-np.eye(3)))<1e-5
    # Coarse load estimate. A single planted leg at the bent home pose,
    # point masses per link, body weight supported by one foot, no accelerations.
    masses={'base':(.72,[0,0,104]),'neck':(.20,[0,0,54])}
    for h in 'LR':
        for n,m,z in [('hip_roll',.10,-5),('hip_pitch',.20,-50),('knee',.14,-66),('ankle_pitch',.035,-20),('ankle_roll',.16,-33),('shoulder',.145,-45),('elbow',.075,-53)]:
            masses[h+'_'+n]=m,[0,0,z]
    total=sum(m for m,_ in masses.values())
    data=[]
    for n,b,v,k,lim in J[:5]:
        p,r=f[n];u=r@axes[k]
        # Ground resultant vertical directly under the ankle.
        moment=np.cross((f['L_ankle_roll'][0]-p)*.001,[0,0,total*9.81])
        for child in sorted(descendants(n)):
            m,z=masses[child];o,rr=f[child]
            moment+=np.cross((o+rr@z-p)*.001,[0,0,-m*9.81])
        data.append([n,round(abs(float(moment@u)),5)])
    report=dict(point_budget_kg=round(total,4),bent_pose_Nm=data,
        lateral_33mm_Nm=round(total*9.81*.033,4),shoulder_horizontal_Nm=round(9.81*(.145*.045+.075*.143),4),
        elbow_horizontal_Nm=round(9.81*.075*.053,4),points=masses)
    (R/'screen.json').write_text(json.dumps(report,indent=2)+'\n')
    print(total,data,report['lateral_33mm_Nm'])
if __name__=='__main__':study()
