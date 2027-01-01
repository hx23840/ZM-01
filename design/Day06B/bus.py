"""Bounded discrete-event budget and capture auditor. No serial I/O."""
from shared import *
import sys
sys.path.append(str(P/'experiments/W13'))
import sts_read as sts
lanes={'L':range(1,6),'R':range(6,11),'U':range(11,16)}
joints=[r['joint'] for r in read(H/'axes-124.csv')][:10]+['L_shoulder','L_elbow','R_shoulder','R_elbow','neck']
ports={'L':1,'R':2,'U':0}
def end(n,h,miss=0):
 # timeout is inclusive of switching, measured from end of request
 return (8+8*n)*10+(miss-1 if miss else n)*(290+h)+(1080 if miss else 0)
def budget():
 for n in (15,10,5):
  for period in (5000,20000):
   for h in (0,50,200,445,446,500):
    for loss in range(n+1):
     t=end(n,h,loss)+500
     yield dict(axes=n,period_us=period,turn_wait_us=h,first_timeout_slot=loss,wire_floor_us=end(n,0),guard_us=500,total_us=t,slack_us=period-t,decision='REJECT' if t>period else 'INHIBIT' if loss else 'BUDGET_ONLY')
def lane(k,h,lost):
 t=480
 for i in lanes[k]:
  a=t;t+=80
  if i==lost:
   yield dict(lane=k,id=i,request_start_us=a,request_end_us=t,deadline_or_done_us=t+1000,state='TIMEOUT')
   return
  t+=h+210
  yield dict(lane=k,id=i,request_start_us=a,request_end_us=a+80,deadline_or_done_us=t,state='OK')
def cycles():
 for h in (50,200,445,446,500):
  for lost in range(16):
   rows=[list(lane(k,h,lost)) for k in lanes]
   t=[b[-1]['deadline_or_done_us'] for b in rows]
   done=max(t)+500
   yield dict(turn_wait_us=h,lost_id=lost,L_us=t[0],R_us=t[1],upper_us=t[2],shared_guard_us=500,complete_us=done,slack_us=5000-done,result='REJECT' if done>5000 else 'INHIBIT_ALL' if lost else 'BUDGET_ONLY')
def check(rows):
 # Inputs are decoded edges relative to cycle start, in microseconds.
 if not rows:return 'MISSING'
 if len(rows)!=15:return 'INHIBIT'
 try:
  epochs={int(x['cycle']) for x in rows}
  if len(epochs)!=1 or min(epochs)<0:return 'INHIBIT'
  seq=[(k,i) for k in lanes for i in lanes[k]]
  if sorted((x['lane'],int(x['id'])) for x in rows)!=seq:return 'INHIBIT'
  final={int(x['compute_end_us']) for x in rows}
  if len(final)!=1 or max(final)>5000:return 'INHIBIT'
  for k in lanes:
   r=sorted([x for x in rows if x['lane']==k],key=lambda x:int(x['id']))
   w={(int(x['write_start_us']),int(x['write_end_us'])) for x in r}
   start,t=next(iter(w))
   if len(w)!=1 or start<0 or t-start<480:return 'INHIBIT'
   for x in r:
    i=int(x['id']);a,b,c,d=(int(x[f+'_us']) for f in ['tx_start','tx_end','rx_start','rx_end'])
    if a<t or b-a<80 or c<b or d-c<210 or d-b>1000 or d>min(final):return 'INHIBIT'
    if bytes.fromhex(x['request_hex'])!=sts.request(i,56,15):return 'INHIBIT'
    f=sts.response(bytes.fromhex(x['reply_hex']),i,15)
    if f[9] or x['imu_fresh']!='1' or x['foot_fresh']!='1' or x['write_valid']!='1' or x['fault']!='0':return 'INHIBIT'
    t=d
  return 'REVIEW_ONLY'
 except (ValueError,KeyError,TypeError):return 'INHIBIT'
def fixture():
 for k in lanes:
  for x in lane(k,200,0):
   i=x['id'];a=x['request_start_us'];d=x['deadline_or_done_us']
   body=bytes([i,17,0]+[0]*15)
   yield dict(cycle=0,lane=k,id=i,write_start_us=0,write_end_us=480,write_valid=1,tx_start_us=a,tx_end_us=a+80,rx_start_us=d-210,rx_end_us=d,compute_end_us=3430,request_hex=sts.request(i,56,15).hex(),reply_hex=(b'\xff\xff'+body+bytes([255-sum(body)])).hex(),imu_fresh=1,foot_fresh=1,fault=0)
def main():
 write('ports.csv',[dict(lane=k,UART=ports[k],id_proposed=i,joint=joints[i-1],period_us=5000,slot=i-min(lanes[k])+1) for k in lanes for i in lanes[k]])
 write('budgets.csv',budget());write('deadlines.csv',cycles())
 write('transactions.csv',[dict(lost_id=loss,**r) for loss in range(16) for k in lanes for r in lane(k,200,loss)])
 assert end(10,50,10)+500==5520 and end(5,200,5)+500==4020
 assert end(5,445,5)+500==5000 and end(5,446,5)+500>5000
 assert all(y['slack_us']>=0 for y in cycles() if y['turn_wait_us']<=445)
 write('capture-synthetic.csv',fixture());r=read(X/'capture-synthetic.csv')
 write('capture-blank.csv',[dict.fromkeys(r[0],'')])
 checks={'complete_synthetic':check(r),'empty':check([]),'missing':check(r[1:])}
 assert checks['complete_synthetic']=='REVIEW_ONLY' and checks['empty']=='MISSING'
 for k,v in dict(id='2',cycle='1',write_valid='0',rx_start_us='0',reply_hex='00',request_hex='00',fault='1',imu_fresh='0',foot_fresh='0',rx_end_us='6000',lane='Q').items():
  checks[k]=check([dict(r[0],**{k:v})]+r[1:])
 checks['deadline']=check([dict(x,compute_end_us='5001') for x in r])
 for i in range(15):
  checks['loss_'+str(i+1)]=check([dict(x,reply_hex='') if j==i else x for j,x in enumerate(r)])
 assert all(v=='INHIBIT' for k,v in list(checks.items())[2:])
 write('bus-tests.csv',[dict(synthetic=k,result=v) for k,v in checks.items()])
if __name__=='__main__':
 if len(sys.argv)==1:main()
 else:print(check(read(sys.argv[1])))
