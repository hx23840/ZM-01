from campaign import *
def challenge():
 a=profile(135)
 plain=dict(a,mode='flat',name='flat',bouts=[50,6],record='endurance')
 yield plain
 for x in [105,135,145]:
  yield dict(profile(x),roll_damping=0,name='no_gyro_'+str(x))
 for x in [110,130,150,160]:
  yield profile(x)
 for key,v in [('mu',.5),('height',1.25),('height',2),('width',16),('extra',100),('seed',7)]:
  yield dict(a,name=key+str(v),**{key:v})
 yield dict(a,mode='flat',name='flat_short',bouts=[6,6])
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:list(pool.map(run,challenge()))
