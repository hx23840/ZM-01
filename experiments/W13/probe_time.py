from walk13 import *
watch=Platform.observe
out=[]
def obs(s):
 watch(s)
 if s.began is not None and s.tick-s.began<550:
  c=s.gait
  j=3
  out.append([s.tick-s.began,s.data.actuator_force[j],s.data.qvel[j+6],s.data.ctrl[j],s.data.qpos[j+7],c.pitch,c.rate[1],c.roll,c.rate[0],*s.data.sensordata[:2]])
Platform.observe=obs
trial('force_Swing_3_F',dict(raise_mm=9,bias_mm=19),verbose=True)
for r in out[::10]:print(*np.round(r,4))
