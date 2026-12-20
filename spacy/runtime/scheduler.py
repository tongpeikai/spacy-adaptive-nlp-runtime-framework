"""Length-aware, bounded EWMA batch scheduling."""
import time

class AdaptiveBatchScheduler:
    def __init__(self, batch_size=32, token_budget=4096, max_batch_size=256, target_latency=0.25, buffer_size=1024):
        self.batch_size, self.token_budget = batch_size, token_budget
        self.max_batch_size, self.target_latency = max_batch_size, target_latency
        self.buffer_size, self.ewma = buffer_size, None
    def batches(self, items):
        iterator = iter(items); pending = []; out = []
        exhausted = False
        while pending or not exhausted:
            while len(pending) < self.buffer_size and not exhausted:
                try: pending.append(next(iterator))
                except StopIteration: exhausted = True
            if not pending: break
            batch, tokens = [], 0
            while pending and len(batch) < self.batch_size:
                item = pending[0]; n = max(1, len(item.split())) if isinstance(item, str) else 1
                if batch and tokens + n > self.token_budget: break
                batch.append(pending.pop(0)); tokens += n
            start = time.perf_counter(); out.append(batch)
            self.observe(time.perf_counter() - start, tokens)
        return out
    def observe(self, latency, tokens=0):
        self.ewma = latency if self.ewma is None else .8*self.ewma + .2*latency
        if self.ewma > self.target_latency and self.batch_size > 1: self.batch_size = max(1, self.batch_size // 2)
        elif self.ewma < self.target_latency*.5: self.batch_size = min(self.max_batch_size, self.batch_size + 1)
