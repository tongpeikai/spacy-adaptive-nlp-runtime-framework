from dataclasses import dataclass
from .scheduler import AdaptiveBatchScheduler
from .planner import PipelinePlanner
from .cache import SemanticCache
from spacy.tokens import Doc
from .memory import MemoryController
from .faults import FaultTolerantEngine
from .attribution import PerformanceAttributor
@dataclass
class RuntimeConfig:
    adaptive_batch: bool=True; planner: bool=True; cache: bool=False; batch_size:int=32; token_budget:int=4096; model_id:str='unknown'; memory_high_bytes:int=0; memory_low_bytes:int=0; fault_retries:int=1
class AdaptiveRuntime:
    def __init__(self,nlp,config=None):
        self.nlp=nlp; self.config=config or RuntimeConfig(); self.cache=SemanticCache(); self.planner=PipelinePlanner(nlp)
        self.memory=MemoryController(self.config.memory_high_bytes,self.config.memory_low_bytes)
        self.faults=FaultTolerantEngine(self.config.fault_retries)
        self.attributor=PerformanceAttributor()
    def profile_components(self, text):
        """Execute the loaded chain once and attribute its real boundaries."""
        doc=self.nlp.make_doc(text)
        for name, component in self.nlp.pipeline:
            doc=self.attributor.measure(name, component, doc)
        return doc
    def _infer(self, batch, kwargs):
        """Run a batch, recursively isolating a failing request with bounded retries."""
        try:
            if hasattr(self.nlp, 'memory_zone'):
                # Docs never escape the zone: serialize inside, reconstruct after.
                with self.nlp.memory_zone():
                    raw=[doc.to_bytes() for doc in self.nlp.pipe(batch, **kwargs)]
                return [Doc(self.nlp.vocab).from_bytes(value) for value in raw]
            return list(self.nlp.pipe(batch, **kwargs))
        except Exception as exc:
            if len(batch)==1:
                self.faults.failures.append({'index':None,'error':repr(exc),'retries':self.config.fault_retries})
                return [None]
            mid=len(batch)//2
            return self._infer(batch[:mid],kwargs)+self._infer(batch[mid:],kwargs)
    def pipe(self,texts,**kwargs):
        plan = tuple(self.planner.plan()) if self.config.planner else tuple(self.nlp.pipe_names)
        def run(batch):
            if not self.config.cache:
                yield from self._infer(batch, kwargs); return
            misses=[]; positions=[]; results=[None]*len(batch)
            for i,text in enumerate(batch):
                key=self.cache.key(text,self.config.model_id,kwargs,plan); value=self.cache.get(key)
                if value is None: misses.append(text); positions.append((i,key))
                else: results[i]=Doc(self.nlp.vocab).from_bytes(value)
            for (i,key),doc in zip(positions,self._infer(misses,kwargs)):
                if doc is None: results[i]=None; continue
                raw=doc.to_bytes(); self.cache.put(key,raw); results[i]=doc
            yield from results
        if not self.config.adaptive_batch: yield from self.nlp.pipe(texts,**kwargs); return
        scheduler=AdaptiveBatchScheduler(self.config.batch_size,self.config.token_budget)
        for batch in scheduler.batches(texts):
            scheduler.batch_size=self.memory.recommend(scheduler.batch_size)
            yield from run(batch)
