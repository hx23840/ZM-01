"""Extract synchronized candidate extremes before removing scratch arrays."""
from compare import *
from profiles import np
import os
def export(tag='candidate'):
 runs=get(tag);demands(tag,runs)
 rows=[];seen={}
 for j,r in enumerate(read(X/(tag+'-events.csv'))):
  n=r['case'];k=axes.index(r['joint']);i=int(r['tick_ms'])-1
  a=np.load(Path(os.environ['T'])/(('case-' if tag=='candidate' else 'midpoint-')+n+'.npy'),mmap_mode='r')[:,k,:]
  assert a.shape==(runs[n]['time_ms'],4) and np.isfinite(a).all()
  assert all(float(r[f])==a[i,b] for b,f in enumerate(['speed_rad_s','shaft_Nm','cap_Nm'],1))
  m=r['metric']
  val={'peak_Nm':max(abs(a[:,2])),'speed_rad_s':max(abs(a[:,1])),'rms_Nm':np.sqrt(np.mean(a[:,2]**2)),'reserve_pct':100*(1-max(abs(a[:,2])/a[:,3]))}[m]
  assert abs(val-float(r['value']))<.0000051
  low=0 if m=='rms_Nm' else min(max(0,i-200),len(a)-1701)
  high=len(a) if m=='rms_Nm' else low+1701
  key=(n,k,i,low,high)
  if key not in seen:
   path='profiles/'+tag+'-%02d.csv'%(j+1)
   t=np.arange(low+1,high+1)
   np.savetxt(X/path,np.column_stack((t,t-i-1,a[low:high])),delimiter=',',fmt=['%d','%d']+['%.12g']*4,header='tick_ms,from_cursor_ms,joint_rad,speed_rad_s,output_Nm,directional_cap_Nm',comments='')
   seen[key]=path
  path=seen[key]
  rows.append(dict(event=j+1,model='ST-3250-C001',joint=r['joint'],metric=m,case=n,recomputed=val,tick_ms=i+1,speed_rad_s=r['speed_rad_s'],torque_Nm=r['shaft_Nm'],reserve_at_tick_pct=(1-abs(a[i,2])/a[i,3])*100,start_ms=low+1,end_ms=high,samples=high-low,reference=path,sha256=digest(X/path),source=tag+'/'+n+'.json',walk=r['walk']))
 write(tag+'-profiles.csv',rows)
 print('events',len(rows),'reference waves',len(seen))
def union():
 def index(tag):
  return {(r['joint'],int(r['from_rad_s']),r['v_sign'],r['Nm_sign']):r for r in read(X/(tag+'-cells.csv'))}
 a,b,c=index('results0'),index('candidate'),index('midpoint')
 # Keep full numerical precision for continuous values, including baseline.
 rms={}
 for filename in ['profiles.csv','candidate-profiles.csv','midpoint-profiles.csv']:
  for row in read(X/filename):
   j=row['joint']
   if row['metric']=='rms_Nm':rms[j]=max(rms.get(j,0),float(row['recomputed']))
 rows=[]
 for key in dict.fromkeys([*a,*b,*c]):
  j,i,s,t=key
  both=[q[key] for q in (a,b,c) if key in q]
  def most(k):return max(float(e[k]) for e in both)
  rows.append(dict(cell=len(rows)+1,joint=j,model='ST-3250-C001',bin_id=i+1,from_rad_s=i,through_rad_s=math.ceil(most('to_rad_s')*1e5)/1e5,speed_sign=s,torque_sign=t,mode=both[0]['mode'],W15_samples=a.get(key,{}).get('samples',0),midpoint_samples=c.get(key,{}).get('samples',0),candidate_samples=b.get(key,{}).get('samples',0),peak_lower_min_Nm=most('W14_conservative_Nm'),rms_lower_gt_Nm=rms[j]))
 write('coverage.csv',rows)
 sheet=[]
 for r in rows:
  for repeat in range(1,4):
   sheet.append(dict(**r,repeat=repeat,**dict.fromkeys('unit lot environment_id measured_from measured_through peak_Nm peak_U_Nm sustained_Nm sustained_U_Nm calibration raw_file operator result'.split(),'')))
 write('repeat-sheet.csv',sheet)
 print('signed bins',len(rows))
def changes():
 def events(n):
  return {(r['joint'],r['metric']):r for r in read(X/n)}
 a=events('profiles.csv')
 rows=[]
 for tag in ['candidate','midpoint']:
  b=events(tag+'-profiles.csv')
  assert len(a)==len(b)==40 and set(a)==set(b)
  for key,u in a.items():
   v=b[key]
   rows.append(dict(trial=tag,joint=key[0],metric=key[1],W15=float(u['recomputed']),updated=float(v['recomputed']),difference=float(v['recomputed'])-float(u['recomputed']),case=v['case'],walk=v['walk'],cursor_ms=v['tick_ms'],at_rad_s=v['speed_rad_s'],at_Nm=v['torque_Nm'],reference=v['reference']))
 write('changes.csv',rows)
if __name__=='__main__':
 report({t:get(t) for t in ['results0','results','stance','balanced','candidate','midpoint']})
 demands('balanced',get('balanced'));export();export('midpoint');union();changes()
