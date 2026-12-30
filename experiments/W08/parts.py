"""B-rep parts in local link coordinates. Axes follow skeleton.py."""
from skeleton import *
import cadquery as cq
from functools import lru_cache
parts={}
INK='28282b';GRAPH='464548';IVORY='f6e6cf';PEARL='dac6aa';ORANGE='ed7928';GLASS='2c1810';AMBER='e79024'
def put(key,obj,body,color=IVORY,rho=.65,grams=None):
    assert key not in parts
    parts[key]=(body,obj,color,rho,grams)
def box(x,y,z,a,b,c,r=0):
    w=cq.Workplane().box(a,b,c)
    if r:w=w.edges('|Z').fillet(r)
    return w.val().translate((x,y,z))
def pin(x,y,z,i,r,l):
    u=axes[i]
    return cq.Solid.makeCylinder(r,l,tuple(np.array([x,y,z])-u*l/2),tuple(u))
def round_face(x,y,z,a,b,c,r,lip):
    w=cq.Workplane().box(a,b,c).edges('|X').fillet(r)
    if lip:w=w.edges('not |X').fillet(lip)
    return w.val().translate((x,y,z))
def ring(x,y,z,k,ro,ri,h):
    return pin(x,y,z,k,ro,h).cut(pin(x,y,z,k,ri,h+2))
def drilled(shape,k,holes,r=1.55,h=100):
    return shape.cut(*[pin(*pt,k,r,h) for pt in holes])
# Source dimensions and assumptions are separated in docs/interfaces.md.
# Output is +Y (pitch), +X (roll), +Z (neck). u runs from axis to cable end.
BOLT_CIRCLE=[(7,0),(0,7),(-7,0),(0,-7)]
def along(k,t,u=0,v=0):
    return [(t,u,v),(u,t,v),(u,v,t)][k]
def orient(s,direction,roll):
    if not direction:return s.rotate((0,0,0),(1,0,0),90)
    v=s.rotate((0,0,0),(0,1,0),-90*direction)
    return v.rotate((0,0,0),(0,0,1),-90) if roll else v
@lru_cache(None)
def motor(direction,roll=False,upper=False):
    length,width=(45.23,24.73) if upper else (45.22,24.72)
    h=12.5+length/2
    v=cq.Workplane().box(length,29,width).edges('|Y').fillet(1).val().translate((12.5,0,0))
    v=v.fuse(box((h+11.8)/2,0,0,h-11.8,32,width-1.2))
    # smooth nominal cylindrical engagement and thread envelopes
    for a,b,r in [(14.5,17.9,2.95),(-18.6,-14.5,3)]:
        v=v.fuse(pin(0,(a+b)/2,0,1,r,b-a))
    v=v.cut(pin(0,0,0,1,1.5,40))
    for u,side in [(29,1),(32.75,-1)]:
        v=drilled(v,1,[(u,side*15,d) for d in (-10.25,10.25)],1,6)
    return orient(v.clean(),direction,roll)
@lru_cache(None)
def hub(k,side):
    def cyl(t,r,h):return pin(*along(k,t),k,r,h)
    if side>0:
        v=cyl(18.25,9.975,2.5).fuse(cyl(16,4.5,2))
        v=v.cut(cyl(16.8,2.95,3.6),cyl(18.5,1.6,4))
    else:
        v=cyl(-17.35,9.975,2.1).fuse(cyl(-15.8,4.5,1)).cut(cyl(-17,3.025,6))
    return drilled(v,k,[along(k,side*18,u,z) for u,z in BOLT_CIRCLE],1.5,10)
@lru_cache(None)
def cheek(k,side,lo,hi,piv):
    x,y=(21*side,0) if k==0 else (0,21*side)
    a,b=(3,22) if k==0 else (22,3)
    w=cq.Workplane().box(a,b,hi-lo).edges('|X' if not k else '|Y').fillet(3).val().translate((x,y,(hi+lo)/2))
    for z in piv:
        if side<0:w=w.fuse(pin(*along(k,-18.95,0,z),k,10.4,1.1))
        w=w.cut(pin(x,y,z,k,4.35,8))
        w=drilled(w,k,[along(k,21*side,u,z+dz) for u,dz in BOLT_CIRCLE],1.7,9)
    return w
def pair(h,v):return h+('_a' if v>0 else '_b')
def sleeve(w,d,h,sz,slot=6):
    outer=box(0,0,0,w,d,h,11)
    inner=box(0,0,0,w-4,d-4,h+2,9)
    cut=box(w/2,0,0,10,slot,sz-slot)
    cut=cut.fuse(*[pin(w/2,0,v*(sz-slot)/2,0,slot/2,10) for v in (-1,1)])
    return outer.cut(inner).cut(cut)
def lower(h,sg):
    a,b,c,d,e=names[0 if sg==1 else 5:5 if sg==1 else 10]
    def add(k,*args,**kw):put(h+'_'+k,*args,**kw)
    for i,(frm,z,up,roll) in enumerate([(a,0,1,True),(b,0,-1,False),(b,-100,1,False),(c,-100,1,False),(e,0,-1,True)]):
        add('M'+str(i+1),motor(up,roll).translate((0,0,z)),frm,INK,grams=74.5)
    for v in (-1,1):
        def side(k,*args,**kw):add(pair(k,v),*args,**kw)
        for i,(frm,y,z,axis) in enumerate([('base',sg*33,0,0),(a,0,-38,1),(c,0,0,1),(d,0,0,1),(d,0,-38,0)]):
            side('hub'+str(i+1),hub(axis,v).translate((0,y,z)),frm,GRAPH,2.7)
        side('hip_fork',cheek(0,v,-11,39,(0,)).translate((0,33*sg,0)),'base',PEARL)
        side('pitch_fork',cheek(1,v,-49,10,(-38,)),a,GRAPH)
        side('knee_fork',drilled(cheek(1,v,-64,11,(0,)),1,[(0,0,-36),(0,0,-59)],1.7),c,GRAPH)
        side('ankle_fork',cheek(1,v,-29,11,(0,)),d,GRAPH)
        side('ankle_lug',cheek(0,v,-49,-10,(-38,)),d,GRAPH)
        side('hip_saddle',box(0,v*16.08,0,16,6.84,16),a,GRAPH)
        for key,frm,z in [('thigh_upper',b,-25),('thigh_lower',b,-75),('shin',c,-75)]:
            side(key+'_shim',box(v*12.83,0,z,.34,18,12),frm,PEARL)
        side('shoe_shim',box(0,v*12.83,-29,20,.34,10),e,GRAPH)
        side('thigh_rail',box(v*14.5,0,-50,3,24,64),b,PEARL)
        side('shin_rail',box(v*14.5,0,-65,3,24,34),c,PEARL)
        side('shoe_rail',box(-.5,v*14.5,-34,33,3,20),e,GRAPH)
    add('thigh_web',box(0,0,-50,26,30,26,3),b,INK,.43)
    add('shin_web',box(0,0,-52,26,39,21,2),c,INK,.43)
    add('ankle_web',box(0,0,-19,39,39,9,2),d,INK,.52)
    for key,frm,hh in [('thigh',b,55),('calf',c,52)]:
        add(key+'_cover',sleeve(48,52,hh,31).translate((0,0,-51)),frm,IVORY,1.04)
        add(key+'_pad',box(19,0,-55,6,14,18),frm,INK)
        add(key+'_pad2',box(-19,0,-55,6,14,18),frm,INK)
    add('sole',box(16,0,-60,112,56,8,9),e,INK,.65)
    add('footbed',box(16,0,-50,112,56,12,9).cut(box(16,0,-48,104,48,13,6)).fuse(box(0,0,-49.25,36,35,10.5,5)),e,PEARL,.6)
    toe=cq.Workplane().box(50,55,22).edges('|Z').fillet(12).edges('>Z').fillet(10).val().translate((46,0,-33))
    toe=toe.cut(box(46,0,-38,43,48,24,10))
    add('toe',toe,e,IVORY,.78)
    add('heel',box(-31,0,-35,17,50,18,7),e,IVORY,.52)
    add('heel_marker',box(-31,0,-24.5,13,34,3,4),e,ORANGE)
def arm(h,sg):
    a,b=h+'_shoulder',h+'_elbow'
    y=sg*106
    def add(key,*args,**kw):put(h+'_'+key,*args,**kw)
    add('shoulder_drive',motor(-1,False,True),a,INK,grams=55)
    add('elbow_drive',motor(1,False,True).translate((0,0,-90)),a,INK,grams=55)
    for v in (-1,1):
        def side(k,*args):add(pair(k,v),*args)
        side('shoulder_disc',hub(1,v).translate((0,y,137)),'base',GRAPH,2.7)
        side('shoulder_cheek',cheek(1,v,-11,13,(0,)).translate((0,y,137)),'base',PEARL)
        side('arm_rail',box(v*14.125,0,-45,2.75,24,52),a,GRAPH)
        for k,z in enumerate([-25,-65]):
            side('arm_seat'+str(k),box(v*12.7075,0,z,.085,18,10),a,INK)
        side('elbow_disc',hub(1,v),b,GRAPH,2.7)
        side('elbow_cheek',cheek(1,v,-48,11,(0,)),b,GRAPH)
    add('arm_web',box(0,0,-45,25.5,31,14,2),a,GRAPH)
    add('upper_sleeve',sleeve(42,46,40,25).translate((0,0,-45)),a,IVORY,1.)
    add('arm_liner',box(17.25,0,-45,3.5,12,18),a,INK)
    add('fore_web',box(0,0,-47,32,39,34,6),b,GRAPH,.39)
    add('fore_sleeve',sleeve(44,50,54,32).translate((0,0,-48)),b,IVORY,1.)
    add('fore_liner',box(18,0,-47,4,14,25),b,INK)
    add('wrist',pin(0,0,-74,2,13,20),b,GRAPH)
    add('palm',box(0,0,-91,27,30,14,6),b,INK)
    for v in (-1,1):
        add(pair('finger',v),round_face(v*10,0,-107,11,22,18,7,3),b,IVORY)
        add(pair('tip',v),round_face(v*7.5,0,-120,12,20,8,3,2),b,IVORY)
    add('shoulder_bridge',box(0,sg*88.25,152.5,24,80.5,5,4),'base',IVORY)
def chest():
    def ramp(off):
        z0,z1=65+off,155-off
        p,q=48-.68*off,76-1.36*off
        return cq.Workplane('YZ').polyline([(-p,z0),(p,z0),(q,z1),(-q,z1)]).close().extrude(43-off,both=True).edges('|X').fillet(10-off).edges('not |X').fillet(9-off).val()
    shell=ramp(0).cut(ramp(2.4))
    shell=shell.cut(box(12,0,153,48,28,16))
    for v in (-1,1):shell=shell.cut(box(0,v*88.25,152.5,24,80.5,5,4))
    shell=shell.cut(round_face(42,0,141,10,24,5,2,0))
    shell=drilled(shell,0,[(43,17+4.6*i,81+4.6*j) for i in range(5) for j in range(4)],1.15,10)
    def segment(x,w):return shell.intersect(box(x,0,110,w,220,110))
    bib=segment(39,16)
    put('orange_bib',bib.intersect(box(35,0,92,50,180,80)),'base',ORANGE,1.03)
    put('chest_yoke',bib.intersect(box(35,0,146,50,180,28)),'base',IVORY,1.03)
    put('chest_frame',segment(0,62),'base',IVORY,.85)
    put('service_hatch',segment(-39,16),'base',PEARL,.95)
    put('inner_spine',box(-3,0,99.7,4,78,64.6).cut(pin(0,0,132,2,4,8)),'base',GRAPH,.7)
    put('battery',box(-20,0,98,30,72,48,3),'base','324047',grams=172)
    put('computer',box(6,0,99,14,80,53),'base','25615a',grams=89)
    put('neck_mount',box(0,0,133,76,95,2,4).cut(pin(0,0,132,2,4,8),box(15,0,133,8,20,6)),'base',GRAPH,.65)
    put('neck_motor',motor(0,False,True).translate((0,0,150)),'base',INK,grams=55)
    put('neck_hub',hub(2,1).translate((0,0,-20)),'neck',GRAPH,2.7)
    put('neck_riser',drilled(ring(0,0,4.25,2,23,4.35,9.5),2,[(x,y,0) for x,y in BOLT_CIRCLE],1.7),'neck',INK)
    put('pelvis',box(0,0,47,62,119,16,11),'base',IVORY,.4)
    put('waist',pin(0,0,60,2,30,10),'base',GRAPH,.47)
def head():
    outer=round_face(0,0,55,85,172,92,42,15)
    inner=round_face(0,0,55,80.6,167.6,87.6,39.8,12.8)
    skin=outer.cut(inner)
    skin=drilled(skin,0,[(42,i*40,56) for i in (-1,1)],18,12)
    skin=drilled(skin,0,[(42,-34,24),(42,-41,28)],1.8,12)
    for z in [47,56,65]:
        skin=skin.cut(box(5,-84,z,19,13,4,1.8))
    put('face',skin.intersect(box(28,0,55,44,200,120)),'neck',IVORY,1.02)
    put('back',skin.intersect(box(-24,0,55,60,200,120)),'neck',IVORY,1.02)
    for v in (-1,1):
        y=40*v
        put(pair('rim',v),ring(39,y,56,0,18,16.4,9),'neck',GRAPH,1.02)
        put(pair('iris',v),ring(40,y,56,0,16.4,14.9,8),'neck',AMBER,1.08)
        lens=cq.Solid.makeSphere(19,(31.5,y,56),angleDegrees1=-90,angleDegrees2=90).intersect(box(52,y,56,17,36,36))
        put(pair('optic',v),pin(40,y,56,0,14.9,7).fuse(lens),'neck',GLASS,grams=14)
        put(pair('camera',v),box(26,y,56,17,25,25,3).fuse(pin(35.5,y,56,0,10,2)),'neck','294944',grams=10)
def make():
    parts.clear()
    for h,sg in [('L',1),('R',-1)]:
        lower(h,sg);arm(h,sg)
    chest();head();fasten();interfaces();clearance();load_path();revision()
    return parts

def fasten():
    def update(k,shape):
        b,_,color,rho,grams=parts[k]
        parts[k]=(b,shape,color,rho,grams)
    plate=parts['pelvis'][1]
    for h,sg in [('L',1),('R',-1)]:
        for v in [-1,1]:
            # Vertical cheek return and counterbored bridge plate. Smooth nominal hardware.
            k=h+'_'+pair('hip_fork',v)
            lug=box(v*25.5,sg*33,34,12,22,10,2)
            bracket=parts[k][1].fuse(lug).clean()
            a=[(v*25.5,sg*33+u*5.5,43) for u in [-1,1]]
            update(k,drilled(bracket,2,a,1.25))
            plate=drilled(plate,2,a,1.45)
            for j,(x,y,z) in enumerate(a):
                plate=plate.cut(pin(x,y,54,2,2.75,4))
                bolt=pin(x,y,41,2,1.25,22).fuse(pin(x,y,53.2,2,2.45,2.4))
                put(k+'_bolt'+str(j),bolt,'base',GRAPH,grams=1.15)
        # The skeletal frame and cover remain print parts. No metal body fairing.
        cap=cq.Workplane().box(34,56,12).edges('|Z').fillet(11).edges('>Z').fillet(9).val().translate((0,sg*105,161))
        put(h+'_shoulder_cap',cap,'base',IVORY,.39)
    update('pelvis',plate)
    skirt=box(0,0,31,68,126,46,14).cut(box(0,0,31,63.6,121.6,50,12))
    for v in [-1,1]:
        skirt=skirt.fuse(box(31.4*v,0,47,.8,80,10))
    put('hip_shroud',skirt,'base',IVORY,.92)

BRASS='be7c37'
def patch(k,x):
    b,_,color,rho,grams=parts[k];parts[k]=(b,x,color,rho,grams)
@lru_cache(None)
def bolt(k,t,side,u,v,length=5,rad=1.5,hr=2.65,hh=1.7):
    def section(t,r,l):return pin(*along(k,t,u,v),k,r,l)
    shaft=section(t-side*length/2,rad,length)
    head=section(t+side*hh/2,hr,hh)
    return shaft.fuse(head).cut(section(t+side*hh,hr*.42,hh)).clean()
def axle(tag,body,other,k,xyz,rear=True):
    for s in ([1,-1] if rear else [1]):
        def add(name,shape,link=body):
            put(tag+('_out_' if s>0 else '_rear_')+name,shape.translate(xyz if link==body else (0,0,{'knee':-100,'pitch':-100,'elbow':-90}.get(tag.split('_')[-1],0))),link,BRASS,7.8)
        for i,(u,v) in enumerate(BOLT_CIRCLE):
            add('M3_'+str(i),bolt(k,s*22.5,s,u,v,5 if s>0 else 6))
        add('keeper',bolt(k,19.5 if s>0 else -18.6,s,0,0,6,1.5,3.85,1.6),body if s>0 else other)
def interfaces():
    for h,sg in [('L',1),('R',-1)]:
        a,b,c,d,e=[h+'_'+j for j in ['hip_roll','hip_pitch','knee','ankle_pitch','ankle_roll']]
        u,v=h+'_shoulder',h+'_elbow'
        for name,body,other,k,xyz in [
          ('roll','base',a,0,(0,33*sg,0)),('thigh',a,b,1,(0,0,-38)),
          ('knee',c,b,1,(0,0,0)),('pitch',d,c,1,(0,0,0)),('foot',d,e,0,(0,0,-38)),
          ('shoulder','base',u,1,(0,106*sg,137)),('elbow',v,u,1,(0,0,0))]:
            axle(h+'_'+name,body,other,k,xyz)
        for tag,body,z0,sign,roll in [('M1',a,0,1,True),('M2',b,0,-1,False),('M3',b,-100,1,False),('M4',c,-100,1,False),('M5',e,0,-1,True),('shoulder',u,0,-1,False),('elbow',u,-90,1,False)]:
            def place(s):return orient(s,sign,roll).translate((0,0,z0))
            def add(t,s,col=GRAPH,dens=.78):put(h+'_'+tag+'_'+t,place(s),body,col,dens)
            # removable front ears. One pair of provisional M2 holes per motor.
            bar=drilled(box(29,17,0,9,2,32),1,[(29,17,dz) for dz in [-10.25,10.25]],1.35,6)
            if tag!='M5':
                for w in [-1,1]:
                    if tag=='M1':foot=box(18,12,14*w,22,8,3)
                    else:foot=box(29,14,14*w,9,4,3)
                    bar=bar.fuse(foot)
            add('tie',bar.clean())
            for w in [-1,1]:
                add(pair('M2',w),bolt(1,18,1,29,w*10.25,5,1,1.85,1.25),BRASS,7.8)
                # seated connector envelope, does not include flexible lead
                add(pair('plug',w),box(15,-19.5,w*4.5,5.8,7,8.5),'327179',1.05)
    axle('neck','neck','base',2,(0,0,-20),False)
    patch('neck_riser',drilled(parts['neck_riser'][1],2,[(x,y,8) for x,y in BOLT_CIRCLE],2.9,11))
    put('neck_plug',box(15,0,130.5,5.8,17.5,7),'base','327179',1.05)

def clearance():
    # Clip the back plates around the Ø19.95 idler, preserving the bridge side.
    for h,sg in [('L',1),('R',-1)]:
        for tag,z,sign in [('pitch_fork',-38,-1),('knee_fork',0,1),('ankle_fork',0,1),('elbow_cheek',0,1)]:
            k=h+'_'+tag+'_b'
            tool=box(0,-21,z+sign*8,26,9,16).cut(pin(0,-21,z,1,10.65,16))
            patch(k,parts[k][1].cut(tool).clean())
        k=h+'_hip_fork_b'
        y=33*sg
        frame=box(-21,y,13,3,38,26)
        frame=cq.Workplane(obj=frame).edges('|X').fillet(3).val()
        tool=box(-21,y,14,9,30,15).cut(pin(-21,y,0,0,11.3,16))
        patch(k,parts[k][1].fuse(frame).cut(tool).clean())
        k=h+'_hip_fork_b'
        patch(k,drilled(parts[k][1].cut(pin(-21,y,0,0,4.35,8)),0,[(-21,y+u,z) for u,z in BOLT_CIRCLE],1.7,10))
        for tag,axis,z,sgn in [('shoulder_cheek_b',1,137,-1),('ankle_lug_b',0,-38,-1)]:
            k=h+'_'+tag
            o=(0,sg*106-21,z) if axis==1 else (-21,0,z)
            cutter=box(o[0],o[1],z-8,28,28,16).cut(pin(*o,axis,10.65,40))
            patch(k,parts[k][1].cut(cutter).clean())
        k=h+'_ankle_web'
        patch(k,parts[k][1].cut(pin(0,0,0,1,16.7,35)))
        k=h+'_shoulder_bridge'
        patch(k,parts[k][1].cut(pin(0,106*sg,137,1,16.7,35)))

def load_path():
    # Unify formerly face-touching rail, seat and tie geometry. Open on the plug side.
    for h in 'LR':
        def key(n):return h+'_'+n
        def merge(label,items):
            group=[parts.pop(key(i)) for i in items]
            assert len(set(t[0] for t in group))==1
            result=group[0][1].fuse(*[t[1] for t in group[1:]]).clean()
            assert len(result.Solids())==1,(label,len(result.Solids()))
            put(key(label),result,group[0][0],GRAPH,.68)
        def pairs(*seq):return [n+t for n in seq for t in ['_a','_b']]
        merge('thigh_cradle',['thigh_web','M2_tie','M3_tie']+pairs('thigh_upper_shim','thigh_lower_shim','thigh_rail'))
        merge('shin_cradle',['shin_web','M4_tie']+pairs('shin_shim','shin_rail'))
        merge('foot_cradle',['M5_tie']+pairs('shoe_shim','shoe_rail'))
        merge('arm_cradle',['arm_web','elbow_tie','shoulder_tie']+pairs('arm_rail','arm_seat0','arm_seat1'))
        merge('roll_cradle',['M1_tie']+pairs('hip_saddle'))
        cradle=parts[key('shin_cradle')][1]
        cover=parts[key('calf_cover')][1]
        for v in [-1,1]:
            cradle=cradle.fuse(box(0,14.75*v,-36.5,18,9.5,12,1.8)).clean()
            k=key(pair('knee_fork',v))
            rib=box(0,v*23,-47.5,16,1,33)
            rib=cq.Workplane(obj=rib).edges('|Y').fillet(3).val()
            patch(k,drilled(parts[k][1].fuse(rib),1,[(0,0,-36),(0,0,-59)],1.7).clean())
        for z in [-36,-59]:
            cover=cover.cut(pin(0,0,z,1,3.65,70))
            for v in [1,-1]:
                tag=pair('k'+str(-z),v)
                cradle=cradle.cut(pin(0,v*17,z,1,2.3,5),pin(0,v*13,z,1,1.7,4))
                put(key(tag+'_insert'),ring(0,v*17,z,1,2.3,1.5,5),key('knee'),BRASS,8.4)
                put(key(tag+'_bolt'),bolt(1,23.5*v,v,0,z,10),key('knee'),GRAPH,7.8)
        patch(key('shin_cradle'),cradle)
        patch(key('calf_cover'),cover)
        # Captive neck bosses and the rear service window are distinct from cable geometry.
        for part in ['calf_cover','thigh_cover']:
            t=key(part);shell=parts[t][1]
            # Break sleeve along the back for cable inspection.
            patch(t,shell.cut(box(0,-25,-51,9,8,65)))
    k='neck_mount';shape=parts[k][1]
    for v in [-1,1]:
        shape=shape.cut(pin(32.75,10.25*v,133,2,1.2,6))
        put(pair('neck_M2',v),bolt(2,132,-1,32.75,10.25*v,5,1,1.85,1.25),'base',BRASS,7.8)
    patch(k,shape)

# W06. The installed screw envelopes do not define thread tap/drill dimensions.
hardware=[]
def shape(k):return parts[k][1]
def join(k,*pieces):patch(k,shape(k).fuse(*pieces).clean())
def seat(k,axis,sign,uv,top,length,loose,root,d=2,head=1.3,diam=3.8):
    # top is a signed coordinate. Model shank and a recessed drive face.
    u,v=uv
    shaft=pin(*along(axis,top-sign*length/2,u,v),axis,d/2,length)
    clearance=pin(*along(axis,top-sign*(length/2-.4),u,v),axis,d/2+.2,length+.8)
    for part in loose:patch(part,shape(part).cut(clearance))
    patch(root,shape(root).cut(shaft))
    part=bolt(axis,top,sign,u,v,length,d/2,diam/2,head)
    put(k,part,parts[root][0],INK,7.8)
    hardware.append([k,root,'+'.join(loose),d,length,'XYZ'[axis],sign,*along(axis,top,u,v),diam,head])
def split(k):
    b,obj,col,rho,grams=parts.pop(k)
    for v in [-1,1]:
        piece=obj.intersect(box(150*v,0,0,300,550,700))
        put(pair(k,v),piece,b,col,rho,grams)
def revision():
    hardware.clear()
    for h,sg in [('L',1),('R',-1)]:
        def key(n):return h+'_'+n
        # Two orthogonal forks bolt radially into a common ankle cross member.
        # Opposing hip pitch ears bolt into the single roll cradle.
        for side in [-1,1]:
            for n in [-1,1]:
                for name,axis,target,z,pitch,length in [('ankle_fork',1,'ankle_web',-19,6,10),('ankle_lug',0,'ankle_web',-19,6,10),('pitch_fork',1,'roll_cradle',0,4.5,8)]:
                    plate=key(pair(name,side))
                    seat(pair(plate+'_tie',n),axis,side,(pitch*n,z),side*22.5,length,[plate],key(target),2.5,1.6,4.4)
        # Cross shoulder support, clamped cap and independent hanging cheeks.
        br=key('shoulder_bridge');cap=key('shoulder_cap')
        join(br,box(0,sg*126,152.5,22,9,5,2))
        for side in [-1,1]:
            cheekname=key(pair('shoulder_cheek',side))
            y=sg*106+side*21
            for j in [-1,1]:
                x=5*j
                patch(cap,shape(cap).cut(pin(x,y,166,2,2.35,12)))
                seat(pair(cheekname+'_strap',j),2,1,(x,y),160,14,[br,cap],cheekname)
        # Bridge foundation attached to a rib running through the side of the chest.
        y=sg*57
        tower=box(0,y,136,21,10,28,2)
        join('chest_frame',tower,box(0,sg*49,127,21,11,8))
        for j in [-1,1]:
            seat(key(pair('bridge_mount',j)),2,1,(j*6,y),155,12,[br],'chest_frame',2.5,1.6,4.4)
        # Removable leg and arm covers. Separate forward and rear halves.
        for panel,root,z,r,mid in [('thigh_cover','thigh_cradle',-50,24,16),('calf_cover','shin_cradle',-52,24,16),('upper_sleeve','arm_cradle',-45,21,15.5),('fore_sleeve','fore_web',-47,22,16)]:
            for tag in {'thigh_cover':['thigh_pad','thigh_pad2'],'calf_cover':['calf_pad','calf_pad2'],'upper_sleeve':['arm_liner'],'fore_sleeve':['fore_liner']}[panel]:parts.pop(key(tag))
            split(key(panel))
            for v in [-1,1]:
                k=key(pair(panel,v))
                pad=box(v*(mid+r-2)/2,0,z,r-2-mid,18,10,1)
                join(key(root),pad)
                for w in [-1,1]:
                    seat(pair(k+'_shell',w),0,v,(w*6.2,z),v*r,8 if r==24 else 6,[k],key(root))
        # Countersunk access from under the replaceable sole.
        for feature,x,z1,z2 in [('heel',-31,-59,-39),('toe',59,-59,-29),('foot_cradle',0,-59,-39)]:
            target=key(feature)
            for v in [-1,1]:
                y=v*(14.5 if feature=='foot_cradle' else 12)
                if feature=='toe':join(target,pin(x,y,-35,2,3.9,18))
                if feature!='foot_cradle':
                    insert=pin(x,y,-49.5,2,4,11)
                    join(key('footbed'),insert)
                patch(key('sole'),shape(key('sole')).cut(pin(x,y,-62,2,2.45,6)))
                seat(pair(target+'_stud',v),2,-1,(x,y),z1,z2-z1,[key('sole'),key('footbed')],target)
        # Rear marker is now a single printable part of the heel.
        join(key('heel'),parts.pop(key('heel_marker'))[1])
    # Structural ribs tie the chest, access panels and shoulder bridge together.
    for side in [-1,1]:
        y=side*44
        join('chest_frame',box(0,y,110,60,7,86,1))
        for d in [-1,1]:
            for z in [100,141]:
                part=('orange_bib' if z<132 else 'chest_yoke') if d>0 else 'service_hatch'
                # Pilot sleeve on the fixed side locates in a recessed shell boss.
                join('chest_frame',pin(28*d,y,z,0,3.4,6))
                join(part,pin(36*d,y,z,0,3.65,10))
                seat(pair(part+'_'+str(z),side),0,d,(y,z),d*43,18,[part],'chest_frame')
    patch('chest_frame',shape('chest_frame').cut(shape('neck_mount')))
    # Rear clamping screws use recessed seats instead of long bolts across the head.
    for s in [-1,1]:
        y=24*s
        for z in [26,84]:
            join('face',pin(23.5,y,z,0,3.6,35))
            join('back',pin(-17.5,y,z,0,4.1,47))
            patch('back',shape('back').cut(pin(-25,y,z,0,2.6,42)))
            seat(pair('head_'+str(z),s),0,-1,(y,z),-4,16,['back'],'face')
    # Head base restrained to the rear half away from the horn bolt circle.
    for s in [-1,1]:
        seat(pair('head_base',s),2,1,(-11,s*11),11.2,8,['back'],'neck_riser')
        seat(pair('head_front',s),2,1,(14,s*9),11.2,8,['face'],'neck_riser')
    split('hip_shroud')
    for side in [-1,1]:
        for w in [-1,1]:
            k=pair('hip_shroud',side)
            seat(pair(k+'_shell',w),0,side,(w*14,47),side*34,10,[k],'pelvis')
    # Shared wire feed-through in the waist and pelvis.
    for k in ['pelvis','waist','chest_frame']:
        patch(k,shape(k).cut(pin(9,0,60,2,5,48)))
    for v in [-1,1]:
        for w in [-1,1]:
            x,y=18*v,16*w
            patch('pelvis',shape('pelvis').cut(pin(x,y,40,2,2.65,6)))
            join('chest_frame',pin(x,y,69,2,3.6,8))
            seat(pair(pair('waist_lock',v),w),2,-1,(x,y),43,28,['pelvis','waist'],'chest_frame',2.5,1.6,4.4)
    for s in [-1,1]:
        patch('pelvis',shape('pelvis').cut(pin(0,30*s,47,2,4,22)))
        patch('waist',shape('waist').cut(pin(0,25*s,60,2,4,14)))
        patch('chest_frame',shape('chest_frame').cut(pin(0,25*s,66,2,4,7)))
        patch('inner_spine',shape('inner_spine').cut(pin(0,25*s,69,2,4,9)))
        patch('chest_frame',shape('chest_frame').cut(pin(-7,44*s,119,1,3.6,18)))
    patch('back',shape('back').cut(pin(-15,0,10,2,3.2,6)))
    patch('neck_riser',shape('neck_riser').cut(pin(-15,0,4,2,3.2,15)))
    with (C/'fasteners.csv').open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow('id anchor clamped nominal_mm length_mm axis sign x y z head_d head_h'.split());writer.writerows(hardware)
