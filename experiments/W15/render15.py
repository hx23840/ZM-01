"""Reproject the MuJoCo trajectory through the W12 CAD meshes at 25 fps."""
from run15 import HIP,OUT,np
import movie14 as cad
from PIL import Image,ImageDraw
from pathlib import Path
import sys
def draw(q,follow):
    m,d=cad.m,cad.d
    d.qpos[:]=q
    cad.mj.mj_kinematics(m,d)
    view=np.array([.72,-.94,.20])
    view/=np.linalg.norm(view)
    right=np.cross([0,0,1],view)
    right/=np.linalg.norm(right)
    cam=np.array([right,np.cross(right,view),view])*1.72
    def screen(p):
        return cam@(np.array(p)-[q[0]*1000 if follow else 103,0,280])+[416,574,0]
    t=np.empty((m.nbody,3,4))
    t[:,:,:3]=cam@d.xmat.reshape(-1,3,3)
    t[:,:,3]=np.array([screen(p*1000) for p in d.xpos])
    im=Image.new('RGB',(844,1144),'#f4f1e8')
    pen=ImageDraw.Draw(im)
    for i in range(-700,901,50):
        for axis in (0,1):
            pen.line([tuple(screen([[i,j,0],[j,i,0]][axis])[:2]) for j in [-700,900]],'#d9dad4',2)
    buf=np.array(im)
    depth=np.full(buf.shape[:2],-1e20,'f')
    cad.lib.paint(844,1144,buf.ctypes.data,depth.ctypes.data,len(cad.ids),cad.tri.ctypes.data,cad.ids.ctypes.data,cad.colors.ctypes.data,t.ctypes.data)
    im=Image.fromarray(buf)
    if not follow:
        x,y=screen(d.xpos[m.body('R_hip_pitch').id]*1000)[:2]
        p=ImageDraw.Draw(im)
        p.ellipse((x-62,y-62,x+62,y+62),outline='white',width=10)
        p.ellipse((x-60,y-60,x+60,y+60),outline='#e44e19',width=6)
    return im.resize((633,858),Image.Resampling.LANCZOS)
if __name__=='__main__':
    cad.setup()
    for name,idx in [(HIP,range(0,1701,10)),('level',range(70,550,3))]:
        if len(sys.argv)>3 and name!=sys.argv[3]:continue
        poses=np.load(OUT/'release'/(name+'.npz'))['q']
        for k,j in enumerate(idx):
            dest=Path(sys.argv[2])/('%s%03d.png'%(name,k))
            if not dest.exists():draw(poses[j],name=='level').save(dest,compress_level=1)
            if k%50==0:print(name,k,flush=True)
