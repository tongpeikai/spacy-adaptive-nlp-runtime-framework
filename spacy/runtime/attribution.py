import time, statistics
class PerformanceAttributor:
    def __init__(self): self.samples={}
    def measure(self,name,fn,*args,**kwargs):
        t=time.perf_counter()
        try:return fn(*args,**kwargs)
        finally:self.samples.setdefault(name,[]).append(time.perf_counter()-t)
    def report(self):
        return {k:{'calls':len(v),'p50':statistics.quantiles(v,n=2)[0] if len(v)>1 else v[0],'p95':sorted(v)[max(0,int(.95*len(v))-1)],'p99':sorted(v)[max(0,int(.99*len(v))-1)]} for k,v in self.samples.items()}
