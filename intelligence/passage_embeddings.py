from intelligence.vector_cache import get_vector
from intelligence.passage_engine import segment
import hashlib


def embed_passage(text,start=0,record_sha256=None):
    if not text.strip():
        return [dict(start=start,end=start+len(text),text=text,status='WHITESPACE_ONLY',vector=None)]
    try:
        vector,cache_hit=get_vector(text,record_sha256)
        return [dict(start=start,end=start+len(text),text=text,status='EMBEDDED',vector=vector,cache_hit=cache_hit)]
    except RuntimeError as e:
        if 'input length exceeds the context length' not in str(e):
            raise
        if len(text)<=1:
            raise
        middle=len(text)//2
        return embed_passage(text[:middle],start,record_sha256)+embed_passage(text[middle:],start+middle,record_sha256)


def embed_record(text,record_sha256=None):
    if record_sha256 is None:
        record_sha256=hashlib.sha256(text.encode('utf-8')).hexdigest()
    results=[]
    for passage in segment(text):
        results.extend(embed_passage(passage['text'],passage['start'],record_sha256))
    if ''.join(p['text'] for p in results)!=text:
        raise RuntimeError('Source reconstruction failed')
    for i,p in enumerate(results):
        p['passage_index']=i
        p['sha256']=hashlib.sha256(p['text'].encode('utf-8')).hexdigest()
    return results
