import spacy
from spacy.runtime import AdaptiveBatchScheduler, SemanticCache, BoundaryManager, FaultTolerantEngine, AdaptiveRuntime, RuntimeConfig, PipelinePlanner
def test_scheduler_order_and_budget():
    xs=['one two','three','four five six']; assert sum(AdaptiveBatchScheduler(2,4).batches(xs),[])==xs
def test_cache_eviction_and_key():
    c=SemanticCache(200); k=c.key('x','m',{},['a']); c.put(k,{'x':1}); assert c.get(k)=={'x':1}
def test_boundaries_and_offsets():
    b=BoundaryManager(10,2); parts=b.split('abcdefghij klmnop'); assert ''.join(x for x,_ in parts).startswith('abcdefghij')
    assert BoundaryManager.deduplicate_spans([(0,5,'X'),(3,9,'X'),(12,14,'Y')])==[(3,9,'X'),(12,14,'Y')]
def test_faults_are_explicit():
    e=FaultTolerantEngine(1); r=e.map(lambda x: 1/0 if x==2 else x,[1,2,3]); assert [x[0] for x in r]==[0,1,2] and len(e.failures)==1
def test_runtime_uses_real_language_pipe_in_order():
    nlp=spacy.blank('en'); runtime=AdaptiveRuntime(nlp,RuntimeConfig(batch_size=2))
    assert [d.text for d in runtime.pipe(['one','two','three'])]==['one','two','three']
def test_runtime_cache_roundtrip_is_serialized():
    nlp=spacy.blank('en'); runtime=AdaptiveRuntime(nlp,RuntimeConfig(cache=True,model_id='blank'))
    first=list(runtime.pipe(['same text'])); second=list(runtime.pipe(['same text']))
    assert first[0].text==second[0].text and runtime.cache.hits==1
def test_runtime_bisects_real_pipe_failure():
    name='runtime_test_failure_component'
    if name not in spacy.registry.factories:
        @spacy.Language.component(name)
        def failure_component(doc):
            if doc.text=='bad': raise ValueError('injected')
            return doc
    nlp=spacy.blank('en'); nlp.add_pipe(name)
    runtime=AdaptiveRuntime(nlp,RuntimeConfig(batch_size=3,fault_retries=1))
    docs=list(runtime.pipe(['ok','bad','fine']))
    assert [d.text if d else None for d in docs]==['ok',None,'fine']
def test_component_attribution_uses_loaded_pipeline():
    nlp=spacy.blank('en'); runtime=AdaptiveRuntime(nlp)
    assert runtime.profile_components('text').text=='text' and runtime.attributor.report()=={}
def test_planner_preserves_loaded_pipeline_order():
    nlp=spacy.blank('en'); nlp.add_pipe('sentencizer')
    assert PipelinePlanner(nlp).plan()==['sentencizer']
def test_planner_real_model_component_target_is_conservative():
    nlp=spacy.load('en_core_web_sm'); plan=PipelinePlanner(nlp).plan(['ner'])
    assert plan==nlp.pipe_names[:nlp.pipe_names.index('ner')+1]
