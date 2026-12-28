# SPDX-License-Identifier: Apache-2.0
"""Render the actual CAD meshes using a small orthographic depth buffer."""
from pathlib import Path
import os, sys
from PIL import Image,ImageFont,ImageDraw,ImageColor,ImageFilter
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'hardware'))
from design import *
def render(explode=True,lift=0,side=False):
 w,h=(1580,1550) if explode else (1090,745)
 # CAD in mm, looking toward the display side of the drive wheel.
 angle=.46 if not side else 0
 elev=.36 if not side else -.02
 right=np.array([math.cos(angle),math.sin(angle),0])
 up=np.array([math.sin(angle)*math.sin(elev),-math.cos(angle)*math.sin(elev),math.cos(elev)])
 rot=np.array([right,-up,np.cross(right,-up)])
 alltri=[]
 for n,s,c,g in posed(lift,0,explode):
  if explode and n.startswith('M4x'):s=s.translate((0,0,-6))
  v,i=s.tessellate(.1,.19)
  tris=np.array([a.toTuple() for a in v])[np.array(i)]@rot.T
  alltri.append((tris,np.array(ImageColor.getrgb(C[c]))))
 A=np.concatenate([p.reshape(-1,3) for p,c in alltri])
 center=(A.min(axis=0)+A.max(axis=0))/2
 scale=min((w-34)/np.ptp(A[:,0]),(h-28)/np.ptp(A[:,1]))
 im=np.zeros((h,w,4),np.uint8)
 z=np.full((h,w),-1.e5)
 for tris,color in alltri:
  pts=(tris-center)*scale+[w/2,h/2,0]
  ns=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
  ns/=np.maximum(1.e-8,np.linalg.norm(ns,axis=1))[:,None]
  for (a,b,c),normal in zip(pts,ns):
   if normal[2]<.0001:continue
   i0,j0=np.maximum(0,np.ceil(np.minimum(np.minimum(a,b),c)[:2])).astype(int)
   i1,j1=np.minimum([w,h],np.floor(np.maximum(np.maximum(a,b),c)[:2])+1).astype(int)
   if i0>=i1 or j0>=j1:continue
   yy,xx=np.ogrid[j0:j1,i0:i1]
   dx=xx-a[0];dy=yy-a[1]
   b=b-a;c=c-a
   det=b[0]*c[1]-b[1]*c[0]
   if det<1.e-7:continue
   u=(dx*c[1]-dy*c[0])/det;v=(dy*b[0]-dx*b[1])/det
   arr=z[j0:j1,i0:i1]
   d=a[2]+u*b[2]+v*c[2]
   mask=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001)&(arr<d)
   arr[mask]=d[mask]
   diffuse=max(0,normal@[-.35,-.79,.48])
   shine=20*max(0,normal@[-.21,-.46,.86])**14
   im[j0:j1,i0:i1,:][mask]=[*np.clip(color*(.58+.5*diffuse)+shine,0,255),255]
 shade=np.zeros_like(z)
 for x,y in [(1,0),(-1,0),(0,1),(0,-1)]:
  shade+=.36*(np.abs(z-np.roll(z,(x,y),(0,1)))>5)
  for a in (4,11,23):
   diff=np.roll(z,(a*x,a*y),(0,1))-z
   shade+=.043*((diff>5)&(diff<120))
 im[:,:,:3]=(im[:,:,:3]*(1-np.minimum(.7,shade[:,:,None]))).astype('uint8')
 return Image.fromarray(im)
def font(size):
 for name in (os.getenv('FONT'),'/System/Library/Fonts/Supplemental/Arial Bold.ttf','DejaVuSans-Bold.ttf'):
  if name:
   try:return ImageFont.truetype(name,size)
   except OSError:pass
 raise ValueError('Set FONT to a bold TrueType font')
if __name__=='__main__':
 bg='#f4f2ea';navy='#192e38';orange='#bd4b12';teal='#106d64'
 canvas=Image.new('RGB',(2800,1950),bg)
 d=ImageDraw.Draw(canvas)
 def line(x,y,x2,y2,col='#bbc4c0'):d.line((x,y,x2,y2),fill=col,width=3)
 def txt(x,y,s,sz=42,col=navy):d.text((x,y),s,font=font(sz),fill=col,anchor='lm')
 def put(img,x,y):canvas.paste(img,(x,y),img.getchannel('A'))
 txt(85,93,'ZM-01   /   D03',62,orange)
 txt(689,92,'Wheel-foot test rig',76)
 txt(2190,93,'REV A    /    01',45,teal)
 line(80,177,2720,177);line(1640,240,1640,1785)
 put(render(),20,209)
 txt(85,248,'01    EXPLODED VIEW',39,teal)
 for j,(title,sub) in enumerate([('02    STAND','3 mm nominal wheel clearance'),('03    ROLL','6 mm screw travel  /  3 mm pad clearance')]):
  y=251+j*825
  txt(1710,y,title,39,teal);txt(1710,y+73,sub,42)
  r=render(False,j*6,True).resize((980,670),Image.Resampling.LANCZOS)
  put(r,1710,y+110)
  b=r.getbbox();line(1710,y+110+b[3],2690,y+110+b[3],orange)
 line(1700,1015,2720,1015)
 line(80,1810,2720,1810)
 txt(85,1883,'112 × 80 mm deck     /     68 mm wheelbase     /     3 mm caster trail',43)
 txt(2015,1883,'CAD   /   UNTESTED IN HARDWARE',35,orange)
 canvas.save(D/'exploded.png')
