"""D01: build from the archived v3 stance model. Authoring units mm, g."""
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np
import mujoco as mj

ROOT=Path(__file__).resolve().parent
E=ET.SubElement
IVORY='.92 .86 .74 1'
ORANGE='.97 .43 .09 1'
RUBBER='.13 .15 .17 1'
GREEN='.09 .58 .48 1'

def mm(xs):
    return ' '.join(f'{v/1000:.8g}' for v in xs)

def geom(b,name,pos,dims,grams,color=IVORY,kind='box',**extras):
    return E(b,'geom',name=name,type=kind,pos=mm(pos),size=mm(np.array(dims)/2),
             mass=str(grams/1000),rgba=color,**extras)

def build(load=35, offset=32, export=False, round_tire=False, stiff=False, step=.0005):
    doc=ET.parse(ROOT/'base.xml')
    root=doc.getroot()
    root.set('model','ZM-01 D01 contact test')
    root.find('option').set('timestep',str(step))
    act=root.find('actuator')
    pelvis=root.find(".//body[@name='pelvis']")
    # Initial neutral pose is 12 mm higher than the old one (longer new shoes).
    pelvis.set('pos','0 0 .235')
    head=pelvis.find("body[@name='sensor_head']")
    head.attrib.pop('euler')
    for g in list(head):
        head.remove(g)
    geom(head,'Crown',(-2,0,31),(76,118,66),99)
    for s,y in [('L',28),('R',-28)]:
        for i,(x,diam,col) in enumerate([(36,26,RUBBER),(38,22,ORANGE),(39,19,'.08 .06 .05 1')]):
            geom(head,s+'Lens'+str(i),(x,y,30),(diam,2),0,col,'cylinder',zaxis='1 0 0',contype='0',conaffinity='0')
    for g in pelvis.iter('geom'):
        if g.get('rgba','').startswith('0.30588235'):
            g.set('rgba',IVORY)
    for s in 'LR':
        f=pelvis.find(f".//body[@name='{s}Foot']")
        # Retain the ankle servo and hub; remove previous plate, tread and cosmetic sides.
        for g in list(f.findall('geom')):
            if g.get('type')=='box' and g.get('pos')!='0 0 0':
                f.remove(g)
        for i,y in enumerate((-22,22)):
            geom(f,s+'Beam'+str(i),(6,y,-16),(96,10,8),13)
        geom(f,s+'Bridge',(6,0,-16),(38,34,8),16)
        geom(f,s+'Toe',(39,0,-9),(29,34,9),10)
        # Passive swivel caster. Vertical steering axis is 3 mm ahead of the wheel.
        caster=E(f,'body',name=s+'Caster',pos=mm((43,0,-14)))
        E(caster,'joint',name=s+'Yaw',axis='0 0 1',damping='.00008',armature='.000001')
        geom(caster,s+'Fork',(-1,0,0),(8,10,1),3,RUBBER)
        roller=E(caster,'body',name=s+'Roller',pos=mm((-3,0,-9)))
        E(roller,'joint',name=s+'Free',axis='0 1 0',damping='.000008',armature='.0000002')
        geom(roller,s+'Front',(0,0,0),(16,8),7,RUBBER,'cylinder',zaxis='0 1 0')
        if round_tire in ('both','front'):
            tire=roller.find("geom")
            tire.attrib.pop("zaxis")
            tire.attrib.update(type="sphere",size=".008")
        wheel=E(f,'body',name=s+'Motor',pos=mm((-28,0,-19)))
        E(wheel,'joint',axis='0 1 0',name=s+'Axle',armature='0.000005',damping='.00008')
        geom(wheel,s+'Tire',(0,0,0),(24,14),23,RUBBER,'cylinder',zaxis='0 1 0')
        if round_tire in ('both','rear'):
            tire=wheel.find('geom')
            tire.attrib.pop('zaxis')
            tire.attrib.update(type='sphere',size='.012')
        E(act,'velocity',name=s+'Drive',joint=s+'Axle',kv='.012',forcerange='-.04 .04')
        pad=E(f,'body',name=s+'Shoe')
        E(pad,'joint',name=s+'Slide',type='slide',axis='0 0 1',range='0 .006',armature='.055',damping='1')
        for i,y in enumerate((-23,23)):
            geom(pad,s+'Pad'+str(i),(6,y,-31),(96,10,6),9,GREEN)
        E(act,'position',name=s+'Lift',joint=s+'Slide',kp='28000',kv='66',forcerange='-25 25',ctrlrange='0 .006')
    geom(pelvis,'Bracket',(-29-offset/2,0,25),(8+offset,44,8),22,RUBBER)
    tray=E(pelvis,'body',name='Rack',pos=mm((-36-offset,0,30)))
    E(tray,'joint',name='Pivot',axis='0 -1 0',range='0 90',armature='.00014',damping='.002')
    geom(tray,'Tray',(0,0,42),(4,78,80),30,IVORY)
    if load:
        # Includes propeller guards, feet and cells; conservative rectangular envelope.
        geom(tray,'Pod',(14,0,42),(24,74,74),load,ORANGE)
    E(act,'position',name='Deploy',joint='Pivot',kp='15',kv='.109',forcerange='-.14 .14',
      ctrlrange='0 1.570796327')
    if stiff:
        for side in 'LR':
            root.find(f".//joint[@name='{side}Slide']").set('armature','.003')
            act.find(f"position[@name='{side}Lift']").attrib.update(kp='70000',kv='55')
    ET.indent(doc)
    if export:
        doc.write(ROOT/'D01.xml')
    return mj.MjModel.from_xml_string(ET.tostring(root,encoding='unicode'))

def initial(m):
    d=mj.MjData(m)
    d.qpos[:7]=[0,0,.228,1,0,0,0]
    a=np.arccos((194-62)/146)
    for s in 'LR':
        for key,v in [('HipPitch',-a),('Knee',2*a),('AnklePitch',-a)]:
            d.joint(s+key).qpos[0]=v
            d.actuator(s+key).ctrl[0]=v
    mj.mj_forward(m,d)
    return d
