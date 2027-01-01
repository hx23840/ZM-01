"""Full Day 6D replay. No input overrides outside the gait class."""
from pilot6d import *
from pilot6c import events,early,right,left,other,a0,a2,B,keys,pairs,math
Y=OUT6
import os,hashlib
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def version():
 return {'prior_'+p:sha(C/p) for p in ('policy.json','feedback6c.py')} | {k:sha(Y/k) for k in ('feedback6d.py','policy.json','simulate6d.py')}
def simulate(n):
 params=g.js(Y/'policy.json')
 rows=[]
 class Record(policy(**params)):
  def update(self,load,gyro):
   before=self.ms
   q=super().update(load,gyro)
   rows.append([before,*self.diag,self.roll,*load[:2],*gyro[:2],*q[:10],self.cross,self.side,self.start14 is not None,self.drift,*self.change6d])
   return q
 run.Slew=Record
 r,z=run.replay(n,g.js(W/'release.json'),True)
 old=g.js(C/'full'/(n+'.json'))
 assert r['settings']==old['settings'] and r['kg']==old['kg']
 assert r['w13_derating']==old['w13_derating']
 assert np.array_equal(z['tick'],np.arange(1,r['time_ms']+1))
 a=np.array(rows)
 assert np.array_equal(a[:,0],np.arange(0,r['time_ms'],5))
 gap=clearance(z['q'][:,7:]);i,j=np.unravel_index(gap.argmin(),gap.shape)
 frac=100*(1-np.abs(z['torque'])/z['limit'])
 assert np.allclose(frac.min(0),r['margin_pct'],rtol=0,atol=1.e-9)
 r.update(case=n,controller=params,revision=version(),gap_mm=float(gap.min()),at_ms=int(z['tick'][i]),parts=[keys[k] for k in pairs[j]],events=events(z),min_ms=[int(z['tick'][k]) for k in frac.argmin(0)],bias_ticks=int(np.count_nonzero(a[:,3])),early_ticks=int(sum(a[:,21])),knee_ticks=int(np.count_nonzero(a[:,24])),ankle_ticks=int(np.count_nonzero(a[:,26])))
 out=Y/'full'
 np.save(Path(os.environ['T'])/('case-'+n+'.npy'),np.stack([z['q'][:,7:17],z['speed'][:,:10],z['torque'][:,:10],z['limit'][:,:10]],axis=2))
 mask=np.abs(z['tick']-z['tick'][i])<=90
 for k in range(15):
  mask|=z["tick"]==r["min_ms"][k]
 for k in (7,8):
  mask|=abs(z["tick"]-old["min_ms"][k])<=120
 for k in {0,5,7,8,int(np.argmin(r["margin_pct"]))}:
  mask|=abs(z['tick']-r['min_ms'][k])<=120
 if 'start_ms' in r:
  mask|=(z['tick']>=r['start_ms']-200)&(z['tick']<=r['start_ms']+1500)
 else:
  mask|=z['tick']%20==0
 # Absolute base position and sensor/target history sampled on the same simulation clock.
 np.savez_compressed(out/(n+'.npz'),feedback=a,gap=gap.min(axis=1)[mask],base_xy=z['q'][4::5,:2],**{k:v[mask] for k,v in z.items()})
 save(out/(n+'.json'),r)
 print(n,r['pass'],r['valid'],round(r['gap_mm'],4),r['limit_ms'],round(min(r['margin_pct']),4),round(r['margin_pct'][5],4),r['bias_ticks'],r['early_ticks'],flush=True)
def main():
 names=cases()
 first=tests+[early,right,left,other,'stress_390_2_L_289','stress_150_3_R_607','stress_150_2_L_83',a0,a2]
 rest=sorted([n for n in names if n not in first],key=lambda n:-g.record(n)['time_ms'])
 assert len(set(first+rest))==len(first+rest)==124
 with ProcessPoolExecutor(5) as pool:list(pool.map(simulate,first+rest))
if __name__=='__main__':main()
