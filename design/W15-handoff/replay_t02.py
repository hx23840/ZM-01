"""SDS numeric test replay at 10 fps. First 30 s at 10x, then real time."""
from audit import HERE,read,sys,np,EXP
sys.path.insert(0,str(EXP/'W14'))
import setup14,movie14 as cad
from PIL import Image,ImageDraw
import subprocess
def run():
    cad.setup()
    rows=read(HERE/'T02.csv')
    poses=np.load(HERE/'pose.npz')['q']
    assert len(rows)==len(poses)
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-s','1080x720','-pix_fmt','rgb24','-r','10','-i','-','-an','-vcodec','libx264','-crf','16','-threads','2','-pix_fmt','yuv420p','-movflags','+faststart',str(HERE/'T02.mp4')]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for tick in list(range(1000,30001,1000))+list(range(30100,43301,100)):
        i=tick//5-1
        r=rows[i]
        assert int(r['tick_ms'])==tick
        pic=Image.new('RGB',(1080,720),'#102932')
        # Suppress the joint annotation of the inherited renderer for the full-body view.
        pen=cad.ImageDraw.ImageDraw.ellipse
        cad.ImageDraw.ImageDraw.ellipse=lambda *a,**kw:None
        try:body=cad.pose(poses[i],'base')
        finally:cad.ImageDraw.ImageDraw.ellipse=pen
        pic.paste(body,(20,90))
        d=ImageDraw.Draw(pic)
        def label(x,y,s,size=25,color='#faf9ef'):
            d.text((x,y),s,font=cad.font(size),fill=color)
        label(24,24,'ZM-01   /   T02    •    W15   /   MuJoCo',30)
        label(884,28,'10x speed' if tick<=30000 else 'Real time',23,'#71ddcc')
        label(493,99,'%.2f s    /    %s'%(tick/1000,r['phase']),34)
        label(493,190,'Contact force',26)
        label(493,365,'Lowest sole point',26)
        for j,side in enumerate(['left','right']):
            v=float(r[side+'_N']);h=float(r[side+'_low_mm'])
            color=['#ffa16a','#72ddcd'][j]
            for k,qty,unit,scale in [(242,v,'N',7),(415,h,'mm',15)]:
                y=k+j*48
                label(493,y,side.upper(),20,color)
                label(585,y,'%6.2f %s'%(qty,unit),22)
                d.rectangle((745,y+4,746+max(0,min(296,scale*qty)),y+23),fill=color)
        label(493,556,'Tilt   %.2f deg'%float(r['tilt_deg']),28)
        label(493,620,'SIMULATION   /   200 Hz evidence log',20,'#a0babc')
        proc.stdin.write(pic.tobytes())
    proc.stdin.close()
    assert proc.wait()==0
if __name__=='__main__':run()
