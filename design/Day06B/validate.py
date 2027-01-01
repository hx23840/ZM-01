from gait import *
from shared import write
import detail,wiring
def check(tag):
 z=np.load(X/f't02_{tag}.npz')
 r=g.js(X/f't02_{tag}.json')
 a=z['values'];t=z['tick'];gap=z['gap'];phase=z['phase'];q=a[:,13:28]
 assert np.array_equal(t,np.arange(1,r['time_ms']+1)) and np.isfinite(a).all()
 assert r['settings']==g.js(H/'T02.json')['settings']
 if tag==0:
  assert np.max(abs(q[4::5]-np.load(H/'pose.npz')['q'][:,7:]))<1e-7
  assert abs(z['gap'][31129]-.9934496)<1e-5
 assert r['pass'] and r['stood'] and not any(r[k] for k in ['invalid','fault','limit_ms','collision']) and r['valid']==6 and r['tilt_deg']<10 and r['stops'][0]['ok']
 assert (z['phase'][:30000]=='Stand').all()
 x=a[4::5];u=x[40:6000];assert min(u[:,1:3].ravel())>1 and max(u[:,12])<5
 drift=max(np.ptp(x[-200:,9:11],axis=0));assert drift<1 and x[-200:,1:3].min()>1
 steps=[]
 for side,indices in itertools.groupby(range(len(x)),lambda i:int(x[i,0])):
  if side<0:continue
  ids=list(indices);start=ids[0]-1;end=ids[-1];assert side==len(steps)%2
  support=1-side
  good=(x[ids,1+support]>5)&(x[ids,1+side]<.5)&(x[ids,3+side]>3)
  air=max([len(list(b))*5 for ok,b in itertools.groupby(good) if ok]+[0])
  slip=max(np.linalg.norm(x[ids,5+2*support:7+2*support]-x[start,5+2*support:7+2*support],axis=1))
  dx=x[end,5+2*side]-x[start,5+2*side]
  assert air>=100 and slip<=3 and dx>10 and x[end,1+side]>1
  ref=r['steps'][len(steps)]
  assert air==ref['air_ms'] and round(slip,3)==ref['slip_mm'] and round(dx,3)==ref['advance_mm']
  steps.append(dict(trial=tag,step=len(steps)+1,side='LR'[side],start_ms=(start+2)*5,end_ms=(end+1)*5,air_ms=air,advance_mm=dx,slip_mm=slip,land_N=x[end,1+side]))
 assert len(steps)==6
 lib=g.library();m=g.mesh();best=30.;count=0
 for i in z['gap'].argsort():
  if z['gap'][i]>best+1e-6:break
  tr=g.transforms(q[i:i+1],66)
  placed={k:m[k]@tr[g.links[k]][1][0].T+tr[g.links[k]][0][0] for k in keys}
  pair,d=detail.distance(lib,placed,keys[:4],keys[4:],best);count+=1
  if d<best:best=d;where=int(t[i]);parts='/'.join(pair)
 assert best>=r['gap_mm']-1e-6
 if tag in ('stance','balanced','candidate','midpoint'):
  write(str(tag)+'-window.csv',[dict(tick_ms=t[i],phase=phase[i],swing=a[i,0],left_N=a[i,1],right_N=a[i,2],left_low_mm=a[i,3],right_low_mm=a[i,4],left_y_mm=a[i,6],right_y_mm=a[i,8],gap_mm=gap[i]) for i in range(29999,len(t))])
 return dict(trial=tag,kg=r['kg'],gap_mm=r['gap_mm'],at_ms=r['at_ms'],mesh_mm=best,mesh_ms=where,parts=parts,queries=count,stance_tilt_deg=max(u[:,12]),stance_min_N=u[:,1:3].min(),air_ms=min(k['air_ms'] for k in steps),slip_mm=r['slip_mm'],tilt_deg=r['tilt_deg'],x_mm=r['x_mm'],drift_mm=drift,limit_ms=r['limit_ms'],T02='PASS',gap_screen='PASS' if r['gap_mm']>=3 else 'HOLD'),steps
def envelope(tag='stance'):
 z=np.load(X/f't02_{tag}.npz');q=z['values'][4::5,13:28]
 # Day 6 groups have fixed index boundaries. Pad only by repeating the last pose.
 if len(q)>8660:raise ValueError('use split scan for extra frames')
 orig,tags=g.poses();tags[:8660]=['t'+str(min(i+1,len(q))*5) for i in range(8660)]
 orig[:len(q)]=q;orig[len(q):8660]=q[-1]
 wiring.poses=lambda:(orig,tags)
 g.write=lambda *a:None
 rows=[dict(r,samples=len(q)) for r in g.scan(66,orig,tags) if r['section']=='T02']
 write(tag+'-whole.csv',rows)
 w=[dict(r,samples=len(q)) for r in wiring.scan(66,g.mesh(),g.library()) if r['section']=='T02']
 write(tag+'-wires.csv',w)
 print(len(rows),sum(r['overlaps'] for r in rows),min(r['sat_gap_mm'] for r in rows),min(r['gap_mm'] for r in w))
if __name__=='__main__':
 data=[check(k) for k in [0,3,5,7,'stance']]
 write('t02.csv',[d for d,_ in data]);write('steps.csv',[x for _,s in data for x in s]);envelope()
