from pilot import *
def one(d):
 run.Slew=stance(d,d)
 n='saw_95_40'
 r,z=run.replay(n,g.js(W/'release.json'),True)
 a=clearance(z['q'][:,7:]);r.update(each_mm=d,gap_mm=float(a.min()),at_ms=int(z['tick'][a.min(1).argmin()]))
 save(X/'pilot'/('heading_'+str(d)+'.json'),r)
 print(d,r['pass'],r['peak_yaw_deg'],r['gap_mm'],r['slip_mm'],flush=True)
 return r['pass'] and r['gap_mm']>=3
if __name__=='__main__':
 with ProcessPoolExecutor(2) as ex:ok=list(ex.map(one,[1.5,1.625]))
 if not any(ok):one(2.)
