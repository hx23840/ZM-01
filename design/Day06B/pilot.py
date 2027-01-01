from gait import *
import physics,robot,terrain
import xml.etree.ElementTree as ET
def stance(d,compensation=0):
 class Stance(Slew):
  def __init__(self,*a,**kw):
   super().__init__(*a,**kw)
   self.sway+=compensation*.001
   prev=self.inverse
   def offset(x,y,z):
    return prev(x,y+(1-2*self.i)*.001*d,z)
   self.inverse=offset
 return Stance
original=physics.config
def narrow(width):
 def config(*a,**kw):
  original_matrix=physics.matrix
  def scale(parts):
   for p in parts:
    if p['part'] in keys:
     w=dict(sole=56,footbed=56,toe=55,heel=50)[p['part'][2:]]
     k=min(1,width/w)
     S=np.diag([1,k,1]);I=np.array(p['I'])
     Q=k*S@(.5*np.trace(I)*np.eye(3)-I)@S
     p.update(g=p['g']*k,com=S@p['com'],I=np.trace(Q)*np.eye(3)-Q)
   return original_matrix(parts)
  physics.matrix=scale
  try:xml,bodies=original(*a,**kw)
  finally:physics.matrix=original_matrix
  root=ET.fromstring(xml)
  for s in 'LR':
   for tag in ['_sole','_shoe']:
    node=root.find('.//geom[@name="'+s+tag+'"]')
    xyz=node.get('size').split();xyz[1]=str(width/2000);node.set('size',' '.join(xyz))
  return ET.tostring(root,encoding='unicode'),bodies
 robot.config=terrain.config=config
def setup(mode):
 robot.config=terrain.config=original
 if mode=='shoe':narrow(52.5)
 run.Slew=stance(1.75) if mode=='stance' else Slew
def test(pair):
 mode,n=pair;setup(mode)
 r,z=run.replay(n,g.js(W/'release.json'),True)
 b=boxes()
 if mode=='shoe':
  for l,h in b:l[1]=max(l[1],-26.25);h[1]=min(h[1],26.25)
 try:gap=clearance(z['q'][:,7:])
 finally:boxes.cache_clear()
 r.update(mode=mode,gap_mm=float(gap.min()),at_ms=int(z['tick'][gap.min(1).argmin()]))
 save(X/'pilot'/(mode+'_'+n+'.json'),r)
 print(mode,n,r['pass'],r['kg'],round(r['gap_mm'],4),r['limit_ms'],r['peak_yaw_deg'],r['yaw_deg'],min(r['margin_pct']),flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(3) as ex:list(ex.map(test,[(m,n) for n in [run.ROLL,'saw_120_45','saw_130_35','wave_95_40','level'] for m in ('stance','shoe')]))
