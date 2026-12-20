# Architecture

`spacy.runtime.AdaptiveRuntime` is an opt-in wrapper around `Language.pipe()`.
The scheduler creates bounded, length-aware batches; the planner inspects the
loaded pipeline; cache values are serialized; boundary handling returns global
offsets; fault isolation and attribution are independent components. No global
monkey patching is used. RSS high/low watermarks can shrink or restore batches,
and `profile_components()` records real component call boundaries without
mutating the loaded pipeline.
