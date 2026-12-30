"""Compute actual link inertias via B-Rep volume integration and the parallel axis theorem."""
from parts import *
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from itertools import combinations
from collections import defaultdict
def tensor(s):
    g=GProp_GProps()
    BRepGProp.VolumeProperties_s(s.wrapped,g)
    p=g.CentreOfMass();I=g.MatrixOfInertia()
    return g.Mass(),np.array([p.X(),p.Y(),p.Z()]),np.array([[I.Value(i,j) for j in range(1,4)] for i in range(1,4)])
def location(f):
    p,r=f
    return cq.Plane(origin=tuple(p),xDir=tuple(r[:,0]),normal=tuple(r[:,2])).location
def measure():
    table=[]
    (M/'mesh').mkdir(exist_ok=True)
    for k,(b,s,color,rho,grams) in parts.items():
        assert s.isValid() and len(s.Solids())==1,(k,len(s.Solids()),s.isValid())
        V,p,A=tensor(s);assert V>0,k
        mass=grams if grams is not None else V*rho/1000
        table.append(dict(part=k,link=b,color=color,g=mass,mm3=V,density=None if grams else rho,com=p.tolist(),I=(A*mass/V).tolist()))
        s.exportStl(str(M/'mesh'/(k+'.stl')),tolerance=.16,angularTolerance=.18,relative=False)
    (M/'cad_raw.json').write_text(json.dumps(table,indent=1)+'\n')
    with (C/'BOM.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow('part link mass_g volume_mm3 assumed_g_per_cm3 local_x_mm local_y_mm local_z_mm'.split())
        for r in table:w.writerow([r['part'],r['link'],round(r['g'],4),round(r['mm3'],3),r['density'],*np.round(r['com'],4)])
    print('parts',len(parts),'kg',sum(x['g'] for x in table)/1000,flush=True)
def audit(q,pose,export=True):
    f=frames(q);obj={};bounds={};ass=cq.Assembly(name='ZM01_W07_'+pose)
    for k,(b,s,col,*_) in parts.items():
        loc=location(f[b])
        obj[k]=s.moved(loc)
        bb=obj[k].BoundingBox()
        bounds[k]=([bb.xmin,bb.ymin,bb.zmin],[bb.xmax,bb.ymax,bb.zmax])
        if export:ass.add(s,name=k,loc=loc,color=cq.Color(*[v/255 for v in bytes.fromhex(col)]))
    near=[];overlap=[];low,hi=np.array(list(bounds.values())).transpose(1,0,2)
    keys=list(parts)
    for i,j in zip(*np.where(np.triu((np.minimum(hi[:,None],hi[None])-np.maximum(low[:,None],low[None])>=-.001).all(axis=2),1))):
        a,b=keys[i],keys[j]
        dist=obj[a].distance(obj[b])
        if dist>.001:continue
        near.append([a,b])
        if np.min(np.minimum(hi[i],hi[j])-np.maximum(low[i],low[j]))>.001:
            value=obj[a].intersect(obj[b]).Volume()
            if value>.001:overlap.append([a,b,round(value,5)])
    def reach(seed,edges):
        g={seed}
        while True:
            n=len(g)
            for a,b in edges:
                if a in g or b in g:g.update([a,b])
            if len(g)==n:return g
    missing=set(parts)-reach('pelvis',near)
    broken={}
    for name in f:
        group=[a for a in keys if parts[a][0]==name]
        left=set(group)-reach(group[0],[(a,b) for a,b in near if a in group and b in group])
        if left:broken[name]=sorted(left)
    report=dict(pose=pose,span_mm=(hi.max(axis=0)-low.min(axis=0)).tolist(),contacts=near,intersections=overlap,
                disconnected=sorted(missing),broken_links=broken,angles=q.tolist())
    (R/(pose+'.json')).write_text(json.dumps(report,indent=1)+'\n')
    print(pose,report['span_mm'],'clashes',overlap,'missing',sorted(missing),'broken',broken,flush=True)
    if export:ass.export(str(C/('ZM01-'+pose+'.step')))
if __name__=='__main__':
    import sys
    make()
    print('made',len(parts),flush=True)
    if 'sample' in sys.argv:
        a=np.load(R/'walk.npz')['q']
        for i in [0,1]:
            ix=np.argmax(a[:,9+5*i])
            audit(a[ix,7:],'swing_'+'LR'[i],i==0)
    else:
        measure()
        audit(home,'stand')
