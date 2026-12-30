"""Full-tree path proposals. Points are link-local, mm. Extra length is not a bend model."""
from skeleton import *
def wiring():
    paths={}
    def base(*a):return ('base',a)
    def head(*a):return ('neck',a)
    def add(k,d,*points):paths[k]=(d,points)
    add('supply',4,base(-11,-18,74),base(-11,-18,69.7),base(9,-18,69.7),base(9,-18,72))
    add('neck',3,base(13,0,111),base(20,0,111),base(15,0,119),base(15,0,127))
    add('vision',3,base(13,12,120),base(23,13,125),base(24,24,130),base(24,24,159),base(-15,24,159),head(-15,0,-7),head(-15,0,15),head(-7,0,35),head(0,0,50))
    for h,s in [('L',1),('R',-1)]:
        def loc(j,*v):return (h+'_'+j,v)
        def m1(y):return loc('hip_roll',-23,y,15)
        def m2(x):return loc('hip_pitch',x,-23,-15)
        def m3(x):return loc('hip_pitch',x,-23,-85)
        def m4(x):return loc('knee',x,-23,-85)
        def shoulder(x):return loc('shoulder',x,-23,-15)
        add(h+'_eye',2,head(0,0,50),head(9,40*s,56),head(17.5,40*s,56))
        add(h+'_torso_to_hip',3,base(13,23*s,91),base(19,23*s,91),base(20,23*s,83),base(17,31*s,70),base(-24,31*s,70),base(-26,38*s,70),base(-29,38*s,81),base(-50,38*s,81),base(-50,38*s,42),base(-40,38*s,20),loc('hip_roll',-32,4.5,15),m1(4.5))
        add(h+'_hip_axes',3,m1(-4.5),loc('hip_roll',-40,-4.5,15),loc('hip_roll',-40,-18,1),loc('hip_roll',-23,-28,-20),loc('hip_pitch',-8,-29,-13),m2(-4.5))
        add(h+'_thigh',3,m2(4.5),loc('hip_pitch',4.5,-30,-18),loc('hip_pitch',-4.5,-30,-82),m3(-4.5))
        add(h+'_knee',3,m3(4.5),loc('hip_pitch',4.5,-30,-85),loc('knee',15,-30,-30),loc('knee',4.5,-30,-85),m4(4.5))
        add(h+'_ankle',3,m4(-4.5),loc('knee',-6,-30,-90),loc('ankle_pitch',-25,-29,-13),loc('ankle_pitch',-33,-17,-33),loc('ankle_roll',-32,-4.5,-15),loc('ankle_roll',-23,-4.5,-15))
        p=[base(13,32*s,110),base(21,35*s,110),base(18,31*s,128.5),base(-7,31*s,128.5),base(-7,38*s,127),base(-7,38*s,119),base(-7,71*s,119)]
        if s<0:p.extend([base(-29,-76,119),base(-29,-137,119),loc('shoulder',-7,-33,-15)])
        add(h+'_arm_feed',3,*p,shoulder(-4.5))
        add(h+'_arm_link',3,shoulder(4.5),loc('shoulder',4.5,-30,-18),loc('shoulder',4.5,-30,-72),loc('shoulder',4.5,-23,-75))
    return paths
def projected(name,q):
    # Link transforms for simultaneous motion, in the root frame.
    tr={'base':(np.zeros((len(q),3)),np.broadcast_to(np.eye(3),(len(q),3,3)))}
    for i,(key,parent,v,k,lim) in enumerate(J):
        p,r=tr[parent];axis=axes[k];x,y,z=axis
        t=q[:,i,None,None];c=np.cos(t)
        a=np.eye(3)*c+(1-c)*np.outer(axis,axis)+np.sin(t)*np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
        tr[key]=p+r@v,r@a
    return {n:np.stack([tr[b][0]+tr[b][1]@z for b,z in path],axis=1) for n,(_,path) in wiring().items()}
def main():
    data=wiring()
    (M/'wire_routes.json').write_text(json.dumps(data,indent=1))
    xyz=projected('travel',np.load(R/'long.npz')['q'][:,7:])
    records={}
    with (C/'harness.csv').open('w',newline='') as file:
        w=csv.writer(file);w.writerow('branch OD_mm min_mm max_mm span_mm study_length_mm g_per_m grams'.split())
        for key,cloud in xyz.items():
            d,path=data[key]
            dist=np.linalg.norm(np.diff(cloud,axis=1),axis=2).sum(1)
            length=math.ceil((dist.max()*1.12+12)/5)*5
            line_mass={2:7,3:14,4:25}[d]
            grams=line_mass*length/1000
            records[key]=dict(mm=length,grams=grams,from_link=path[0][0],to_link=path[-1][0])
            w.writerow([key,d,*np.round([dist.min(),dist.max(),dist.max()-dist.min()],3),length,line_mass,grams])
    (M/'wire_budget.json').write_text(json.dumps(records,indent=1))
    print('branches',len(xyz),'estimated grams',sum(v['grams'] for v in records.values()))
if __name__=='__main__':main()
