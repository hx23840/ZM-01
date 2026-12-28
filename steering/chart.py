"""Draw the data chart from the fixed-inertia run."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import csv,os
root=Path(__file__).resolve().parent
val={r['case']:float(r['final_yaw_deg']) for r in csv.DictReader((root/'results.csv').open())}
scale=2
bg='#fcf8ef';ink='#1e2c32';dark='#536169';orange='#dc5e1b';teal='#00776c'
im=Image.new('RGB',(1440*scale,1060*scale),bg)
d=ImageDraw.Draw(im)
def box(x,y,x2,y2,c):d.rectangle([round(k*scale) for k in (x,y,x2,y2)],fill=c)
def txt(x,y,text,size,color=ink,bold=True,anchor='lm'):
 f=ImageFont.truetype(os.environ.get('BOLD' if bold else 'REGULAR','/System/Library/Fonts/Supplemental/Arial'+(' Bold' if bold else '')+'.ttf'),size*scale)
 d.text((x*scale,y*scale),text,font=f,anchor=anchor,fill=color)
box(68,64,113,77,orange)
txt(137,71,'ZM-01    /    STEERING TEST  01',30)
txt(1371,71,'MuJoCo   •   SIMULATION',29,dark,True,'rm')
txt(65,177,'Same commands. Different turns.',78)
txt(69,256,'Peak wheel speeds commanded at 90 mm/s left and 110 mm/s right.',36,dark,False)
box(69,313,1370,315,'#c6c8c2')
txt(69,367,'SPHERICAL CONTACT',26,dark)
txt(414,367,'FINAL TURN ANGLE',26,dark)
for i in range(6):
 x=414+32*i*5
 box(x,413,x+1,842,'#d5d5cb')
 txt(x,879,str(i*5)+'°',30,dark,False,'mm')
for i,(lab,key) in enumerate([('None (all cylinders)','turn'),('Rear wheels only','rear'),('Front wheels only','front'),('All four wheels','both')]):
 n=val['fixed_'+key]
 y=464+i*109
 txt(69,y,lab,36)
 end=414+n*32
 box(414,y-25,end,y+25,orange if i==3 else teal)
 txt(end+19,y,f'{n:.2f}°',38)
box(69,934,1370,936,'#c6c8c2')
txt(69,989,'All remaining wheels use cylindrical contact. Mass and inertia held fixed.',34,dark,False)
im.resize((1440,1060),Image.Resampling.LANCZOS).save(root/'turn.png')
