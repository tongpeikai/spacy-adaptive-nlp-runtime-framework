class FaultTolerantEngine:
    def __init__(self,retries=1): self.retries=max(0,retries); self.failures=[]
    def map(self, fn, items):
        out=[]
        for i,item in enumerate(items):
            for attempt in range(self.retries+1):
                try: out.append((i,fn(item),None)); break
                except Exception as exc:
                    if attempt==self.retries: self.failures.append({'index':i,'error':repr(exc),'retries':attempt}); out.append((i,None,exc))
        return out
