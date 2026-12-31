"""Sensor-driven lateral catch. Preserve W13 fore-aft response and physical limits."""
from setup14 import Candidate, np
from walk import smooth
class Lateral(Candidate):
    def __init__(self,*a,arm_tau=0,extra_mm=0,late_mm=0,**kw):
        super().__init__(*a,**kw)
        self.arm_tau=arm_tau
        self.extra=extra_mm*.001
        self.base_cap=self.catch_cap
        self.late_mm=late_mm
        self.nominal_retreat=self.retreat
        self.lateral=[]
        self.filtered=None
        self.start14=None

    def update(self,load,gyro):
        if self.phase=='Swing' and self.age<=1:
            self.catch_cap=self.base_cap
        if self.start14 is not None:
            self.retreat=self.nominal_retreat+self.late_mm*smooth((self.ms-self.start14-115)/155)
        elif self.phase!='Settle':
            self.retreat=self.nominal_retreat
        num=len(self.catches)
        q=super().update(load,gyro)
        if len(self.catches)>num and self.catches[-1][2]<320:
            self.catch_cap=max(self.base_cap,.0075+self.extra)
            self.start14=self.ms
            self.lateral.append([self.ms,self.catches[-1][1]])
        if self.start14 is not None:
            t=self.ms-self.start14
            if self.arm_tau:
                alpha=5/(5+self.arm_tau*(1-smooth((t-350)/200)))
                q[[10,12]]=self.filtered+alpha*(q[[10,12]]-self.filtered)
            if t>=550:self.start14=None
        self.filtered=q[[10,12]].copy()
        return q
