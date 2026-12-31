from setup14 import *
def diag(n):
    a=record(n)
    s=Platform(a['settings']|{'balance':{'cap':2.}})
    s.gait=Candidate(**a['settings']['balance'])
    s.advance(1000)
    s.gait.go=True
    s.advance(a['start_ms']-1000)
    g=s.gait
    y=[]
    for t in range(1,1151):
        s.advance(1)
        d=s.data
        y.append([t,g.age,g.roll,g.z*1000,*d.actuator_force,*d.sensordata[:2],*d.ctrl,*d.qvel[6:]])
    y=np.array(y)
    lines=[str((n,g.catches,a['start_ms']))]
    for j in [1,2,6,7,10,12]:
        i=abs(y[:,4+j]).argmax()
        lines.append(str((AXES[j],i+1,round(y[i,4+j],5),a['torque'][j])))
    for row in y[::15][:29]:
        lines.append(' '.join(str(round(v,3)) for v in row[[0,1,2,3,19,20,6,11,14,16,23,28,33,38,43,48]]))
    print('\n'.join(lines),flush=True)
if __name__=='__main__':
    with ProcessPoolExecutor(2) as p:list(p.map(diag,[K,S]))
