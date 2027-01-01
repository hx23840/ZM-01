from capture import *
def trace(i,k,n):
 if (i,k) in sources:
  p=sources[i,k];s=read(p)
  assert all(x.get('case',n)==n and x.get('axis',names[i])==names[i] for x in s)
  t,v,u,g=np.array([[r['tick_ms'],r['speed_rad_s'],r['output_Nm'],r.get('directional_cap_Nm',r.get('directional_limit_Nm'))] for r in s],float).T
 else:
  p=target(n)
  with np.load(p) as z:
   j=z['joints'].tolist().index(names[i])
   t,v,u,g=z['tick_ms'],z['speed_rad_s'][:,j],z['output_Nm'][:,j],z['cap_Nm'][:,j]
 assert (np.diff(t)==1).all() and np.isfinite([t,v,u,g]).all() and (g>0).all()
 frac=(1-abs(u)/g)*100
 ix={'peak_Nm':abs(u).argmax(),'speed_rad_s':abs(v).argmax(),'reserve_pct':frac.argmin(),'rms_Nm':abs(u).argmax()}[k]
 a=record(n)
 measured={'peak_Nm':abs(u[ix]),'speed_rad_s':abs(v[ix]),'reserve_pct':frac[ix],'rms_Nm':np.sqrt(np.mean(u*u))}[k]
 if k=='rms_Nm':assert t[0]==1 and t[-1]==a['time_ms']
 if k=='peak_Nm':assert t[ix]==a['peak_ms'][i]
 assert abs(measured-float(ax[i][k]))<dict(peak_Nm=5.01e-7,rms_Nm=5.01e-7,speed_rad_s=5.01e-6,reserve_pct=1.e-6)[k],(n,k,measured,ax[i][k])
 return dict(joint=names[i],metric=k,case=n,reference=ax[i][k],recomputed=measured,source=rel(p),sample_ms=1,first_ms=int(t[0]),last_ms=int(t[-1]),run_ms=a['time_ms'],cursor='peak in RMS run' if k=='rms_Nm' else 'extremum',tick_ms=int(t[ix]),speed_rad_s=v[ix],torque_Nm=u[ix],power_W=v[ix]*u[ix],directional_limit_Nm=g[ix],reserve_at_tick_pct=frac[ix],run_axis_limit_ms=a['axis_limit_ms'][i],trace_limit_ms=int(np.count_nonzero(frac<1e-7)))
def run():
 allcases=[];seen=set()
 for src,count in [('comparison',100),('retest',8),('holdout',16),('loss',10)]:
  r=read(R/(src+'.csv'));assert len(r)==count
  for row in r:
   cut=float(row.get('cut_pct',0))/100
   n=row['case'];key=n+('_'+str(cut) if cut else '')
   a=record(key);assert a['settings']['name']==n and a['w13_derating']['loss']==cut
   assert (row['passed']=='True')==a['pass']
   assert key not in seen;seen.add(key)
   for i,j in enumerate(names):
    kw={k:a[f][i] for k,f in fields.items()}
    assert all(math.isfinite(float(x)) for x in kw.values())
    allcases.append(dict(series=src,case=key,joint=j,cut_pct=cut*100,walk=a['pass'],**kw,axis_limit_ms=a['axis_limit_ms'][i],run_ms=a['time_ms'],peak_ms=a['peak_ms'][i]))
 primary=[r for r in allcases if r['series']!='loss'];loss=[r for r in allcases if r['series']=='loss']
 assert len(primary)==1240 and len(loss)==100 and all(r['walk'] for r in primary) and sum(not r['walk'] for r in loss)==10
 write('leg-runs.csv',primary);write('derating.csv',loss)
 results=[];events=[]
 for i,j in enumerate(names):
  a=dict(joint=j,model=C)
  for k in fields:
   fn=min if k=='reserve_pct' else max
   val,n=fn((r[k],r['case']) for r in primary if r['joint']==j)
   assert val==float(ax[i][k]) and n==ax[i][k+'_case']
   a[k]=val;a[k+'_case']=n
   events.append(trace(i,k,n))
  a.update(peak_lower_screen_Nm=a['peak_Nm']/.95,sustained_lower_strict_Nm=a['rms_Nm'],hardware='MISSING')
  results.append(a)
 write('leg-demand.csv',results);write('events.csv',events)
 print('1240 main + 100 derated rows, 40 synchronized events verified')
if __name__=='__main__':run()
