from geometry import *
def trees(lib,m,w):
 ts={};keys=list(links);ofs=offsets(w)
 for b in set(links.values()):
  ks=[k for k in keys if links[k]==b]
  tri=np.ascontiguousarray(np.concatenate([m[k]+ofs.get(k,0) for k in ks]),'d')
  ids=np.repeat(np.array([keys.index(k) for k in ks],'i'),[len(m[k]) for k in ks])
  # W12 terminal class trim, including plugs, computer, battery and cameras.
  term=np.array(['plug' in k or 'camera' in k or k in ('battery','computer') for k in keys],'i')[ids]
  ts[b]=lib.create(len(ids),tri.ctypes.data,ids.ctypes.data,term.ctypes.data)
 return ts,keys
def scan(w,m,lib):
 q,tags=poses();tr=transforms(q,w)
 budget=js(M/'model/wire_estimate.json');routes=js(M/'model/routes.json')
 ts,keys=trees(lib,m,w)
 try:
  for name,(dia,path) in routes.items():
   if not name.endswith(('_torso_to_hip','_hip_axes','_thigh','_knee','_ankle')):continue
   pts=np.stack([tr[b][0]+tr[b][1]@z for b,z in path],axis=1)
   length=np.linalg.norm(np.diff(pts,axis=1),axis=2).sum(1)
   shape=(len(q),len(path)-1)
   best=np.full(shape,2.+dia/2)
   ids=np.full(shape,-1,'i')
   flags=np.zeros((*shape,2));flags[:,0,0]=flags[:,-1,1]=dia/2+.55
   for b in sorted(ts):
    p,r=tr[b];loc=(pts-p[:,None,:])@r
    rigid=np.max(abs(loc-loc[:1]),axis=(0,2))<1.e-9
    rigid=rigid[:-1]&rigid[1:]
    lines=np.ascontiguousarray(np.stack((loc[:,:-1],loc[:,1:]),axis=2),'d')
    if rigid.any():
     b1=best[0].copy();id1=ids[0].copy()
     # Other links may be closer on sample zero. Query each fixed segment independently.
     b1.fill(2.+dia/2);id1.fill(-1)
     lib.query(ts[b],len(rigid),lines.ctypes.data,flags.ctypes.data,b1.ctypes.data,id1.ctypes.data)
     take=(b1<best)&rigid
     best=np.where(take,b1,best);ids=np.where(take,id1,ids)
     if rigid.all():continue
     lines[:,rigid]=1.e6
    lib.query(ts[b],best.size,lines.ctypes.data,flags.ctypes.data,best.ctypes.data,ids.ctypes.data)
   for section,start,stop in [('T02',0,8660),('zero',8660,8661),('home',8661,8662),('sweep',8662,len(tags))]:
    v=best[start:stop]-dia/2;i,j=np.unravel_index(v.argmin(),v.shape);idx=ids[i+start,j]
    clash=np.flatnonzero(v.min(1)<-1e-6);lmax=length[start:stop].max()
    required=5*math.ceil((1.12*lmax+12)/5)
    yield dict(width_mm=w,section=section,branch=name,OD_mm=dia,samples=len(v),segment0=j,part=keys[idx] if idx>=0 else 'NONE_WITHIN_2MM',gap_mm=round(v.min(),6),censored=idx<0,worst=tags[start+i],first_overlap=tags[start+clash[0]] if clash.size else '',overlaps=len(clash),max_path_mm=round(lmax,5),at_length=tags[start+length[start:stop].argmax()],budget_mm=budget[name]['mm'],study_mm=required,residual_mm=budget[name]['mm']-required)
   print(w,name,flush=True)
 finally:
  for t in ts.values():lib.release(t)
if __name__=='__main__':
 lib=library();m=mesh()
 write('wires.csv',[v for w in (66,80) for v in scan(w,m,lib)])
