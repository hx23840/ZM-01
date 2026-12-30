from robot import *
def run(c):
 s=Robot(c)
 results=[]
 feedback=s.feedback
 def log():
  a,b=feedback()
  if s.gait.phase=='Settle':
   results.append((s.tick,len(s.steps),float(a[0]),float(a[1]),float(s.gait.rate[0]),s.slip))
  return a,b
 s.feedback=log
 r=trial(c,s)
 rows=[]
 for step in range(1,len(s.steps)+1):
  z=np.array([line for line in results if line[1]==step])
  if not len(z):continue
  rows.append(dict(step=step,ms=len(z)*5,min_L=round(min(z[:,2]),3),min_R=round(min(z[:,3]),3),unloaded_ms=int(5*np.sum(z[:,2:4].min(1)<=1)),max_roll_rate=round(max(abs(z[:,4])),4),last_min_N=round(min(z[-1,2:4]),4),last_abs_rate=round(abs(z[-1,4]),5)))
 r['settles']=rows
 r['max_slip_mm']=max((i['slip_mm'] for i in r['steps']),default=0)
 if c.get('mode')=='ridge':
  d,m=s.data,s.model
  r['past_mm']=round(1000*float(min(d.geom_xpos[i,0]-abs(d.geom_xmat[i,:3])@m.geom_size[i] for i in s.soles))-max(c.get('centers') or [c['ridge_x']])-c.get('width',10)/2,3)
 r['accepted']=bool(r['clean'] and (c.get('mode')!='ridge' or (r['ridge_contact'] and r['past_mm']>0)))
 (R/(c['name']+'.json')).write_text(json.dumps(r,indent=1))
 print(c['name'],r['valid'],r['accepted'],r['peak_Nm'],r['fault'],r['tilt_deg'],r['max_slip_mm'],r['x_mm'],r.get('past_mm'),flush=True)
 return r
def profile(x):
 return dict(name='ridge_'+str(x),gait=[900,780,36,32,14],arm=8,roll_damping=.05,bouts=[10],mode='ridge',ridge_x=x)
if __name__=='__main__':
 with ProcessPoolExecutor(4) as pool:list(pool.map(run,[profile(x) for x in [105,145,135,125,115,155,165]]))
