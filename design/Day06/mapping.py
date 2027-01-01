from common import *
parts=js(M/'model/parts.json')
links={p['part']:p['link'] for p in parts}
def mesh():
 m=dict(np.load(M/'results/surfaces.npz'));m.update(dict(np.load(M/'results/revised/surfaces.npz')))
 assert len(m)==481 and set(m)==set(links)
 return m
def offsets(w):
 return {k:np.array([0, (1 if k[0]=='L' else -1)*(w-66)/2,0.]) for k,b in links.items() if b=='base' and k[1:].startswith(('_hip_fork','_hub1_','_roll_'))}
def main():
 m=mesh()
 joints={r['joint']:r for r in read(H/'interfaces.csv') if r['model']==C}
 mounts=[r for r in read(B/'model/case_fasteners.csv') if r['model']==C]
 discs=[r for r in read(B/'model/retainers.csv') if r['model']==C]
 aligned={r['screw']:r for r in read(M/'results/revised/mounts.csv')}
 assert set(names)==set(joints) and len(joints)==10
 data=[]
 for i,j in enumerate(names):
  ref=joints[j];side=j[0];motor=side+'_M'+str(i%5+1);tag=side+'_'+['roll','thigh','knee','pitch','foot'][i%5]
  a=[r for r in mounts if r['axis']==j];b=[r for r in discs if r['cad_id'].startswith(tag+'_')]
  assert len(a)==len(b)==2 and set(ref['screws'].split())=={r['cad_id'] for r in a}
  plugs=[motor+'_plug_'+s for s in 'ab'];assert all(t in m for t in plugs)
  for r in a+b:
   k=r['cad_id'];case=r in a;back=r['face']=='rear'
   axis=np.argmax(np.abs(np.fromstring(ref['axis_local'],sep=' ')))
   lo=m[k].min((0,1));hi=m[k].max((0,1));center=(lo+hi)/2
   center[axis]=(lo if back else hi)[axis]
   if case:
    assert r['support']==ref['support'] and float(aligned[k]['axis_error_mm'])<1e-5
   else:
    assert all(z in m for z in r['disc_bolts'].split())
   data.append(dict(joint=j,model=C,revision='W12 CAD / W13 map / A0 ref only',motor=motor,support=ref['support'],parent=ref['parent'],pivot_in_parent_mm=ref['parent_offset_xyz_mm'],axis=ref['axis_local'],range_deg=ref['range_deg'],type='housing' if case else 'retainer',cad_id=k,local_datum=links[k],head_center_xyz_mm=' '.join('%.4f'%x for x in center),tool_direction=('-' if back else '+')+'XYZ'[axis],face=r['face'],thread=r.get('thread',r.get('center_thread')),candidate_length_mm=r.get('candidate_length_mm',r.get('drawing_length_mm')),proxy_length_mm=r.get('proxy_length_mm',r.get('candidate_length_mm')),nominal_grip_mm=r.get('grip_mm',r.get('nominal_grip_mm')),bore_mm='2.7' if case else ('6.05' if back else 'NA'),datum_feature='M2 clearance' if case else ('6 mm rear' if back else '25T output'),nominal_radial_mm='0.35' if case else ('0.025' if back else 'NA'),rim_residue_mm=r.get('nominal_rim_remaining_mm','NA'),disc_bolts=r.get('disc_bolts','NA'),plugs=' '.join(plugs),tolerance_mm='UNKNOWN',inspection='MISSING',source='W13/model/'+('case_fasteners.csv' if case else 'retainers.csv')))
 assert len(data)==len(set(r['cad_id'] for r in data))==40
 assert {r['cad_id'] for r in data}=={r['cad_id'] for r in mounts+discs}
 write('interfaces.csv',data)
 print('mapped',len(joints),len(mounts),len(discs),'moving base attachments',list(offsets(80)))
if __name__=='__main__':main()
