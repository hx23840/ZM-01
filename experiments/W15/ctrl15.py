from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
OUT=HERE/'results'
sys.path.insert(0,str(HERE.parent/'W14'))
import final14 as base,run14
from clearance14 import Clearance
import numpy as np
class Slew(Clearance):
    def __init__(self,*args,pitch_step=.013,**kw):
        super().__init__(*args,**kw)
        self.pitch_step=pitch_step
        self.last=None
        self.adjustments=0
    def update(self,load,gyro):
        q=super().update(load,gyro)
        if self.start14 is not None and self.phase=='Swing' and self.last is not None:
            for j in (1,6):
                prior=self.last[j]
                if abs(q[j]-prior)>self.pitch_step:
                    q[j]=prior+np.sign(q[j]-prior)*self.pitch_step
                    self.adjustments+=1
        self.last=q.copy()
        return q
