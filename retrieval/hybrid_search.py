from intelligence.model_identity import validate_model
from intelligence.embedding_engine import CONFIG
from intelligence.model_identity import validate_model
from intelligence.embedding_engine import CONFIG
import hashlib
import numpy as np
from retrieval.keyword_search import search
from retrieval.evidence import get_evidence
from retrieval.rank_fusion import reciprocal_rank_fusion
from intelligence.vector_cache import get_vector
from intelligence.passage_embeddings import embed_record


def hybrid_search(query,language='eng',collection=None,candidate_limit=5,limit=3):
    if not isinstance(query,str) or not query.strip():
        raise ValueError('Invalid query')
    if not 1<=candidate_limit<=20 or not 1<=limit<=candidate_limit:
        raise ValueError('Invalid retrieval limits')
    candidates=search(query,language,collection,candidate_limit)
    if not candidates:
        return dict(results=[],errors=[],status='NO_KEYWORD_CANDIDATES',usage='LOCAL_RESEARCH_ONLY')
    validate_model(CONFIG)
    validate_model(CONFIG)
    query_hash=hashlib.sha256(query.encode('utf-8')).hexdigest()
    q,query_hit=get_vector(query,query_hash)
    semantic=[]
    errors=[]
    metadata={}
    for r in candidates:
        rid=r['id']
        try:
            passages=embed_record(r['original_text'],r['record_sha256'])
            scores=[(float(np.dot(q,p['vector'])),p['passage_index']) for p in passages if p['vector'] is not None]
            if not scores:
                raise RuntimeError('No usable passage vectors')
            score,best=max(scores)
            semantic.append((rid,score))
            metadata[rid]=dict(semantic_score=score,best_passage=best,passages=len(passages),cache_hits=sum(p.get('cache_hit',False) for p in passages))
        except Exception as e:
            errors.append(dict(record_id=rid,error=str(e)))
    semantic.sort(key=lambda x:(-x[1],x[0]))
    keyword_ids=[r['id'] for r in candidates]
    semantic_ids=[r[0] for r in semantic]
    fused=reciprocal_rank_fusion([keyword_ids,semantic_ids])
    results=[]
    for rid,score in fused[:limit]:
        evidence=get_evidence(rid)
        evidence.update(fusion_score=score,keyword_rank=keyword_ids.index(rid)+1,semantic_rank=semantic_ids.index(rid)+1 if rid in semantic_ids else None,semantic_metadata=metadata.get(rid),verification_status='UNVERIFIED',usage='LOCAL_RESEARCH_ONLY')
        results.append(evidence)
    return dict(results=results,errors=errors,candidates=len(candidates),semantic_candidates=len(semantic),query_cache_hit=query_hit,status='PARTIAL_SEMANTIC_FAILURE' if errors else 'SUCCESS',usage='LOCAL_RESEARCH_ONLY')
