from validation import *
class Scan(Absorb):
 def update(self,load,gyro):
    old=len(self.triggers)
    q=super().update(load,gyro)
    if len(self.triggers)>old:print(self.ms,'age',self.age,'cautious',self.cautious,'gyro',gyro,'rate',self.rate,'loads',load,flush=True,file=sys.stderr)
    return q
platform_test.Balance=Scan
for name in sys.argv[1:]:
 print(name,flush=True)
 trial(name,OPTIONS)
