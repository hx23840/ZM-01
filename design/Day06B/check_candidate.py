from candidate import *
from validate import check,envelope,write
if __name__=='__main__':
 d=selected()
 t02(MODE,stance(d,d))
 data,s=check(MODE);write(MODE+'-t02.csv',[data]);write(MODE+'-steps.csv',s);print(data,flush=True);envelope(MODE)
