from geometry import *
def sampling():
 q,tags=poses();q=q[:8660];m=mesh();out=[]
 for w in (66,80):
  tr=transforms(q,w)
  for key,(p,r) in tr.items():
   # Upper bound on displacement between two sampled poses, via local radius.
   radius=max(np.linalg.norm(m[k].reshape(-1,3)+offsets(w).get(k,0),axis=1).max() for k in m if links[k]==key)
   step=np.linalg.norm(np.diff(p,axis=0),axis=1)+radius*np.linalg.norm(np.diff(r,axis=0),axis=(1,2))/np.sqrt(2)
   out.append(dict(width_mm=w,link=key,radius_mm=radius,max_endpoint_bound_mm=step.max(),from_ms=5*(1+step.argmax()),to_ms=5*(2+step.argmax())))
 write('sample-motion.csv',out)
 out=[]
 for k in offsets(66):
  if '_bolt' not in k:continue
  ctr=(m[k].min((0,1))+m[k].max((0,1)))/2;ctr[0]=math.copysign(25.5,ctr[0])
  for target,radius in [('pelvis',1.45),('pelvis',2.75),(k,1.25),(k,2.45)]:
   v=m[target].astype(float).reshape(-1,3)[:,:2]-ctr[:2]
   v=np.unique(v[abs(np.linalg.norm(v,axis=1)-radius)<1e-5],axis=0)
   ang=np.sort(np.arctan2(v[:,1],v[:,0]));gap=max(np.diff(np.r_[ang,ang[0]+2*math.pi]))
   assert len(ang)>=105
   dr=max(abs(np.linalg.norm(v,axis=1)-radius))
   out.append(dict(bolt=k,target=target,radius_mm=radius,vertices=len(v),max_radial_error_mm=dr,chord_plus_rounding_mm=radius*(1-math.cos(gap/2))+dr))
 write('mesh-error.csv',out)
 print(max(x['chord_plus_rounding_mm'] for x in out))
if __name__=='__main__':sampling()
