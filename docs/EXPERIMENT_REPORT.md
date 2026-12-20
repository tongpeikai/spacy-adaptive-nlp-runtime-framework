# Experimental Evaluation

`scripts/run_runtime_experiment.py` runs three warm-free repeated measurements
on the installed official `en_core_web_sm` package and writes CSV/JSON under
`results/` (ignored by default). The script refuses to invent results when the
model is unavailable. Report throughput, latency, RSS, cache statistics and
field consistency only from generated artifacts. The same run records long
document reconstruction and offset evidence. `scripts/run_fault_memory_experiment.py`
separately exercises controlled failures through a real `Language.pipe()` path
and records recovery, ordering, retry records and RSS delta; injected-failure
results are kept separate from model measurements.
`scripts/run_long_entity_experiment.py` performs real NER on overlapping
windows and verifies global Unicode character offsets and deterministic
deduplication in `results/long_entities.json`.

Component attribution is written to results/attribution.json, including real component call counts, P50/P95/P99, errors, and measured diagnostic overhead.
