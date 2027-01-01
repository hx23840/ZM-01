from feedback6c import *
sys.path.insert(0,str(B))
from replay import *
a0='trimmed_combined_83_holdout_0';a2=a0[:-1]+'2'
early='new_stress_150_3_R_809';left='stress_390_3_R_401';right='stress_390_2_L_307'
other='test_stress_390_2_L_1367'
def one(job):
 tag,n,opt=job
 ctl=policy(**opt);rows=[]
 class Probe(ctl):
  def update(self,load,gyro):
   q=super().update(load,gyro)
   rows.append([self.ms,*self.diag,self.roll,*load[:2],*gyro[:2],*q[:10]])
   return q
 run.Slew=Probe
 r,z=run.replay(n,g.js(W/'release.json'),True)
 old=g.js(B/'midpoint'/(n+'.json'))
 assert r['settings']==old['settings'] and r['kg']==old['kg']
 if not opt:assert all(r[k]==old[k] for k in r)
 gap=clearance(z['q'][:,7:]).min(axis=1)
 k=5 if n in (right,other) else 0
 dst=Y/'pilot'/(tag+'__'+n)
 r.update(params=opt,gap_mm=float(gap.min()),hip_activations=sum(abs(row[3])>0 for row in rows))
 save(Path(str(dst)+'.json'),r)
 a=np.array(rows)
 t=r.get('start_ms',r['time_ms'])
 ix=((z['tick']>=t-200)&(z['tick']<=t+1500)) if 'start_ms' in r else (z['tick']%20==0)
 np.savez_compressed(str(dst)+'.npz',feedback=a[(a[:,0]>=t-200)&(a[:,0]<=t+1500)] if 'start_ms' in r else a[::4],**{k:v[ix] for k,v in z.items()})
 print(tag,n,r['pass'],r['valid'],min(s['air_ms'] for s in r['steps']),r['y_mm'],r['peak_yaw_deg'],round(min(gap),3),round(min(r['margin_pct']),3),round(r['margin_pct'][k],3),r['hip_activations'],flush=True)
def batch(jobs,count=5):
 with ProcessPoolExecutor(count) as ex:list(ex.map(one,jobs))
if __name__=='__main__':
 batch([('source',right,{}),('lift1',early,dict(lift=.6)),('hip1',right,dict(hip=1.6)),('half',a0,dict(trim=.5)),('half',a2,dict(trim=.5)),('hip1',left,dict(hip=1.6)),('source',early,{}),('hip1',other,dict(hip=1.6))])
