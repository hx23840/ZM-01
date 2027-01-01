from feedback6d import *
from pilot6c import run,g,W,AXES,np,save,clearance,ProcessPoolExecutor,cases
K='force_Swing_2_B';A='saw_120_45'
tests=[K,'force_Swing_3_B',A,'saw_95_40','four']
def trial(task):
 tag,n,ops=task
 ctl=policy(**ops);rows=[]
 class Probe(ctl):
  def update(self,load,gyro):
   t=self.ms
   q=super().update(load,gyro)
   rows.append((t,*self.change6d,*load[:2],*q[:10]))
   return q
 run.Slew=Probe
 r,z=run.replay(n,g.js(W/'release.json'),True)
 o=g.js(C/'full'/(n+'.json'))
 for k in ('settings','kg','w13_derating'):assert r[k]==o[k]
 a=np.array(rows);gap=clearance(z['q'][:,7:]).min(axis=1)
 r.update(controller=ops,gap_mm=float(min(gap)),dk_ticks=int(np.count_nonzero(a[:,2])),da_ticks=int(np.count_nonzero(a[:,4])))
 prefix=OUT6/'pilot'/(tag+'__'+n)
 save(Path(str(prefix)+'.json'),r)
 k=7 if n==K else 2 if n==tests[1] else 8
 mask=(abs(z['tick']-o['min_ms'][k])<=220)|(abs(z['tick']-r['peak_ms'][k])<=220)
 np.savez_compressed(str(prefix)+'.npz',feedback=a,gap=gap[mask],**{k:v[mask] for k,v in z.items()})
 print(tag,n,r['pass'],round(min(r['margin_pct']),5),AXES[int(np.argmin(r['margin_pct']))],round(r['margin_pct'][k],5),round(min(gap),4),r['y_mm'],r['peak_yaw_deg'],r['limit_ms'],r['dk_ticks'],r['da_ticks'],flush=True)
def probes(tasks):
 with ProcessPoolExecutor(5) as ex:list(ex.map(trial,tasks))
if __name__=='__main__':
 probes([('initial',n,dict(knee_mrad=1.5,ankle_mrad=1.5)) for n in tests])
