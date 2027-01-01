"""Offline transitions. Deliberately no transport, pin or torque interface."""
from bus import *
class Barrier:
 def __init__(self):
  self.state='LOCKED';self.last=None
 def arm_for_test(self,first,manual,standstill,new_session,boot_isolated):
  if all(x is True for x in [manual,standstill,new_session,boot_isolated]) and self.state=='LOCKED':
   self.state='READY';self.last=first-1
 def consume(self,cycle):
  # Fault dominates valid peers. Lock persists even if the next sample is good.
  if self.state!='READY' or check(cycle)!='REVIEW_ONLY' or int(cycle[0]['cycle'])!=self.last+1:
   self.state='LOCKED';return 'INHIBIT'
  self.last+=1
  return 'ELIGIBLE_FOR_REVIEW'
def tests():
 data=[]
 src=read(X/'capture-synthetic.csv')
 for k in range(15):
  f=Barrier()
  def run(label,seq,expected,drop=False):
   sample=[dict(r,cycle=str(seq)) for r in src]
   if drop:sample[k]['reply_hex']=''
   result=f.consume(sample)
   assert result==expected
   data.append(dict(synthetic_fault_id=k+1,step=label,cycle=seq,result=result,state=f.state))
  run('boot',0,'INHIBIT')
  f.arm_for_test(1,True,True,True,False);run('boot_link_open',1,'INHIBIT')
  f.arm_for_test(2,True,True,True,True);run('initial',2,'ELIGIBLE_FOR_REVIEW')
  run('timeout',3,'INHIBIT',True);run('valid_after_timeout',4,'INHIBIT')
  f.arm_for_test(5,False,True,True,True);run('automatic_restart',5,'INHIBIT')
  f.arm_for_test(6,True,True,True,True);run('manual_new_session',6,'ELIGIBLE_FOR_REVIEW')
  run('stale',6,'INHIBIT')
  f.arm_for_test(7,True,True,True,True);run('skipped',8,'INHIBIT')
 write('interlock-tests.csv',data)
if __name__=='__main__':tests()
