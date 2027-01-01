from common import *
def scenarios():
 for axes in (10,15):
  for period in (5000,20000):
   write_us=(8+axes*8)*10;read_us=axes*(8+21)*10
   floor=write_us+read_us;slack=period-floor
   # W02 exploratory overhead scenarios; do not treat as measurements.
   for note,delay,miss,pad in [('wire only',0,0,0),('W02 50us',50,0,500),('W02 200us',200,0,500),('W02 500us',500,0,500),('W02 one timeout',50,1,500),('W02 all timeout',0,axes,500)]:
    total=write_us+axes*80+(axes-miss)*(210+delay)+miss*1000+pad
    yield dict(axes=axes,period_us=period,Hz=1000000//period,assumption=note,baud=1000000,frame_bits=10,write_us=write_us,request_us=axes*80,success_reply_us=210*(axes-miss),read_floor_us=read_us,wire_floor_us=floor,best_slack_us=slack,unallocated_per_reply_us=round(slack/axes,4),turn_wait_assumed_us_each=delay,misses=miss,assumed_timeout_us_each=1000,retries_in_period=0,assumed_guard_us=pad,scenario_us=total,scenario_slack_us=period-total,turnaround_max_us='UNKNOWN',wait_max_us='UNKNOWN',IMU_max_us='UNKNOWN',compute_max_us='UNKNOWN',possible_parallel='SPI IMU vs UART uncredited',worst_cycle_us='UNKNOWN',worst_slack_us='UNKNOWN',servo_response_us='UNKNOWN',decision='REJECT_SCHEDULE' if slack<0 else 'MEASURE')
if __name__=='__main__':
 rows=list(scenarios())
 write('timing.csv',rows[::6]);write('timing-scenarios.csv',rows)
 assert [x['best_slack_us'] for x in rows[::6]]==[1220,16220,-630,14370]
 assert rows[1]['scenario_us']==4780 and rows[4]['scenario_us']==5520
