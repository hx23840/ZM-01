"""Generate a fully offline reader from actual 50 Hz states. No trajectory synthesis."""
from physics import *
import mujoco as mj
def make():
    data=np.load(R/'crossing.npz')
    m=mj.MjModel.from_xml_path(str(M/'ridge.xml'))
    d=mj.MjData(m)
    log=[]
    for i,q in enumerate(data['q']):
        d.qpos[:]=q
        mj.mj_forward(m,d)
        row=[int(data['ms'][i]),int(data['steps'][i]),str(data['phase'][i]),*np.round(data['sensors'][i,:2],3)]
        for h in 'LR':
            g=m.geom(h+'_sole').id
            v=np.array([[x,0,z] for x,z in [(-56,-4),(56,-4),(56,4),(-56,4)]])
            pts=d.geom_xpos[g]*1000+v@d.geom_xmat[g].reshape(3,3).T
            row.extend(np.round(pts[:,[0,2]].ravel(),3))
        log.append(row)
    html=(P/'player.tpl').read_text().replace('DATA_HERE',json.dumps(log,separators=(',',':')))
    (P/'index.html').write_text(html)
if __name__=='__main__':make()
