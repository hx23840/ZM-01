"""Service ports. Housing bores receive the free cable, not a pre-attached plug."""
from parts import *
def update_ports():
    for s in [-1,1]:
        patch('service_hatch',shape('service_hatch').cut(pin(-38,38*s,81,0,3.6,24)))
        patch('chest_frame',shape('chest_frame').cut(pin(-7,s*60,119,1,3.6,34)))
        patch('inner_spine',shape('inner_spine').cut(pin(-3,38*s,119,0,3.25,12),pin(-3,38*s,81,0,3.25,12)))
    for k in ['neck_mount','chest_frame']:
        patch(k,shape(k).cut(pin(24,24,144,2,3.6,36)))
    # Route clear of the central screw bosses.
    patch('neck_riser',shape('neck_riser').cut(pin(-15,0,3,2,3.4,16)))
def apply():
    update_ports()
    for v in [-1,1]:
        patch('neck_mount',shape('neck_mount').cut(pin(32.75,10.25*v,133,2,1.35,6)))
    for s in [-1,1]:
        patch('inner_spine',shape('inner_spine').cut(pin(-3,s*31,70,0,2.65,12),pin(-3,s*31,128.5,0,2.55,12)))
        patch('hip_shroud_b',shape('hip_shroud_b').cut(box(-33,s*33,16,9,30,14,2)))
    patch('inner_spine',shape('inner_spine').cut(pin(-3,-18,70,0,2.6,12)))
    from day4 import update
    update()
