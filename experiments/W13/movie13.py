"""Whole-body W13 simulation with measured millisecond knee torque traces."""
from walk13 import ROOT as DEST
from replay12 import ROOT, np, mj, json, sys, csv
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import ctypes as ct
import subprocess,os

RES=ROOT/'results'
BG='#101c28'
PAPER='#f3f3ec'
DARK='#172839'
ACC=['#ff9566','#61e5c5']
FONT=os.environ.get('W12_FONT','/System/Library/Fonts/Supplemental/Arial Bold.ttf')
@lru_cache(None)
def font(sz):return ImageFont.truetype(FONT,sz)

def setup():
    global lib,m,d,tri,ids,colors
    lib=ct.CDLL(sys.argv[1])
    lib.paint.argtypes=[ct.c_int,ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_int]+[ct.c_void_p]*4
    lib.paint.restype=None
    m=mj.MjModel.from_xml_path(str(ROOT/'model/flat.xml'))
    d=mj.MjData(m)
    parts=json.loads((ROOT/'model/parts.json').read_text())
    mesh=dict(np.load(RES/'surfaces.npz'))
    mesh.update(dict(np.load(RES/'revised/surfaces.npz')))
    faces=[];links=[];col=[]
    for r in parts:
        k=r['part']
        t=mesh[k]
        faces.append(t)
        links.extend([m.body(r['link']).id]*len(t))
        col.extend([list(bytes.fromhex(r['color']))]*len(t))
    tri=np.ascontiguousarray(np.concatenate(faces),'f')
    ids=np.asarray(links,'i')
    colors=np.asarray(col,'uint8')

def pose(q):
    d.qpos[:]=q
    mj.mj_kinematics(m,d)
    view=np.array([.65,-.86,.18])
    view/=np.linalg.norm(view)
    right=np.cross([0,0,1],view)
    right/=np.linalg.norm(right)
    cam=np.array([right,np.cross(right,view),view])*1.68
    def screen(p):return cam@(np.array(p)-[60,-26,282])+[440,610,0]
    T=np.empty((m.nbody,3,4))
    T[:,:,:3]=cam@d.xmat.reshape(-1,3,3)
    T[:,:,3]=np.array([screen(p*1000) for p in d.xpos])
    im=Image.new('RGB',(880,1170),PAPER)
    draw=ImageDraw.Draw(im)
    for i in range(-600,601,50):
        for axis in (0,1):
            draw.line([tuple(screen([[i,j,0],[j,i,0]][axis])[:2]) for j in [-600,600]],'#cbd2d1',2)
    buf=np.array(im)
    depth=np.full(buf.shape[:2],-1e20,'f')
    lib.paint(880,1170,buf.ctypes.data,depth.ctypes.data,len(ids),tri.ctypes.data,ids.ctypes.data,colors.ctypes.data,T.ctypes.data)
    image=Image.fromarray(buf)
    x,y=screen(d.xpos[m.body('R_knee').id]*1000)[:2]
    ImageDraw.Draw(image).ellipse((x-60,y-60,x+60,y+60),outline='#029076',width=6)
    return image.resize((440,585),Image.Resampling.LANCZOS)

def main():
    setup()
    a,b=[dict(np.load(DEST/'results/traces'/(v+'_force_Swing_2_B.npz'))) for v in ['W12','W13']]
    time=b['ms']
    series=[abs(z['Nm'][:,7]) for z in (a,b)]
    bound=b['bound'][200,7]
    def frame(ms,still=False):
        i=int(ms+200)
        im=Image.new('RGB',(1280,720),BG)
        im.paste(pose(b['q'][i]),(30,93))
        w=ImageDraw.Draw(im)
        def label(x,y,t,sz,color=PAPER,anchor='lm'):
            w.text((x,y),t,font=font(sz),fill=color,anchor=anchor)
        label(32,48,'ZM-01    /    DAY 05    +    W13',24,ACC[1])
        label(514,48,'Right knee under a 5 N rearward push',36)
        label(50,126,'MuJoCo   W13',17,DARK)
        label(448,126,'%+d ms'%ms,19,DARK,'rm')
        label(516,111,'KNEE TORQUE    /    N·m',17,'#a7b9c9')
        X=lambda t:round(569+(t+100)*.96)
        Y=lambda n:round(494-n*202)
        w.rectangle((X(0),153,X(80),494),'#303d4b')
        for n in [0,.5,1,1.5]:
            w.line((569,Y(n),1241,Y(n)),'#364756',1)
            label(552,Y(n),f'{n:.1f}',17,'#a7b9c9','rm')
        w.line((569,Y(bound),1241,Y(bound)),'#b8c7cf',2)
        label(1240,150,f'Model limit   {bound:.3f}',18,'#ced9e4','rm')
        label(X(40),136,'80 ms',18,PAPER,'mm')
        for t in [-100,0,100,200,300,400,500,600]:
            label(X(t),518,str(t),16,'#aec4d5','mm')
        label(901,550,'Time from push onset  /  ms',17,'#a7b9c9','mm')
        end=800 if still else min(i,800)
        for j,arr in enumerate(series):
            pts=[(X(time[k]),Y(arr[k])) for k in range(100,end+1)]
            w.line(pts,ACC[j],3)
            x,y=pts[-1]
            if not still:w.ellipse((x-5,y-5,x+5,y+5),fill=ACC[j])
            peak=max(arr[:end+1])
            x=518+368*j
            label(x,602,['W12    /    BASELINE','W13    /    COORDINATED'][j],18,ACC[j])
            label(x,648,f'{peak:.3f} peak',30)
            label(x+177,649,f'{(1-peak/bound)*100:.2f}% left',21,ACC[j])
        return im
    frame(int(time[series[1].argmax()]),True).save(DEST/'knee.png')
    if '--still' in sys.argv:return
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-s','1280x720','-pix_fmt','rgb24','-r','25','-i','-','-an','-vcodec','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(DEST/'knee.mp4')]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for ms in range(-100,601,4):
        data=frame(ms).tobytes()
        proc.stdin.write(data)
    for _ in range(49):proc.stdin.write(data)
    proc.stdin.close()
    assert proc.wait()==0
if __name__=='__main__':main()
