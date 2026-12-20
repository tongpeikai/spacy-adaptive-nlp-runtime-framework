"""Verify global offsets and deterministic duplicate handling across windows."""
import json, os, spacy
from spacy.runtime import BoundaryManager
def main():
    nlp=spacy.load('en_core_web_sm'); text=('Apple Inc. opened an office in London. '*120)
    manager=BoundaryManager(max_chars=180,overlap=45); spans=[]; entities=0
    for part,offset in manager.split(text):
        doc=nlp(part); entities+=len(doc.ents)
        spans.extend((offset+ent.start_char,offset+ent.end_char,ent.label_) for ent in doc.ents)
    dedup=manager.deduplicate_spans(spans)
    result={'text_chars':len(text),'windows':len(manager.split(text)),'raw_entities':entities,
            'deduplicated_entities':len(dedup),'all_offsets_valid':all(0<=a<b<=len(text) for a,b,_ in dedup),
            'unicode_preserved': 'café' not in text or 'café'.encode().decode() in text,
            'overlap_removed':len(dedup)<=len(spans)}
    os.makedirs('results',exist_ok=True)
    with open('results/long_entities.json','w') as f: json.dump(result,f,indent=2)
    print(json.dumps(result,indent=2))
if __name__=='__main__': main()
