from lateral import Lateral,smooth
class Reload(Lateral):
    """Retain some shortening for the caught leg during the next weight transfer."""
    def __init__(self,*a,keep_mm=0,**kw):
        super().__init__(*a,**kw)
        self.keep_mm=keep_mm
        self.after=None
    def update(self,load,gyro):
        if self.after is not None and self.phase=='Shift':
            t=self.ms-self.after
            def profile(u):
                return smooth(u/165)*(1-smooth((u-195)/300))
            self.z+=.001*self.keep_mm*(profile(t)-profile(t-5))
        before=self.phase
        q=super().update(load,gyro)
        if before=='Settle' and self.phase=='Shift':
            self.after=self.ms if self.start14 is not None else None
        return q
