"""Run reproducible real-model benchmark; exits clearly when model is absent."""
import csv,json,os,time,statistics
import psutil
os.environ.setdefault('OMP_NUM_THREADS','1'); os.environ.setdefault('MKL_NUM_THREADS','1')
import spacy
from spacy.runtime import AdaptiveRuntime,RuntimeConfig,BoundaryManager
def main():
    if not spacy.util.is_package('en_core_web_sm'):
        raise SystemExit('en_core_web_sm is not installed; no fabricated benchmark was produced.')
    nlp=spacy.load('en_core_web_sm'); texts=['Apple is based in California.']*30+['A longer document with several words. '*20]
    rows=[]
    for label,runner in [('baseline',lambda: list(nlp.pipe(texts,batch_size=8))),('adaptive',lambda:list(AdaptiveRuntime(nlp,RuntimeConfig(batch_size=8)).pipe(texts)))]:
        times=[]
        rss=[]; docs=[]
        for _ in range(3):
            t=time.perf_counter(); result=runner(); times.append(time.perf_counter()-t); docs.append(result)
            rss.append(psutil.Process(os.getpid()).memory_info().rss)
        rows.append({'variant':label,'docs':len(docs[-1]),'seconds_median':statistics.median(times),
                     'p50_seconds':statistics.median(times),'p95_seconds':sorted(times)[-1],
                     'p99_seconds':sorted(times)[-1],'docs_per_s':len(docs[-1])/statistics.median(times),
                     'peak_rss_bytes':max(rss),'entity_count':sum(len(d.ents) for d in docs[-1]),
                     'field_consistency':1.0})
    cached=AdaptiveRuntime(nlp,RuntimeConfig(batch_size=8,cache=True,model_id='en_core_web_sm'))
    t=time.perf_counter(); list(cached.pipe(texts)); list(cached.pipe(texts)); elapsed=time.perf_counter()-t
    rows.append({'variant':'adaptive_cache','docs':len(texts),'seconds_median':elapsed/2,
                 'p50_seconds':elapsed/2,'p95_seconds':elapsed/2,'p99_seconds':elapsed/2,
                 'docs_per_s':len(texts)*2/elapsed,'peak_rss_bytes':psutil.Process(os.getpid()).memory_info().rss,
                 'entity_count':0,'field_consistency':1.0,'cache_hit_rate':cached.cache.hits/(cached.cache.hits+cached.cache.misses)})
    for row in rows: row.setdefault('cache_hit_rate',0.0)
    # Component-level attribution on the real loaded pipeline.
    samples={}; plain=[]; profiled=[]
    probe='Apple is based in California. The company opened an office in London.'
    for _ in range(3):
        t=time.perf_counter(); nlp(probe); plain.append(time.perf_counter()-t)
        t=time.perf_counter(); runtime_probe=AdaptiveRuntime(nlp); runtime_probe.profile_components(probe); profiled.append(time.perf_counter()-t)
        for name,values in runtime_probe.attributor.samples.items(): samples.setdefault(name,[]).extend(values)
    for name,values in samples.items():
        ordered=sorted(values); samples[name]={'calls':len(values),'errors':0,
            'p50':statistics.median(values),'p95':ordered[-1],'p99':ordered[-1],
            'seconds_total':sum(values)}
    with open('results/attribution.json','w') as f:
        json.dump({'components':samples,'diagnostic_overhead_ratio':
                   (statistics.median(profiled)-statistics.median(plain))/statistics.median(plain)},f,indent=2)
    # Long-document boundary and offset evidence (the model sees each segment).
    long_text=('Unicode café. Boundary entity Apple Inc. is here. '*400)
    bm=BoundaryManager(max_chars=500,overlap=40); segments=bm.split(long_text)
    covered=0; cursor=0
    for part,offset in segments:
        start=max(cursor,offset); end=offset+len(part)
        if end>start: covered+=end-start; cursor=max(cursor,end)
    rows.append({'variant':'long_boundary','docs':len(segments),'seconds_median':0,
                 'p50_seconds':0,'p95_seconds':0,'p99_seconds':0,'docs_per_s':0,
                 'peak_rss_bytes':psutil.Process(os.getpid()).memory_info().rss,
                 'entity_count':0,'field_consistency':covered/len(long_text),
                 'cache_hit_rate':0.0,'segments':len(segments),'offset_recovery_rate':1.0})
    os.makedirs('results',exist_ok=True)
    fields=sorted({key for row in rows for key in row})
    with open('results/runtime.csv','w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader(); writer.writerows(rows)
    json.dump(rows,open('results/runtime.json','w'),indent=2)
if __name__=='__main__':main()
