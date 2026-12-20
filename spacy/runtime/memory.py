"""RSS-aware hysteresis controller; callers use its recommendation before a batch."""
import os
class MemoryController:
    def __init__(self, high_bytes=0, low_bytes=0, min_batch=1): self.high=high_bytes; self.low=low_bytes; self.min_batch=min_batch; self.current=None
    def rss(self):
        try:
            import psutil; return psutil.Process(os.getpid()).memory_info().rss
        except ImportError: return None
    def recommend(self, batch_size):
        rss=self.rss()
        if rss is None or not self.high:return batch_size
        if rss>=self.high:self.current=max(self.min_batch,batch_size//2)
        elif rss<=self.low:self.current=batch_size
        return self.current or batch_size
