from walk13 import *
base=Platform.observe
def observe(s):
 base(s)
 if s.began is not None and (s.tick-s.began)%40==0 and s.tick-s.began<1000:
  c=s.gait
  print(s.tick-s.began,c.phase,c.age, *np.round([c.roll,c.rate[0],c.y,s.data.qpos[1],s.data.qvel[1],*s.data.sensordata[:2],s.data.actuator_force[9]],3),file=sys.stderr,flush=True)
Platform.observe=observe
trial('limit_2_R5',dict(raise_mm=9,bias_mm=19))
