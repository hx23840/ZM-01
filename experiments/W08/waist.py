"""W08. Recess the foot of each chest boss into the waist spacer. All dimensions mm."""
from design import *
from refine import serial
from store_shapes import restore
cq.Shape._bool_op=serial
restore()
print('Restored W07',len(parts),flush=True)
keys=['chest_frame','pelvis','waist']
for i in (-1,1):
 for j in (-1,1):
    x,y=18*i,10*j
    join('pelvis',pin(x,y,40,2,2.85,2),pin(x,y,48,2,1.45,14))
    join('waist',pin(x,y,60,2,1.45,10))
    patch('chest_frame',shape('chest_frame').cut(pin(x,y,70.4,2,3.61,6)))
    join('chest_frame',pin(x,y,66.2,2,1.25,2.4))
    y=16*j
    patch('pelvis',shape('pelvis').cut(pin(x,y,40,2,2.85,2),pin(x,y,48,2,1.45,14)))
    patch('waist',shape('waist').cut(pin(x,y,60,2,1.45,12),pin(x,y,64,2,4,4)))
    join('chest_frame',pin(x,y,66.25,2,3.6,7.5))
    patch('chest_frame',shape('chest_frame').cut(pin(x,y,65.75,2,1.25,6.5)))
    k=pair(pair('waist_lock',i),j)
    patch(k,bolt(2,41,-1,x,y,28,1.25,2.2,1.6));keys.append(k)
fast=list(csv.DictReader((C/'fasteners.csv').open()))
for row in fast:
    if row['id'] in keys:
        row.update(y=str(16 if float(row['y'])>0 else -16),z='41')
with (C/'fasteners.csv').open('w',newline='') as out:
    w=csv.DictWriter(out,fieldnames=fast[0].keys())
    w.writeheader()
    w.writerows(fast)
print('Built',flush=True)
table=json.loads((M/'W07-parts.json').read_text())
f=frames(origin=(0,0,0))
posed={k:s.moved(location(f[b])) for k,(b,s,*_) in parts.items()}
bounds={k:s.BoundingBox() for k,s in posed.items()}
def hits(s,exclude=()):
 bb=s.BoundingBox()
 for k,other in posed.items():
    if k in exclude:continue
    b=bounds[k]
    if any(getattr(bb,d+'max')<=getattr(b,d+'min')+1e-6 or getattr(b,d+'max')<=getattr(bb,d+'min')+1e-6 for d in 'xyz'):continue
    if s.intersect(other).Volume()>.001:yield k
report={}
a=cq.Assembly(name='ZM01_W08_waist')
for key in keys:
 obj=shape(key)
 assert obj.isValid() and len(obj.Solids())==1,key
 col=list(hits(obj,[key]))
 V,p,T=tensor(obj)
 row=next(r for r in table if r['part']==key)
 old=row['g'];g=old*V/row['mm3']
 row.update(com=p.tolist(),g=g,I=(T*g/V).tolist(),mm3=V)
 report[key]=dict(overlaps=col,mm3=V,g=g,delta_g=g-old)
 if key.startswith('waist_lock'):
    x,y=p[:2]
    report[key]['tool_blockers']=list(hits(pin(x,y,21.9,2,1.9,35),[key]))
    report[key]['insertion_blockers']=list(hits(pin(x,y,21.9,2,2.2,38.2),[key]))
 a.add(obj,name=key)
 print(key,report[key],flush=True)
 if key in keys[:3]:cq.exporters.export(obj,str(C/(key+'.step')))
for d in [0,1.5,1.75]:
 report['pull_'+str(d)]=list(hits(box(36,0,98.5,74,80+2*d,53+2*d),['orange_bib','computer','orange_bib_100_a','orange_bib_100_b']))
print('board',report['pull_0'],report['pull_1.5'],flush=True)
(M/'parts.json').write_text(json.dumps(table))
(R/'waist.json').write_text(json.dumps(report,indent=1))
a.export(str(C/'joint.step'))
print('joint complete',flush=True)
a=cq.Assembly(name='ZM01_W08')
for k,(b,s,col,*_) in parts.items():
 a.add(s,name=k,loc=location(frames()[b]),color=cq.Color(*[v/255 for v in bytes.fromhex(col)]))
a.export(str(C/'ZM01-W08.step'))
re=cq.importers.importStep(str(C/'ZM01-W08.step')).val().Solids()
count=len(re)
invalid=sum(not v.isValid() for v in re)
print('Reimport',count,invalid,flush=True)
assert count==481 and invalid==0
(R/'reimport.json').write_text(json.dumps(dict(solids=count,invalid=invalid)))
print('assembly complete',flush=True)
