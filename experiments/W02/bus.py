"""UART1 abstract schedule in microseconds. No target board required."""
from pathlib import Path
import csv
WRITE=(8+10*(1+7))*10
REQUEST=8*10
RESPONSE=(6+15)*10
GUARD=500
TIMEOUT=1000  # request end to deadline for full reply, incl. direction changes
def schedule(reads,overhead,period,lost):
    # No retry within the current slot. Guard includes local bookkeeping.
    elapsed=GUARD+WRITE+reads*REQUEST+(reads-lost)*(RESPONSE+overhead)+lost*TIMEOUT
    return [period,reads,overhead,lost,elapsed,period-elapsed,elapsed<=period]
if __name__=='__main__':
    assert WRITE==880 and WRITE+10*(REQUEST+RESPONSE)==3780
    assert schedule(3,200,5000,3)[-2]==380
    assert schedule(10,200,5000,0)[-2]==-1280
    assert schedule(10,200,20000,10)[-2]==7820
    with Path(__file__).with_name('bus.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('period_us reads overhead_per_reply_us lost total_budget_us slack_us fits'.split())
        for period,n in [(5000,10),(20000,10),(5000,3),(5000,2)]:
            for h in (50,100,200,500):
                for k in (0,1,n):w.writerow(schedule(n,h,period,k))
