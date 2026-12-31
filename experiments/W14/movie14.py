"""W14 full-body forward kinematics over archived millisecond trajectories."""
from setup14 import K,S,record,R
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

def pose(q,joint_name):
    d.qpos[:]=q
    mj.mj_kinematics(m,d)
    view=np.array([.65,-.86,.18])
    view/=np.linalg.norm(view)
    right=np.cross([0,0,1],view)
    right/=np.linalg.norm(right)
    cam=np.array([right,np.cross(right,view),view])*1.68
    def screen(p):return cam@(np.array(p)-[82,0,282])+[440,610,0]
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
    x,y=screen(d.xpos[m.body(joint_name).id]*1000)[:2]
    ImageDraw.Draw(image).ellipse((x-60,y-60,x+60,y+60),outline='#029076',width=6)
    return image.resize((440,585),Image.Resampling.LANCZOS)

def main():
    setup()
    scenarios=[]
    for n,j in [(S,12),(K,7)]:
        a,b=record(n),record(n,R/'release')
        first=b['start_ms']-101
        part=slice(first,first+1101)
        z=[dict(np.load(R/'traces'/(v+'_'+n+'.npz'))) for v in ('W13','W14')]
        scenarios.append((j,a,b,z[1]['q'][part],*[abs(f['torque'][part,j]) for f in z]))
    muted='#acc1cd'
    def frame(t,still=False):
        im=Image.new('RGB',(1440,900),BG)
        w=ImageDraw.Draw(im)
        def text(x,y,msg,size=20,col=PAPER,anchor='lm'):
            w.text((x,y),msg,font=font(size),anchor=anchor,fill=col)
        text(38,40,'ZM-01   /   DAY 05     +     W14',21,ACC[1])
        text(38,91,'Two side pushes, two different load peaks',42)
        text(1402,41,'MuJoCo    /    5 N for 80 ms    /    1 kHz data',20,muted,'rm')
        text(1130,92,'W13',22,ACC[0])
        text(1210,92,'W14',22,ACC[1])
        text(1402,92,'N·m',22,PAPER,'rm')
        w.line((38,132,1402,132),'#385165',2)
        for k,(i,a,b,q,old,new) in enumerate(scenarios):
            y=152+348*k
            axis='R_shoulder' if k==0 else 'R_knee'
            j=int(np.argmax(new)) if still else t+100
            im.paste(pose(q[j],axis).resize((245,325),Image.Resampling.LANCZOS),(38,y))
            text(54,y+18,('%+d ms'%(j-100)),15,DARK)
            text(313,y+22,['Right shoulder','Right knee'][k],29)
            text(313,y+58,['Left push    /    seed 83','Right push    /    seed 607'][k],18,muted)
            text(313,y+109,'PEAK TORQUE',15,muted)
            text(313,y+145,'%.3f'%a['torque'][i],29,ACC[0])
            text(417,y+145,'to',19,muted)
            text(456,y+145,'%.3f'%b['torque'][i],29,ACC[1])
            text(313,y+199,'MINIMUM HEADROOM',15,muted)
            text(313,y+234,'%.2f%%'%a['margin_pct'][i],26,ACC[0])
            text(417,y+234,'to',19,muted)
            text(456,y+234,'%.2f%%'%b['margin_pct'][i],26,ACC[1])
            text(313,y+291,['Smoother arm motion','Slower leg extension'][k],19)
            ymax=[1.,1.6][k]
            X=lambda u:round(649+(u+100)*(748/1100))
            Y=lambda v:round(y+278-249*v/ymax)
            w.rectangle((X(0),Y(ymax),X(80),Y(0)),'#374458')
            for h in (0,.5,1):
                v=h*ymax
                w.line((649,Y(v),1397,Y(v)),'#425365',1)
                text(634,Y(v),'%.1f'%v,16,muted,'rm')
            for u in [0,200,400,600,800,1000]:
                text(X(u),y+302,str(u),16,muted,'mm')
            for data,col in [(old,ACC[0]),(new,ACC[1])]:
                w.line([(X(index-100),Y(v)) for index,v in enumerate(data)],col,2)
            x=X(j-100)
            w.line((x,Y(0),x,Y(ymax)),PAPER,1)
            for data,col in [(old,ACC[0]),(new,ACC[1])]:
                dy=Y(data[j])
                w.ellipse((x-5,dy-5,x+5,dy+5),fill=col)
        text(38,870,'Separate trials    /    absolute torque    /    shaded interval = push',18,muted)
        text(1400,870,'Time from push onset (ms)',18,muted,'rm')
        return im
    frame(0,True).save(R.parent/'side.png')
    if '--still' in sys.argv:return
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-s','1440x900','-pix_fmt','rgb24','-r','25','-i','-','-an','-c:v','libx264','-threads','2','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(R.parent/'side.mp4')]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for ts in range(-100,1001,10):
        b=frame(ts).tobytes()
        proc.stdin.write(b)
        proc.stdin.write(b)
    for i in range(28):proc.stdin.write(b)
    proc.stdin.close()
    assert proc.wait()==0
if __name__=='__main__':main()
