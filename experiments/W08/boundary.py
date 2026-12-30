from campaign import *
def boundary():
 for x in range(105,166,10):
  yield dict(profile(x),name='medium_'+str(x),height=1.5)
  if x!=135:
   yield dict(profile(x),name='boost_'+str(x),height=2,roll_damping=.08)
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:list(pool.map(run,boundary()))
