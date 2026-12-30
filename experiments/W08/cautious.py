"""Independent fixed short stride candidate. Same parameters for all heights and positions."""
from campaign import *
def cautious():
 for level in (1.5,2,1):
  for x in range(105,166,10):
   yield dict(profile(x),name=f'care_{level}_{x}',gait=[820,780,34,28,11],height=level,roll_damping=.075)
 yield dict(profile(105),name='care_route',centers=[105,295,510,690],height=1.5,gait=[820,780,34,28,11],roll_damping=.075,bouts=[30,6])
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:list(pool.map(run,cautious()))
