"""Project W08 cable paths through measured simulation poses and screen against STEP surfaces."""
import ctypes as ct
from replay12 import ROOT, OUT, REVISED, CASES, write_csv, json, np, sys
import routes
from routes import wiring, projected, J, axes

def transform(q):
    tr={'base':(np.zeros((len(q),3)),np.broadcast_to(np.eye(3),(len(q),3,3)))}
    for i,(key,parent,v,k,_) in enumerate(J):
        p,r=tr[parent]
        x,y,z=axis=axes[k]
        angle=q[:,i,None,None]
        c=np.cos(angle)
        a=np.eye(3)*c+(1-c)*np.outer(axis,axis)+np.sin(angle)*np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
        tr[key]=p+r@v,r@a
    return tr

def load_lib(file):
    lib=ct.CDLL(file)
    p,i=ct.c_void_p,ct.c_int
    lib.create.argtypes=[i,p,p,p]
    lib.create.restype=p
    lib.query.argtypes=[p,i,p,p,p,p]
    lib.query.restype=None
    lib.release.argtypes=[p]
    lib.release.restype=None
    return lib

def build(lib):
    parts=json.loads((ROOT/'model/parts.json').read_text())
    mesh=dict(np.load(ROOT/'results/surfaces.npz'))
    if REVISED:mesh.update(dict(np.load(ROOT/'results/revised/surfaces.npz')))
    keys=[r['part'] for r in parts]
    assert len(keys)==481 and set(mesh)==set(keys)
    trees={}
    for link in dict.fromkeys(r['link'] for r in parts):
        ks=[i for i,r in enumerate(parts) if r['link']==link]
        tri=np.ascontiguousarray(np.concatenate([mesh[keys[i]] for i in ks]),dtype='d')
        ids=np.repeat(np.array(ks,'i'),[len(mesh[keys[i]]) for i in ks])
        term=np.array(['plug' in k or 'camera' in k or k in ('battery','computer') for k in keys],'i')[ids]
        trees[link]=lib.create(len(ids),tri.ctypes.data,ids.ctypes.data,term.ctypes.data)
    return trees,keys

def guided():
    proposal=wiring()
    for side in 'LR':
        for suffix,k in [('_ankle',0),('_hip_axes',-1)]:
            name=side+suffix
            dia,path=proposal[name]
            link,(x,y,z)=path[k]
            points=list(path)
            points.insert(1 if k==0 else len(path)-1,(link,(x,y-4,z)))
            proposal[name]=(dia,tuple(points))
    return proposal

def inspect(name,lib,trees,keys,guide=False):
    data=np.load(OUT/(name+'.npz'))
    q=data['q'][:,7:]
    ms=data['ms']
    tr=transform(q)
    if guide:routes.wiring=guided
    try:paths=projected('travel',q)
    finally:routes.wiring=wiring
    budget=json.loads((ROOT/'model/wire_estimate.json').read_text())
    ans=[]
    for branch,pts in paths.items():
        if guide and not branch.endswith(('_ankle','_hip_axes')):continue
        radius=wiring()[branch][0]/2
        length=np.linalg.norm(np.diff(pts,axis=1),axis=2).sum(axis=1)
        shape=(len(q),pts.shape[1]-1)
        best=np.full(shape,radius+2.)
        ids=np.full(shape,-1,'i')
        flags=np.zeros((*shape,2))
        flags[:,0,0]=flags[:,-1,1]=radius+.55
        for link,(p,r) in tr.items():
            loc=(pts-p[:,None,:])@r
            # Rigidly attached segments have identical local coordinates at every sample.
            # Scan those once. Bound floating-point differences at 1e-9 mm.
            stable=np.max(abs(loc-loc[:1]),axis=(0,2))<1.e-9
            rigid=stable[:-1]&stable[1:]
            if rigid.any():
                a=np.ascontiguousarray(np.stack((loc[0,:-1],loc[0,1:]),axis=1),dtype='d')
                b=np.full(len(rigid),radius+2.)
                idx=np.full(len(rigid),-1,'i')
                lib.query(trees[link],len(rigid),a.ctypes.data,flags.ctypes.data,b.ctypes.data,idx.ctypes.data)
                use=rigid&(b<best)
                ids[:]=np.where(use,idx,ids)
                best[:]=np.where(use,b,best)
                if rigid.all():continue
            lines=np.ascontiguousarray(np.stack((loc[:,:-1],loc[:,1:]),axis=2),dtype='d')
            if rigid.any():lines[:,rigid]=1.e6
            lib.query(trees[link],best.size,lines.ctypes.data,flags.ctypes.data,best.ctypes.data,ids.ctypes.data)
        i,j=np.unravel_index(best.argmin(),shape)
        gap=best[i,j]-radius
        allowance=budget[branch]['mm']
        required=int(5*np.ceil((length.max()*1.12+12)/5))
        ans.append(dict(case=name,branch=branch,poses=len(ms),min_mm=length.min(),max_mm=length.max(),
            budget_mm=allowance,required_mm=required,remaining_mm=allowance-length.max(),
            gap_mm=gap if ids[i,j]>=0 else '>=2',part=keys[ids[i,j]] if ids[i,j]>=0 else '',
            segment=j,ms=ms[i],overlap_poses=int((best.min(1)<radius-1e-6).sum())))
    print(name,len(ms),[(r['branch'],r['gap_mm']) for r in ans if r['overlap_poses'] or r['budget_mm']<r['required_mm']],flush=True)
    return ans

if __name__=='__main__':
    lib=load_lib(sys.argv[1])
    trees,keys=build(lib)
    try:write_csv('harness.csv',[row for name in CASES for row in inspect(name,lib,trees,keys)])
    finally:
        for t in trees.values():lib.release(t)
