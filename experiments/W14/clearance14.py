from reload14 import Reload,smooth
class Clearance(Reload):
    """Lift adjustment during the caught swing only. No ground truth clearance input."""
    def __init__(self,*a,toe_mm=0,**kw):
        super().__init__(*a,**kw)
        self.toe=toe_mm*.001
        self.original_lift=self.lift
    def update(self,load,gyro):
        self.lift=self.original_lift
        if self.start14 is not None and self.phase=='Swing':
            t=self.ms-self.start14
            self.lift+=self.toe*smooth(t/75)*(1-smooth((t-100)/80))
        return super().update(load,gyro)
