"""Keep Day 6B inputs intact. Rebuild signed cells and extract same-tick demand."""
from audit6c import *
import compare
def build():
 data={n:g.js(Y/'full'/(n+'.json')) for n in cases()}
 compare.demands('full',data)
 old={(e['joint'],e['metric']):e for e in read(B/'midpoint-profiles.csv')}
 rows=[];seen={}
 for j,row in enumerate(read(Y/'full-events.csv'),1):
  n=row['case'];k=AXES.index(row['joint']);m=row['metric'];i=int(row['tick_ms'])-1
  a=np.load(Path(os.environ['T'])/('case-'+n+'.npy'),mmap_mode='r')[:,k,:]
  assert a.shape==(data[n]['time_ms'],4) and np.isfinite(a).all()
  assert np.all(a[i,1:]==[float(row[c]) for c in ('speed_rad_s','shaft_Nm','cap_Nm')])
  v={'peak_Nm':np.max(abs(a[:,2])),'speed_rad_s':np.max(abs(a[:,1])),'rms_Nm':np.sqrt(np.mean(a[:,2]**2)),'reserve_pct':100*(1-np.max(abs(a[:,2])/a[:,3]))}[m]
  assert abs(v-float(row['value']))<.0000051
  start=0 if m=='rms_Nm' else min(max(i-200,0),len(a)-1701)
  end=len(a) if m=='rms_Nm' else start+1701
  key=(k,n,i,start,end)
  if key not in seen:
   p='profiles/d6c-%02d.csv'%j;t=np.arange(start+1,end+1)
   np.savetxt(Y/p,np.column_stack((t,t-i-1,a[start:end])),delimiter=',',fmt=['%d','%d']+['%.12g']*4,header='tick_ms,from_cursor_ms,joint_rad,speed_rad_s,output_Nm,directional_cap_Nm',comments='')
   seen[key]=p
  p=seen[key];b=old[(row['joint'],m)]
  rows.append(dict(event=j,model='ST-3250-C001',joint=row['joint'],metric=m,case=n,recomputed=v,prior=float(b['recomputed']),delta=v-float(b['recomputed']),tick_ms=i+1,speed_rad_s=a[i,1],torque_Nm=a[i,2],reserve_at_tick_pct=(1-abs(a[i,2])/a[i,3])*100,start_ms=start+1,end_ms=end,samples=end-start,reference=p,sha256=sha(Y/p),source='full/'+n+'.json'))
 write('profiles.csv',rows)
 # Retain conservative Day 6B limits even when this controller needs less.
 def key(r):return r['joint'],int(r['bin_id']),r['speed_sign'],r['torque_sign']
 prev={key(r):r for r in read(B/'coverage.csv')}
 curr={(r['joint'],int(r['from_rad_s'])+1,r['v_sign'],r['Nm_sign']):r for r in read(Y/'full-cells.csv')}
 values={(r['joint'],r['metric']):r['recomputed'] for r in rows}
 union=[]
 for index,b in enumerate(dict.fromkeys([*prev,*curr]),1):
  j,i,s,t=b;o=prev.get(b,{});c=curr.get(b,{})
  lo=float(o.get('through_rad_s',0));hi=float(c.get('to_rad_s',0))
  P0=float(o.get('peak_lower_min_Nm',0));R0=float(o.get('rms_lower_gt_Nm',0))
  pk=values[j,'peak_Nm']/.95;rs=values[j,'rms_Nm']
  union.append(dict(cell=index,joint=j,model='ST-3250-C001',bin_id=i,from_rad_s=i-1,through_rad_s=max(lo,math.ceil(hi*1e5)/1e5),speed_sign=s,torque_sign=t,mode='drive' if s==t else 'brake',samples_D6C=c.get('samples',0),peak_lower_min_Nm=max(P0,pk),rms_lower_gt_Nm=max(R0,rs),expanded=hi>lo or pk>P0 or rs>R0))
 write('coverage.csv',union)
 print(len(rows),'extremes',len(seen),'traces',len(union),'signed cells',sum(x['expanded'] for x in union),'extended')
if __name__=='__main__':build()
