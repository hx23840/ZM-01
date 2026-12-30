from campaign import *
def extended():
 yield dict(profile(135),name='repeat135',record='crossing')
 yield dict(profile(105),name='route',centers=[105,295,510,690],bouts=[26,6])
 for d in [.025,.08,.10]:
  yield dict(profile(135),name='high_'+str(d),height=2,roll_damping=d)
 for x in (105,115,125,145,155,165):
  yield dict(profile(x),name='highx_'+str(x),height=2)
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:list(pool.map(run,extended()))
