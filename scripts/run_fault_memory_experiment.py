"""Real Language.pipe fault-recovery and bounded streaming RSS experiment."""
import json, os, time
import psutil, spacy
from spacy.runtime import AdaptiveRuntime, RuntimeConfig

@spacy.Language.component('adaptive_runtime_injected_failure')
def injected_failure(doc):
    if doc.text.startswith('FAIL-'): raise ValueError('controlled test failure')
    return doc

def main():
    nlp=spacy.blank('en'); nlp.add_pipe('adaptive_runtime_injected_failure')
    texts=[f'OK-{i}' if i%5 else f'FAIL-{i}' for i in range(40)]
    runtime=AdaptiveRuntime(nlp,RuntimeConfig(batch_size=8,fault_retries=1))
    process=psutil.Process(os.getpid()); before=process.memory_info().rss; t=time.perf_counter()
    docs=list(runtime.pipe(iter(texts))); elapsed=time.perf_counter()-t; after=process.memory_info().rss
    failed=sum(d is None for d in docs); healthy=len(docs)-failed
    result={'requests':len(texts),'healthy_results':healthy,'failed_results':failed,
            'recovery_rate':healthy/(len(texts)-failed),'order_preserved':all(
                d is None or d.text==texts[i] for i,d in enumerate(docs)),
            'failure_records':len(runtime.faults.failures),'elapsed_seconds':elapsed,
            'rss_before_bytes':before,'rss_after_bytes':after,'rss_delta_bytes':after-before}
    os.makedirs('results',exist_ok=True)
    with open('results/fault_memory.json','w') as f: json.dump(result,f,indent=2)
    print(json.dumps(result,indent=2))
if __name__=='__main__': main()
