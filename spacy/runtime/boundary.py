import re
class BoundaryManager:
    def __init__(self, max_chars=100000, overlap=200): self.max_chars=max_chars; self.overlap=overlap
    def split(self,text):
        if len(text)<=self.max_chars:return [(text,0)]
        result=[]; start=0
        while start<len(text):
            end=min(len(text),start+self.max_chars)
            if end<len(text):
                cut=max(text.rfind('\n',start,end),text.rfind('. ',start,end))
                if cut>start: end=cut+1
            result.append((text[start:end],start));
            if end>=len(text): break
            start=max(0,end-self.overlap)
        return result
    @staticmethod
    def global_span(offset, span): return (offset+span[0],offset+span[1])
    @staticmethod
    def deduplicate_spans(spans):
        """Deterministically merge overlapping global spans, preferring longest."""
        ordered=sorted(spans,key=lambda s:(s[0],-(s[1]-s[0]),s[2] if len(s)>2 else ''))
        result=[]
        for span in ordered:
            if result and span[0] < result[-1][1]:
                if span[1]-span[0] > result[-1][1]-result[-1][0]: result[-1]=span
            else: result.append(span)
        return result
