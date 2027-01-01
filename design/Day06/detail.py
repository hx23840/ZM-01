from geometry import *
def tree(m,lib,keys):
 faces=np.ascontiguousarray(np.concatenate([m[k] for k in keys]),'d')
 ids=np.repeat(np.arange(len(keys),dtype='i'),[len(m[k]) for k in keys])
 return lib.create(len(ids),faces.ctypes.data,ids.ctypes.data,np.zeros(len(ids),'i').ctypes.data)
def query(lib,t,segments,cut):
 lines=np.ascontiguousarray(segments,'d');count=len(lines)
 ids=np.full(count,-1,'i');best=np.full(count,float(cut));ends=np.zeros((count,2),'d')
 lib.query(t,count,lines.ctypes.data,ends.ctypes.data,best.ctypes.data,ids.ctypes.data)
 return best,ids
def placed(m,w,tr,i):
 off=offsets(w)
 def place(k):
  p,r=tr[links[k]]
  return m[k]@r[i].T+p[i]+off.get(k,0)
 return {k:place(k) for k in m}
def probe(w,m,tr,lib):
 for i,label in [(8660,'zero'),(8661,'home')]:
  u=placed(m,w,tr,i)
  probes=[]
  for row in read(D/'interfaces.csv'):
   k=row['cad_id'];s=row['tool_direction'];dim='XYZ'.index(s[1])
   probes.append((k,dim,1 if s[0]=='+' else -1,1.5,60.,'driver'))
  for j in names:
   ix=names.index(j)%5
   for v in 'ab':
    probes.append((j[0]+'_M'+str(ix+1)+'_plug_'+v,0 if ix in [0,4] else 1,-1,2.9,7.,'plug'))
  # Remove just the probed part. Batch by parity to avoid rebuilding and query each other probe separately.
  allids=[r[0] for r in probes]
  keys=[k for k in u if k not in allids]
  t=tree(u,lib,keys);lines=[]
  for k,axis,sign,r,h,kind in probes:
   b=m[k];center=(b.min((0,1))+b.max((0,1)))/2
   center[axis]=(b.max if sign>0 else b.min)((0,1))[axis]
   p,rot=tr[links[k]]
   src=rot[i]@center+p[i]+offsets(w).get(k,0)
   vec=rot[i,:,axis]*sign
   lines.append([src+vec*r,src+vec*(h-r)])
  a,idx=query(lib,t,lines,12);lib.release(t)
  obs=[keys[j] if j>=0 else '' for j in idx]
  for j,key in enumerate(allids):
   t=tree(u,lib,[key]);b,_=query(lib,t,lines,12);lib.release(t)
   b[j]=12
   for z in np.where(b<a)[0]:a[z]=b[z];obs[z]=key
  for n,(k,axis,sign,r,h,kind) in enumerate(probes):
   yield dict(width_mm=w,pose=label,part=k,kind=kind,axis_local=('+' if sign>0 else '-')+'XYZ'[axis],probe_diameter_mm=2*r,depth_mm=h,gap_mm=round(a[n]-r,5),nearest=obs[n],censored=a[n]>=12,screen='CHECK_SEQUENCE' if a[n]<=r+.00001 else 'CENTRE_PATH_ONLY')
def distance(lib,u,a,b,cut):
 # All edges versus opposing triangles in both directions.
 best=cut;pair=['','']
 for src,dst in [(a,b),(b,a)]:
  t=tree(u,lib,dst)
  for k in src:
   tri=u[k]
   lines=np.stack([tri,np.roll(tri,1,axis=1)],axis=2).reshape(-1,2,3)
   v,ix=query(lib,t,lines,best);j=v.argmin()
   if v[j]<best:
    best=v[j];pair=[k,dst[ix[j]]] if src is a else [dst[ix[j]],k]
   if best<1e-8:break
  lib.release(t)
  if best<1e-8:break
 return pair,best
def spots(w,m,tr,lib,tags):
 def find(*prefix):return [k for k in m if k.startswith(prefix)]
 for tag,typ,a,b,cut in [
 ('t31130','foot-foot',['L_sole','L_footbed','L_toe','L_heel'],['R_sole','R_footbed','R_toe','R_heel'],18),
 ('t34885','arm-thigh',find('L_fore_sleeve','L_palm','L_wrist','L_finger','L_tip'),find('L_thigh_cover','L_thigh_cradle'),30),
 ('t40225','arm-thigh',find('R_fore_sleeve','R_palm','R_wrist','R_finger','R_tip'),find('R_thigh_cover','R_thigh_cradle'),30),
 ('L_hip_roll@-18','limit calf',find('L_calf_cover'),find('R_calf_cover'),5),
 ('L_knee@90','knee sweep',find('L_thigh_cover'),find('L_calf_cover'),32),
 ('L_ankle_pitch@-38','ankle sweep',find('L_calf_cover'),['L_toe','L_heel','L_footbed'],44),
 ('L_ankle_pitch@28','ankle sweep',find('L_calf_cover'),['L_toe','L_heel','L_footbed'],44),
 ('L_ankle_roll@15','ankle sweep',find('L_calf_cover'),['L_toe','L_heel','L_footbed'],44),
 ('home','moving fork vs shell',find('L_hip_fork_a','L_hip_fork_b'),['hip_shroud_a','hip_shroud_b'],5)]:
  u=placed(m,w,tr,tags.index(tag))
  pair,v=distance(lib,u,a,b,cut)
  yield dict(width_mm=w,pose=tag,check=typ,part_a=pair[0],part_b=pair[1],surface_mm=round(v,6),type='AT_LEAST' if v>=cut else 'SURFACE_INTERSECTION_OR_TOUCH' if v<1e-7 else 'SAMPLED',group_a=' '.join(a),group_b=' '.join(b))
if __name__=='__main__':
 m=mesh();lib=library();q,tags=poses()
 a=[];b=[]
 for w in (66,80):
  tr=transforms(q,w)
  a+=list(probe(w,m,tr,lib));print(w,'access',len(a),flush=True)
  for r in spots(w,m,tr,lib,tags):
   b.append(r);print(w,r['pose'],r['surface_mm'],flush=True)
 write('access.csv',a);write('mesh-check.csv',b)
