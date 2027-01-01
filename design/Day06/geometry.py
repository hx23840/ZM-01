from mapping import *
import ctypes as ct,itertools
import xml.etree.ElementTree as ET
sys.path.insert(0,str(E/'W08'))
from skeleton import J,axes,home
assert [j[0] for j in J[:10]]==names
def poses():
 q=np.load(H/'pose.npz')['q'][:,7:]
 assert q.shape==(8660,15)
 p=[np.zeros(15),home];tags=['zero','home']
 for i,(key,_,_,_,(lo,hi)) in enumerate(J):
  for a in range(lo,hi+1):
   x=home.copy();x[i]=math.radians(a);p.append(x);tags.append(key+'@'+str(a))
 return np.concatenate([q,p]),['t'+str(k*5) for k in range(1,8661)]+tags
def transforms(q,w):
 tr={'base':(np.zeros((len(q),3)),np.broadcast_to(np.eye(3),(len(q),3,3)))}
 for i,(key,parent,v,k,_) in enumerate(J):
  p,r=tr[parent];v=np.array(v,float)
  if key.endswith('hip_roll'):v[1]*=w/66
  x,y,z=u=axes[k];angle=q[:,i,None,None]
  c=np.cos(angle)
  mat=np.eye(3)*c+(1-c)*np.outer(u,u)+np.sin(angle)*np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
  tr[key]=p+r@v,r@mat
 return tr
def library():
 lib=ct.CDLL(os.environ['D6LIB'])
 p,i=ct.c_void_p,ct.c_int
 lib.create.argtypes=[i,p,p,p];lib.create.restype=p
 lib.query.argtypes=[p,i,p,p,p,p];lib.query.restype=None
 lib.release.argtypes=[p];lib.release.restype=None
 lib.clearance.argtypes=[i,i,i,p,p,p];lib.clearance.restype=None
 return lib
def boxmodel():
 out=[]
 for b in ET.parse(M/'model/flat.xml').findall('.//body'):
  for g in b.findall('geom'):
   assert g.get('type')=='box' and not g.get('quat')
   out.append((g.get('name'),b.get('name'),*[np.fromstring(g.get(k),sep=' ')*1000 for k in ('pos','size')]))
 return out
def scan(w,q,tags):
 boxes=boxmodel()
 tr=transforms(q,w);lib=library()
 pairs=[];excluded=[]
 parents={k:p for k,p,*_ in J}
 for i,j in itertools.combinations(range(len(boxes)),2):
  a,b=boxes[i][1],boxes[j][1]
  reason='same rigid body' if a==b else 'parent joint envelope' if parents.get(a)==b or parents.get(b)==a else ''
  if reason:excluded.append(dict(first=boxes[i][0],second=boxes[j][0],reason=reason))
  else:pairs.append((i,j))
 if w==66:write('excluded.csv',excluded)
 b=np.empty((len(q),len(boxes),15))
 for j,(_,link,ctr,half) in enumerate(boxes):
  p,r=tr[link];b[:,j,:3]=p+r@ctr;b[:,j,3:12]=r.transpose(0,2,1).reshape(-1,9);b[:,j,12:]=half
 ix=np.array(pairs,'i');out=np.empty((len(q),len(ix)))
 lib.clearance(len(q),len(boxes),len(ix),b.ctypes.data,ix.ctypes.data,out.ctypes.data)
 assert np.isfinite(out).all()
 for section,lo,hi in [('T02',0,8660),('zero',8660,8661),('home',8661,8662),('sweep',8662,len(q))]:
  z=out[lo:hi]
  for c,(i,j) in enumerate(pairs):
   a=boxes[i];bb=boxes[j];v=z[:,c];k=lo+v.argmin();hits=np.flatnonzero(v<-1e-7)
   yield dict(width_mm=w,section=section,part_a=a[0],link_a=a[1],part_b=bb[0],link_b=bb[1],samples=len(v),sat_gap_mm=round(float(v.min()),7),worst=tags[k],first_overlap=tags[lo+hits[0]] if hits.size else '',overlaps=len(hits),bound='nominal OBB only',physical='UNKNOWN')
def attachment():
 m=mesh()
 for w in (66,80):
  ofs=offsets(w)
  keys=[k for k in ofs if '_bolt' in k]
  assert len(keys)==8
  for k in sorted(keys):
   center=(m[k].min((0,1))+m[k].max((0,1)))/2
   x,y,z=center+ofs[k]
   # W08.parts sets x = +/-25.5. A 105-sided polygon biases the midpoint of mesh bounds.
   x=math.copysign(25.5,x)
   assert abs(abs(center[0])-25.5)<.001
   for solid,radius in [('pelvis',1.45),(k,1.25)]:
    pts=m[solid].reshape(-1,3)[:,:2]
    assert (abs(np.linalg.norm(pts-[x,center[1]],axis=1)-radius)<.00001).sum()>=105
   delta=min(math.hypot(x-x0,y-y0) for x0 in (-25.5,25.5) for y0 in (-38.5,-27.5,27.5,38.5))
   yield dict(width_mm=w,bolt=k,x_mm=x,y_mm=y,original_y_mm=center[1],offset_to_nearest_hole_mm=delta,radial_fit_mm=round(1.45-1.25-delta,4),head_fit_mm=round(2.75-2.45-delta,4),decision='RELOCATE' if delta>.2 else 'NOMINAL')
if __name__=='__main__':
 q,tags=poses()
 write('pelvis.csv',attachment())
 write('poses.csv',[dict(pose=t,**{j[0]:float(v) for j,v in zip(J,row)}) for t,row in zip(tags,q)])
 rows=[r for w in [66,80] for r in scan(w,q,tags)]
 write('clearance.csv',rows)
 for w in (66,80):
  for s in ['T02','zero','home','sweep']:
   a=[r for r in rows if r['section']==s and r['width_mm']==w]
   print(w,s,len(a),sum(r['overlaps']>0 for r in a),[(r['part_a'],r['part_b'],r['sat_gap_mm'],r['worst']) for r in sorted(a,key=lambda r:r['sat_gap_mm'])[:3]])
