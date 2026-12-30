from campaign import *
def variants():
 for x in (120,140): yield profile(x)
 for x in (115,125,155,165): yield dict(profile(x),name='no_gyro_'+str(x),roll_damping=0)
 for x in range(105,166,10):
  yield dict(profile(x),name='six_'+str(x),bouts=[6])
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:list(pool.map(run,variants()))
