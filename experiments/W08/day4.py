"""W07 dimensional changes, link-local millimetres. Operate on the W06 nominal solids."""
from parts import *

def update():
    patch('computer',shape('computer').translate((0,0,-.5)))
    # Recreate the waist lock bores. Seat at 41, tip at 69, boss ends at 70.
    fast=list(csv.DictReader((C/'fasteners.csv').open()))
    for v in [-1,1]:
        for w in [-1,1]:
            x,y=18*v,16*w
            join('pelvis',pin(x,y,41,2,2.65,4),pin(x,y,49,2,1.45,12))
            join('waist',pin(x,y,60,2,1.45,10))
            patch('chest_frame',shape('chest_frame').cut(pin(x,y,70.4,2,3.61,6)))
            join('chest_frame',pin(x,y,66.2,2,1.25,2.4))
            y=10*w
            patch('pelvis',shape('pelvis').cut(pin(x,y,40,2,2.85,2),pin(x,y,48,2,1.45,14)))
            patch('waist',shape('waist').cut(pin(x,y,60,2,1.45,12)))
            join('chest_frame',pin(x,y,67.5,2,3.6,5))
            patch('chest_frame',shape('chest_frame').cut(pin(x,y,67,2,1.25,4)))
            name=pair(pair('waist_lock',v),w)
            patch(name,bolt(2,41,-1,x,y,28,1.25,2.2,1.6))
            row=next(r for r in fast if r['id']==name)
            row.update(y=str(y),z='41')
    # Side rails. Keep a center post, bridge land and screw bosses.
    for s in [-1,1]:
        cuts=[box(0,s*40,99,62,3.6,57)]
        for x in [-12,12]:
            for z,h in [(92,36),(139,16)]:
                cuts.append(cq.Workplane().box(17,10,h).edges('|Y').fillet(3).val().translate((x,s*44,z)))
        patch('chest_frame',shape('chest_frame').cut(*cuts).clean())
    # Restore 3 mm under each M2 bearing surface at the knee, same nominal thread engagement.
    for h in 'LR':
        k=h+'_thigh_cradle'
        pad=drilled(box(0,18.5,-71,30,1,9),1,[(x,18.5,-71) for x in [-10.25,10.25]],1.35,4)
        join(k,pad)
        for s in [-1,1]:
            patch(pair(h+'_M3_M2',s),bolt(1,19,1,29,s*10.25,6,1,1.85,1.25).rotate((0,0,0),(0,1,0),-90).translate((0,0,-100)))
    with (C/'fasteners.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fast[0].keys());writer.writeheader();writer.writerows(fast)
