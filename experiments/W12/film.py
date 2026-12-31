"""Synchronized video of swing 10. Actual W12 meshes. No interpolation of dynamics."""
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
        if r['link']=='base' or any(t in r['link'] for t in ['shoulder','elbow','neck']):continue
        t=mesh[k]
        faces.append(t)
        links.extend([m.body(r['link']).id]*len(t))
        col.extend([list(bytes.fromhex(r['color']))]*len(t))
    tri=np.ascontiguousarray(np.concatenate(faces),'f')
    ids=np.asarray(links,'i')
    colors=np.asarray(col,'uint8')

def project(q,profile):
    d.qpos[:]=q
    mj.mj_kinematics(m,d)
    view=np.array([.62,.77,.195])
    view/=np.linalg.norm(view)
    right=np.cross([0,0,1],view)
    right/=np.linalg.norm(right)
    cam=np.array([right,np.cross(right,view),view])*3.1
    def screen(p):return cam@(np.array(p)-[245,0,0])+[560,512,0]
    T=np.empty((m.nbody,3,4))
    T[:,:,:3]=cam@d.xmat.reshape(-1,3,3)
    T[:,:,3]=np.array([screen(p*1000) for p in d.xpos])
    im=Image.new('RGB',(1120,640),PAPER)
    draw=ImageDraw.Draw(im)
    for y in range(-150,151,25):
        draw.line([tuple(screen([111+i*40,y,h])[:2]) for i,h in enumerate(profile)],'#cbd2d1',2)
    for i,h in enumerate(profile):draw.line([tuple(screen([111+i*40,y,h])[:2]) for y in [-150,150]],'#cbd2d1',2)
    buf=np.array(im)
    depth=np.full(buf.shape[:2],-1e20,'f')
    lib.paint(1120,640,buf.ctypes.data,depth.ctypes.data,len(ids),tri.ctypes.data,ids.ctypes.data,colors.ctypes.data,T.ctypes.data)
    return Image.fromarray(buf).resize((560,320),Image.Resampling.LANCZOS)

def video():
    setup()
    runs=[]
    for folder in ['revised','limited']:
        a=RES/folder
        r=json.loads((a/'holdout_1.json').read_text())
        rows=[x for x in csv.DictReader((a/'contact.csv').open()) if int(x['step'])==10]
        z=np.load(a/'holdout_1.npz')
        runs.append((r,rows,z['q'],z['ms']))
    writer=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-s','1280x800','-pix_fmt','rgb24','-r','25','-i','-','-an','-vcodec','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(ROOT/'contact.mp4')],stdin=subprocess.PIPE)
    for j in range(0,157,2):
        frame=Image.new('RGB',(1280,800),BG)
        draw=ImageDraw.Draw(frame)
        def label(x,y,text,sz,c=PAPER):draw.text((x,y),text,font=font(sz),fill=c)
        label(52,22,'ZM-01    /    DAY 05      +      MUJOCO     /     HOLDOUT_1',17,'#aacae0')
        label(52,53,'Step 10    /    How far did the left support foot move?',36)
        label(1075,28,'0.125x  REPLAY',18)
        for i,(r,rows,q,ms) in enumerate(runs):
            left=52+616*i
            color=ACC[i]
            k=min(j,len(rows)-1)
            stamp=int(rows[k]['ms'])
            label(left,120,('B    /    2.6 mm' if not i else 'C    /    2.0 mm')+'   yaw correction limit per foot',22,color)
            frame.paste(project(q[np.argmin(abs(ms-stamp))],r['settings']['profile']),(left,160))
            label(left,495,'Support displacement',19)
            label(left+399,489,f"{float(rows[k]['slip']):.3f} mm",29,color)
            for gap in [0,1,2,3]:
                y=683-gap*43
                draw.line((left,y,left+558,y),'#a56855' if gap==3 else '#364959',2)
            label(left,529,'3 mm limit',16,'#f9b796')
            pts=[(left+n*556/(len(rows)-1),683-43*float(row['slip'])) for n,row in enumerate(rows[:k+1])]
            if len(pts)>1:draw.line(pts,color,width=4)
            x,y=pts[-1]
            draw.ellipse((x-5,y-5,x+5,y+5),fill=color)
            label(left,698,f"Swing   +{stamp-int(rows[0]['ms'])+5} ms",18,'#b9cfde')
            if j>=156:label(left+380,699,f"{r['valid']} / 32 valid steps",18,color)
        label(52,752,'Same 3 mm ankle mount and terrain    /    Left foot center relative to swing start    /    CAD pose sampled every 10 ms',18,'#afc2d0')
        if j==156:frame.save(ROOT/'contact.png')
        writer.stdin.write(frame.tobytes()*(50 if j==156 else 2))
    writer.stdin.close()
    if writer.wait():raise RuntimeError('ffmpeg failed')
if __name__=='__main__':video()
