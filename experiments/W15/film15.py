"""20-second English social cut and still, generated solely from logged data and CAD."""
from run15 import *
from PIL import Image,ImageDraw,ImageFont
import csv,os,subprocess,math,wave
from functools import lru_cache
work=Path(sys.argv[1])
cream='#f4f1e8'
ink='#132930'
soft='#4c6466'
orange='#c94110'
green='#00776a'
gold='#e9541b'
rules='#c4cdc5'
@lru_cache(None)
def font(size,bold):
    return ImageFont.truetype(os.environ.get('W15_BOLD' if bold else 'W15_REG','/System/Library/Fonts/Supplemental/Arial'+(' Bold' if bold else '')+'.ttf'),size)
old=np.abs([float(x['output_Nm']) for x in csv.DictReader((R/'hip_load.csv').read_text().splitlines())])
new=np.abs(np.load(OUT/'release'/(HIP+'.npz'))['torque'][:,6])
assert len(old)==len(new)==1701 and old.argmax()==359 and new.argmax()==399
assert abs(new.max()-1.190976)<1e-6 and abs(old.max()-1.516412)<1e-6
@lru_cache(4)
def pose(key,i):
    with Image.open(work/'poses'/('%s%03d.png'%(key,i))) as f:return f.convert('RGB')
def draw(index,still=False):
    im=Image.new('RGB',(1440,1080),cream)
    p=ImageDraw.Draw(im)
    def label(x,y,s,size=32,col=ink,b=True,anchor='la'):
        f=font(size,b)
        x1,_,x2,_=p.textbbox((x,y),s,font=f,anchor=anchor)
        assert x1>=0 and x2<1432,(s,x1,x2)
        p.text((x,y),s,font=f,fill=col,anchor=anchor)
    def line(x,y,x2,y2,color=rules,w=2):p.line((x,y,x2,y2),color,w)
    j=(index-75)//2
    if still:j=36
    side=0<=j<=169
    if side:key,k=HIP,j
    else:key,k='level',index if index<75 else index-340
    im.paste(pose(key,k),(0,108))
    p.rectangle([0,0,1440,94],fill=ink)
    p.rectangle([46,33,72,59],fill='#ff773c')
    label(93,26,'ZM-01    /    DAY 05',34,cream)
    label(1392,30,'WALKING LAB     •     MuJoCo simulation',28,cream,True,'ra')
    line(632,130,632,941)
    def graph(cursor=None):
        x0,y0=704,800
        X=lambda ms:int(x0+(ms-120)*5.38)
        Y=lambda tau:int(y0-139*tau)
        for y in [0.,.8,1.6]:
            line(x0,Y(y),X(240),Y(y))
            label(695,Y(y),'%.1f'%y,19,soft,False,'rm')
        for ms in [120,160,200,240]:label(X(ms),y0+18,str(ms),21,soft,True,'ma')
        for arr,col in [(old,orange),(new,green)]:
            p.line([(X(ms),Y(arr[ms+200])) for ms in range(120,241)],fill=col,width=4,joint='curve')
            peak=arr.argmax()
            x,y=X(peak-200),Y(arr[peak])
            p.ellipse((x-8,y-8,x+8,y+8),fill=col,outline=cream,width=2)
        if cursor is not None and 120<=cursor<=240:line(X(cursor),557,X(cursor),y0,ink,2)
        label(704,871,'Time from push onset (ms)',24,soft,False)
    if still or (side and j>=120):
        label(676,147,'RIGHT HIP PITCH     /     SAME 5 N PUSH',28,soft)
        label(672,213,'More torque to spare',61)
        label(676,338,'2.70%',72,orange)
        label(944,355,'to',42,soft)
        label(1030,338,'23.58%',72,green)
        label(676,485,'Before   1.516 N·m',31,orange)
        label(1027,485,'After   1.191 N·m',31,green)
        graph()
    elif index<75:
        label(676,156,'OPEN-SOURCE HUMANOID',28,soft)
        label(671,251,'It kept walking.',76)
        label(674,412,'Right hip pitch had',49,ink,False)
        label(668,487,'2.70%',144,orange)
        label(674,665,'torque in reserve.',49,ink,False)
        label(676,851,'One 5 N side push exposed it.',34)
    elif j<35:
        label(676,155,'TEST     /     RIGHTWARD PUSH',29,soft)
        label(666,245,'5 N',128)
        label(673,402,'for 80 milliseconds',54)
        label(676,573,'I asked AI to trace the spike',41,ink,False)
        label(676,635,'in the hip torque log.',41,ink,False)
        label(676,831,'Seed 101    /    150 ms into swing',31,soft)
        if 20<=j<=28:
            p.line((108,432,258,432),fill=gold,width=13)
            p.polygon([(250,408),(298,432),(250,456)],fill=gold)
    elif j<74:
        label(676,156,'DIAGNOSIS     /     RIGHT HIP PITCH',28,soft)
        label(672,222,'Two target updates',60)
        label(672,304,'arrived 1 ms apart.',60)
        label(676,480,'Before   1.516 N·m',31,orange)
        label(1027,480,'After   1.191 N·m',31,green)
        graph(j*10-200)
    elif j<170:
        label(676,153,'CONTROL CHANGE     /     BOTH HIPS',27,soft)
        label(673,234,'Smaller changes',61)
        label(673,315,'per update',61)
        label(673,456,'0.012 rad',90,green)
        label(676,575,'per 5 ms control cycle',42)
        label(676,733,'Only during early recovery.',38,ink,False)
        label(676,790,'Same motors and limits.',38,ink,False)
    else:
        label(676,147,'FULL-BODY REGRESSION',28,soft)
        label(670,218,'100 / 100',93,green)
        label(676,348,'walking tests passed',46)
        label(676,472,'1,228 valid steps across runs',36,ink,False)
        label(676,550,'50 steps, stop, then 6 more',36,ink,False)
        line(676,652,1370,652)
        label(676,704,'Still tight',34,orange)
        label(676,768,'Right hip roll    3.93% reserve',37)
        label(676,853,'Hardware tests pending',29,soft)
    line(44,973,1396,973)
    label(47,1006,'github.com/hx23840/ZM-01',27,ink)
    note='Right push    /    seed 101    /    simulated' if still else ('Side push    /    %+.3f s    /    8× slow motion'%((j*10-200)/1000) if side else 'Level walk    /    1.5× speed')
    label(1395,1007,note,26,soft,True,'ra')
    if not still:p.rectangle([0,1070,int(1440*(index+1)/500),1080],fill=gold)
    return im
def score():
    rate=48000
    mix=np.zeros(rate*20)
    rng=np.random.default_rng(15)
    def hit(t,d,f,amp,mode):
        i=round(t*rate)
        x=np.arange(min(len(mix)-i,int(d*rate)))/rate
        a=2*math.pi*x*f
        y=np.sin(a)+.3*np.sin(2*a)+.08*np.sin(3*a)
        if mode=='kick':y=np.sin(a+15*(1-np.exp(-36*x)))
        if mode=='hat':y=np.diff(rng.normal(size=len(x)+1))*.5
        if mode=='bell':y=np.sin(a)+.23*np.sin(2.003*a)+.08*np.sin(3.98*a)
        env=(1-np.exp(-x*(900 if mode in ['hat','kick'] else 180)))*np.exp(-5*x/d)
        mix[i:i+len(x)]+=amp*y*env
    for b in range(10):
        chord=[(38,57,60,64),(34,53,57,62),(41,57,60,67),(36,55,60,64)][b%4]
        for p in [0,1,1.75]:hit(2*b+p,.37,54,.22 if not p else .14,'kick')
        for p in [.25,.75,1.25,1.5,1.75]:hit(2*b+p,.11,1,.04,'hat')
        for t,n in [(0,0),(.375,1),(.75,2),(1.25,3),(1.625,2)]:
            hit(b*2+t,1.1 if n else 1.6,440*2**((chord[n]-69)/12),.105 if n else .17,'bell' if n else 'bass')
    hit(4.6,.65,46,.34,'kick')
    hit(5.88,.27,1060,.085,'bell')
    hit(9,.77,784,.09,'bell')
    mix[-48000:]*=np.linspace(1,0,48000)
    with wave.open(str(work/'score.wav'),'wb') as f:
        f.setparams((1,2,rate,len(mix),'NONE','NONE'))
        f.writeframes(np.array(mix/max(abs(mix)) * 24000,dtype='<i2').tobytes())
if __name__=='__main__':
    draw(147,True).save(HERE/'Day05.png')
    if '--still' not in sys.argv:
        score()
        proc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-s','1440x1080','-pix_fmt','rgb24','-r','25','-i','-','-i',str(work/'score.wav'),'-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',str(HERE/'Day05.mp4')],stdin=subprocess.PIPE)
        for i in range(500):proc.stdin.write(draw(i).tobytes())
        proc.stdin.close()
        assert proc.wait()==0
