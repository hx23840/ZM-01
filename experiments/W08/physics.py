"""Create MJCF from CAD part properties, in SI. W01 supplies only the gait state machine."""
from skeleton import *
import xml.etree.ElementTree as et
def fmt(a):return ' '.join(f'{v:.11g}' for v in a)
def mm(a):return fmt(np.asarray(a)/1000)
def matrix(table):
    result={}
    for b in ['base']+names:
        rows=[x for x in table if x['link']==b]
        mass=sum(x['g'] for x in rows)
        com=sum(np.array(x['com'])*x['g'] for x in rows)/mass
        A=np.zeros((3,3))
        for x in rows:
            r=x['com']-com
            A+=np.array(x['I'])+x['g']*(r@r*np.eye(3)-np.outer(r,r))
        assert min(np.linalg.eigvalsh(A))>0
        result[b]=dict(kg=mass*.001,com_m=(com*.001).tolist(),inertia_kg_m2=(A*1e-9).tolist())
    return result
def config(visual=False,lower='3250',mode='flat',extra=0,mu=.8,xoff=0,ridge_x=135,height=1,width=10,centers=None):
    parts=json.loads((M/'parts.json').read_text())
    for x in parts:
        if x['part'][1:3]=='_M' and lower=='C018':
            x['I']=(np.array(x['I'])*55/x['g']).tolist();x['g']=55.
        if x['part']=='battery':x['com'][0]+=xoff
    if extra:parts.append(dict(g=extra,com=[0,0,105],I=(np.diag([800,650,650])*extra).tolist(),link='base',part='payload'))
    # Split lead mass between termini. This approximates a flexible loom without
    # adding fictitious joints, cable stiffness or forces to the dynamics model.
    from routes import wiring
    leads=json.loads((M/'wire_estimate.json').read_text())
    for net,(dia,points) in wiring().items():
        g=leads[net]['grams']/2
        for link,pos in [points[0],points[-1]]:
            parts.append(dict(part='wire',link=link,com=pos,g=g,I=np.eye(3)*g*4))
    bodies=matrix(parts)
    E=et.SubElement
    root=et.Element('mujoco',model='ZM-01 • W08')
    E(root,'compiler',angle='degree',inertiafromgeom='false',autolimits='true')
    E(root,'option',timestep='.001',integrator='implicitfast',cone='elliptic',gravity='0 0 -9.81')
    default=E(root,'default')
    E(default,'joint',damping='.07',armature='.003')
    E(default,'geom',friction=f'{mu} .002 .0001',solref='.006 1',contype='1',conaffinity='3',group='3')
    asset=E(root,'asset')
    world=E(root,'worldbody')
    terrain=E(world,'geom',name='floor',type='plane',size='0 0 .1',contype='2',conaffinity='1',group='0')
    if mode=='ridge':
        for i,center in enumerate(centers or [ridge_x]):
            E(world,'geom',name='ridge'+(str(i) if i else ''),type='box',size=mm([width/2,200,height/2]),pos=mm([center,0,height/2]),group='0',contype='2',conaffinity='1')
    if visual:
        vis=E(root,'visual')
        E(vis,'global',offwidth='1600',offheight='1200')
        E(vis,'quality',offsamples='4',shadowsize='2048')
        E(vis,'headlight',ambient='.47 .45 .43',diffuse='.46 .46 .45',specular='.14 .14 .14')
        E(vis,'rgba',haze='.81 .80 .77 1')
        E(asset,'texture',type='skybox',builtin='gradient',rgb1='.36 .43 .48',rgb2='.85 .83 .79',width='256',height='256')
        E(asset,'texture',type='2d',name='floor_tex',builtin='checker',rgb1='.67 .68 .66',rgb2='.59 .61 .60',width='512',height='512')
        E(asset,'material',name='matfloor',texture='floor_tex',texrepeat='5 5',texuniform='true',specular='.05')
        terrain.set('material','matfloor')
        E(world,'light',type='directional',dir='-.55 .4 -1',pos='.5 -.5 .9',diffuse='.51 .49 .47')
        E(world,'light',type='directional',dir='.65 -.5 -.35',pos='-.55 .5 .9',diffuse='.27 .28 .29',castshadow='false')
    base=E(world,'body',name='base',pos='0 0 .32')
    E(base,'freejoint')
    E(base,'site',name='imu',size='.001',rgba='0 0 0 0')
    links={'base':base};act=E(root,'actuator')
    for i,(n,b,xyz,k,lim) in enumerate(J):
        link=E(links[b],'body',name=n,pos=mm(xyz));links[n]=link
        E(link,'joint',name=n,axis=fmt(axes[k]),range=fmt(lim))
        limit=(16 if i<10 and lower=='3250' else 10)*.0980665
        E(act,'position',joint=n,name=n+'_drive',kp='55',kv='1.5',forcerange=fmt([-limit,limit]))
    for b,link in links.items():
        dat=bodies[b];I=np.array(dat['inertia_kg_m2'])
        E(link,'inertial',mass=str(dat['kg']),pos=fmt(dat['com_m']),fullinertia=fmt([*I.diagonal(),I[0,1],I[0,2],I[1,2]]))
    if visual:
        for x in parts:
            n=x['part']
            if n in ('payload','wire'):continue
            E(asset,'mesh',name=n,file='mesh/'+n+'.stl',scale='.001 .001 .001',inertia='shell')
            E(links[x['link']],'geom',name='cad_'+n,type='mesh',mesh=n,contype='0',conaffinity='0',group='2',rgba=fmt([*np.array(list(bytes.fromhex(x['color'])))/255,1]))
    def proxy(b,n,pos,size):
        E(links[b],'geom',type='box',name=n,pos=mm(pos),size=mm(np.array(size)/2),rgba='.12 .6 .63 .7')
    proxy('base','pelvis',[0,0,47],[62,119,16])
    for side in [-1,1]:
        proxy('base','skirt_'+str(side),[side*32.9,0,31],[2.2,100,46])
        proxy('base','shoulder_'+str(side),[0,side*105,161],[34,56,12])
    proxy('base','chest',[0,0,110],[86,150,90])
    proxy('neck','head',[3,0,55],[95,172,92])
    for h in 'LR':
        proxy(h+'_hip_roll',h+'_hip',[0,0,12.5],[38,45,45.23])
        proxy(h+'_hip_pitch',h+'_thigh',[0,0,-51],[48,52,55])
        proxy(h+'_knee',h+'_shin',[0,0,-51],[48,52,52])
        proxy(h+'_hip_pitch',h+'_knee_motor',[0,0,-87.5],[25,38,45.23])
        proxy(h+'_knee',h+'_ankle_motor',[0,0,-87.5],[25,38,45.23])
        proxy(h+'_ankle_pitch',h+'_yoke',[0,0,-19],[45,45,21])
        e=h+'_ankle_roll'
        proxy(e,h+'_sole',[16,0,-60],[112,56,8])
        proxy(e,h+'_shoe',[16,0,-42],[112,55,28])
        proxy(e,h+'_toe',[46,0,-26],[46,49,8])
        proxy(h+'_shoulder',h+'_arm',[0,0,-44],[42,46,107])
        proxy(h+'_elbow',h+'_forearm',[0,0,-59],[44,50,130])
        E(links[e],'site',name=h,type='box',size='.057 .029 .005',pos='.016 0 -.064',rgba='0 0 0 0')
    sensors=E(root,'sensor')
    for h in 'LR':E(sensors,'touch',site=h,name=h+'_load')
    E(sensors,'gyro',site='imu')
    E(E(root,'keyframe'),'key',name='home',qpos=fmt([0,0,.32,1,0,0,0,*home]),ctrl=fmt(home))
    et.indent(root)
    return et.tostring(root,encoding='unicode'),bodies
