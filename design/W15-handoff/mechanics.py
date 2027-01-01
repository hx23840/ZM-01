"""Export the coordinates and link inertias of the actual nominal simulation."""
from audit import *
import xml.etree.ElementTree as ET
def main():
    src=EXP/'W12/model'
    parts=json.loads((src/'parts.json').read_text())
    xml=ET.parse(src/'flat.xml')
    cases=read(EXP/'W13/model/case_fasteners.csv')
    env=read(HERE/'axes-124.csv')
    rows=[];joints=[]
    for body in xml.findall('.//body'):
        label=body.attrib['name']
        m=body.find('inertial').attrib
        group=[x for x in parts if x['link']==label]
        row=dict(link=label,solids=len(group),model_kg=m['mass'],solid_kg=sum(r['g'] for r in group)/1000)
        for key,names in [('pos','com_x_m com_y_m com_z_m'),('fullinertia','Ixx Iyy Izz Ixy Ixz Iyz')]:
            row.update(zip(names.split(),m[key].split(),strict=True))
        rows.append(row)
        for child in body.findall('body'):
            name=child.attrib['name']
            j=child.find('joint').attrib
            ids=[x for x in cases if x['axis']==name]
            assert len(ids)==2 and all(x['model']==next(e['model'] for e in env if e['joint']==name) for x in ids)
            joints.append(dict(joint=name,parent=label,parent_offset_xyz_mm=' '.join(str(round(float(v)*1000,5)) for v in child.attrib['pos'].split()),
                           axis_local=j['axis'],range_deg=j['range'],model=ids[0]['model'],support=ids[0]['support'],
                           screws=' '.join(r['cad_id'] for r in ids),physical_fit='MISSING'))
    mass=sum(float(x['model_kg']) for x in rows)
    assert len(rows)==16 and len(joints)==15 and sum(x['solids'] for x in rows)==481
    assert abs(mass-json.loads((HERE/'T02.json').read_text())['kg'])<1e-7
    out('bodies.csv',rows);out('interfaces.csv',joints)
    print('Mass',mass,'solid sum',sum(x['solid_kg'] for x in rows))
if __name__=='__main__':main()
