"""Matched front elevations from W12 tessellations, section cuts and measured-trace plots."""
from geometry import *
import base64,io,html
from PIL import Image
navy='#153745';teal='#007666';red='#B63F19';grey='#46616E';line='#C5D2D0';paper='#F8F8F3'
def begin(top,title,right,h=1160):
 global s
 s=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1600" height="{h}" viewBox="0 0 1600 {h}"><rect width="1600" height="{h}" fill="{paper}"/>']
 tx(54,57,'ZM-01    /    DAY 06      +      '+top,23,teal)
 tx(1545,57,right,21,grey,'end');tx(52,127,title,47)
 ln(54,160,1546,160)
def tx(x,y,t,size=24,c=navy,a='start',bold=True):
 s.append(f'<text x="{x}" y="{y}" fill="{c}" font-family="Arial,Hiragino Sans GB,sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" text-anchor="{a}">{html.escape(str(t))}</text>')
def ln(x,y,X,Y,c=line,b=2,dash=''):
 s.append(f'<line x1="{x}" y1="{y}" x2="{X}" y2="{Y}" stroke="{c}" stroke-width="{b}" stroke-dasharray="{dash or "none"}"/>')
def dot(x,y,r,c=teal,fill=paper):
 s.append(f'<circle cx="{x}" cy="{y}" r="{r}" stroke-width="3" stroke="{c}" fill="{fill}"/>')
def box(x,y,w,h,c,fill='none',radius=0):
 s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" stroke="{c}" stroke-width="2" fill="{fill}"/>')
def save(key):
 (D/(key+'.svg')).write_text('\n'.join(s+['</svg>']))
def setup():
 global tri,ids,colors,lib,m,q,tags,keys,body
 lib=ct.CDLL(os.environ['D6RENDER']);lib.paint.argtypes=[ct.c_int]*2+[ct.c_void_p]*2+[ct.c_int]+[ct.c_void_p]*4;lib.paint.restype=None
 m=mesh();keys=list(links);body=list(dict.fromkeys(links.values()))
 tri=np.ascontiguousarray(np.concatenate([m[k] for k in keys]),'f')
 ids=np.repeat(np.arange(len(keys),dtype='i'),[len(m[k]) for k in keys])
 colors=np.array([list(bytes.fromhex(a['color'])) for a in parts],'uint8')[ids]
 q,tags=poses()
def render(x,y,w,h,scale,width,tag,z,view=(1,0,0),focus=(0,0)):
 d=2
 tr=transforms(q[tags.index(tag):tags.index(tag)+1],width)
 moved=offsets(width);v=np.array(view,float);v/=np.linalg.norm(v);a=np.cross([0,0,1],v);a/=np.linalg.norm(a)
 rot=np.array([a,np.cross(a,v),v])*scale
 def proj(p):return rot@(p-[*focus,z])+[w*.5,h*.5,0]
 mat=np.empty((len(keys),3,4))
 for j,k in enumerate(keys):
  p,r=tr[links[k]];mat[j,:,:3]=rot@r[0];mat[j,:,3]=proj(p[0]+moved.get(k,0))
 mat*=d
 buf=np.full((h*d,w*d,3),[248,248,243],dtype='uint8')
 depth=np.full(buf.shape[:2],-1e20,'f')
 lib.paint(w*d,h*d,buf.ctypes.data,depth.ctypes.data,len(ids),tri.ctypes.data,ids.ctypes.data,colors.ctypes.data,mat.ctypes.data)
 im=Image.fromarray(buf).resize((w,h),Image.Resampling.LANCZOS)
 b=io.BytesIO();im.save(b,'PNG')
 s.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}"/>')
def cut(w,cx,cy):
 # Intersect a true x=25.5 mm plane with the hip brackets, plate and bolts.
 for k in ['pelvis']+[k for k in offsets(w) if '_hip_fork_a' in k]:
  f=m[k].astype(float)+offsets(w).get(k,0)
  a=f;b=np.roll(a,1,axis=1);mask=(a[:,:,0]>25.5)!=(b[:,:,0]>25.5)
  a=a[mask];b=b[mask]
  p=a+(b-a)*((25.5-a[:,0])/(b[:,0]-a[:,0]))[:,None]
  paths=[]
  for u,v in p.reshape(-1,2,3):
   paths.append('M%.2f %.2fL%.2f %.2f'%(cx+u[1]*5.3,cy-(u[2]-42)*5.3,cx+v[1]*5.3,cy-(v[2]-42)*5.3))
  color=(red if w==80 else teal) if 'bolt' in k else navy if k=='pelvis' else grey
  s.append('<path d="'+' '.join(paths)+'" stroke="'+color+'" fill="none" stroke-width="2.1" stroke-linecap="round"/>')
def fit():
 begin('B   /   G1','两种髋距的装配对照   /   Hip spacing','W12 CAD    ·    W15 poses    /    mm',1270)
 for i,w in enumerate((66,80)):
  x=54+i*772;c=teal if not i else red
  tx(x,222,str(w)+' mm',43,c)
  tx(x+680,218,['基准  /  Reference','几何变体  /  Geometry only'][i],24,c,'end')
  render(x,249,330,630,.98,w,'home',-10)
  tx(x+349,317,'脚底间隙  /  Sole gap',24,grey)
  tx(x+349,378,['0.996 mm','14.995 mm'][i],46)
  tx(x+349,417,'T02    /    31.130 s    /    mesh',21,grey)
  ln(x+348,466,x+682,466)
  tx(x+349,523,'左手掌与大腿  /  Hand to thigh',21,grey)
  tx(x+349,580,['24.697 mm','17.977 mm'][i],42)
  tx(x+349,619,'T02    /    34.885 s    /    mesh',21,grey)
  ln(x+348,665,x+682,665)
  tx(x+349,722,'线束干涉  /  Cable conflicts',22,grey)
  tx(x+349,785,['0 / 10','2 / 10'][i],48,c)
  tx(x+349,828,'T02    /    8,660 poses',21,grey)
  ln(x,898,x+681,898)
  tx(x,947,'骨盆剖面  /  X = +25.5 mm',25)
  cut(w,x+340,1052)
  tx(x,1176,['原孔位对齐  /  8 aligned','八孔均错位  /  8 misaligned'][i],27,c)
 ln(800,193,800,1183)
 tx(54,1236,'同尺度正视图为初始姿态。间隙取指定帧，未扣公差。   /   Matched home views. Selected frames only. Tolerances pending.',21,grey)
 save('fit-66-80')
def datum():
 begin('A   /   I02','腿部接口基准   /   ST-3250-C001','W13     /     mm     /     REFERENCE ONLY',1020)
 tx(62,225,'01     壳体安装面   /   Housing',29)
 tx(834,225,'02     背盘配合   /   Rear disc',29)
 ln(790,196,790,865)
 box(148,283,404,542,navy,'#E3EAE6',24)
 # Schematic, horizontal direction across the lugs, vertical away from output.
 dot(350,416,68,navy);dot(350,416,13,red)
 for x in [210,490]:
  for y in [729]:dot(x,y,14,teal)
 ln(350,247,350,844,grey,1,'9 7');ln(83,416,724,416,grey,1,'9 7')
 ln(210,729,210,860,teal);ln(490,729,490,860,teal);ln(210,851,490,851,teal)
 tx(350,890,'20.50 mm',24,teal,'middle')
 tx(578,391,'A    25T',25,red);tx(578,452,'轴心 / Axis',22)
 ln(490,729,708,729,teal);ln(561,416,561,729,teal)
 tx(580,582,'29.00',25,teal);tx(580,620,'B   M2',25,teal)
 tx(350,317,'示意  /  NTS',21,grey,'middle')
 dot(1150,456,181,navy,'#E3EAE6')
 for j in range(4):dot(1150+127*math.cos(j*math.pi/2),456+127*math.sin(j*math.pi/2),25,teal)
 dot(1150,456,57,red);dot(1150,456,49,grey)
 ln(1190,416,1370,311,red);tx(1368,293,'C   Ø6.05',24,red)
 ln(1280,458,1370,533,teal);tx(1360,564,'4 × M3',23,teal)
 tx(1360,600,'PCD 14',23,teal)
 tx(834,705,'Ø6.05 / Ø6.00     →     0.025 mm',32,red)
 tx(834,747,'名义单边间隙  /  Nominal radial gap',23,grey)
 tx(834,812,'2.1 − 1.9 = 0.2 mm',31,red)
 tx(834,850,'盘缘余厚  /  Remaining rim thickness',23,grey)
 ln(52,912,1548,912)
 tx(54,959,'以输出轴为原点，复核两面孔位、同轴度、背轴长度和公差。 / Verify both faces, concentricity, rear depth and tolerances.',22,grey)
 save('datum')
def posesheet():
 begin('B   /   CLEARANCE','最差姿态复核   /   Pose checks','W15     /     BASE FRAME     /     mm',1090)
 for i,w in enumerate([66,80]):
  x=50+770*i
  tx(x,222,str(w)+' mm',38,teal if i==0 else red)
  render(x,255,700,327,3.0,w,'t31130',-280,(1,-.12,.04),(10,0))
  tx(x,618,'31.130 s     /     '+['0.996 mm','14.995 mm'][i]+'     /     鞋底  Sole',26)
  render(x,652,700,290,2.7,w,'L_hip_roll@'+str(-2 if i==0 else -5),-269,(1,0,.1))
  tx(x,990,'左髋内收  /  Inward roll     '+['−2°','−5°'][i]+'    ·    first contact*',25,red)
 tx(52,1055,'*  从初始姿态单轴扫描，步距 1°。此角度不能用作限位。  /  First sampled contact at 1° increments. No hard stop inferred.',22,grey)
 save('worst-poses')
if __name__=='__main__':
 setup();fit();datum();posesheet()
