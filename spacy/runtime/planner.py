class PipelinePlanner:
    def __init__(self, nlp): self.nlp=nlp
    def plan(self, targets=None):
        names=list(self.nlp.pipe_names)
        if not targets: return names
        targets=set(targets); target_components=targets & set(names)
        # A requested component requires every earlier component in the native
        # order: this is conservative for listeners and preserves semantics.
        if target_components:
            last=max(names.index(name) for name in target_components)
            return names[:last+1]
        needed=set(targets)
        for name in reversed(names):
            comp=self.nlp.get_pipe(name); assigns=set(getattr(comp,'assigns',()))
            if assigns & needed: needed.update(getattr(comp,'requires',()))
        selected=[n for n in names if n in needed]
        # Unknown metadata must never cause a required component to be skipped.
        return selected if selected else names
