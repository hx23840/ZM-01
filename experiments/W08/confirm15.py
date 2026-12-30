from campaign import *
def confirm():
 for x in range(105,166,10):
  yield dict(profile(x),name='slow15_'+str(x),height=1.5,gait=[1000,780,38,28,14],roll_damping=.075)
if __name__=='__main__':
 with ProcessPoolExecutor(4) as pool:list(pool.map(run,confirm()))
