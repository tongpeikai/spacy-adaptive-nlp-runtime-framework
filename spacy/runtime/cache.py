from collections import OrderedDict
import hashlib, pickle
class SemanticCache:
    def __init__(self, byte_budget=16*1024*1024): self.byte_budget=byte_budget; self._data=OrderedDict(); self.bytes=0; self.evictions=0
    def key(self, text, model_id, config, plan): return hashlib.sha256(pickle.dumps((text,model_id,config,plan),protocol=5)).hexdigest()
    def get(self, key):
        if key not in self._data:
            self._misses=getattr(self,'_misses',0)+1; return None
        self._hits=getattr(self,'_hits',0)+1
        value,size=self._data.pop(key); self._data[key]=(value,size); return pickle.loads(value)
    def put(self,key,value):
        raw=pickle.dumps(value,protocol=5); size=len(raw)
        while self._data and self.bytes+size>self.byte_budget: self.bytes-=self._data.popitem(last=False)[1][1]; self.evictions+=1
        if size<=self.byte_budget: self._data[key]=(raw,size); self.bytes+=size
    @property
    def hits(self): return getattr(self,'_hits',0)
    @property
    def misses(self): return getattr(self,'_misses',0)
