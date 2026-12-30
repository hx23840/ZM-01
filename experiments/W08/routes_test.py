from campaign import *
def candidates():
 for i,(g,k) in enumerate([([820,780,38,28,14],.11),([1000,780,38,28,14],.075),([900,780,30,28,14],.075),([820,900,34,28,11],.11)]):
  yield dict(profile(105),name=f'route15_{i}',centers=[105,295,510,690],height=1.5,gait=g,roll_damping=k,bouts=[30,6])
if __name__=='__main__':
 with ProcessPoolExecutor(2) as pool:list(pool.map(run,candidates()))
