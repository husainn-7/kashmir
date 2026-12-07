from intelligence.model_identity import validate_model
import json
import requests
import numpy as np
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CONFIG=json.loads((ROOT / 'configs/embedding.json').read_text(encoding='utf-8'))

def embed(texts):
    validate_model(CONFIG)
    if isinstance(texts,str):
        texts=[texts]
    if not isinstance(texts,list) or not texts:
        raise ValueError('Input must contain at least one text')
    if any(not isinstance(t,str) or not t.strip() for t in texts):
        raise ValueError('Invalid embedding input')
    if len(texts)>CONFIG['batch_size']:
        raise ValueError('Batch size exceeded')
    response=requests.post(CONFIG['endpoint'],json=dict(model=CONFIG['model'],input=texts,truncate=False,options=dict(num_gpu=0,num_ctx=CONFIG['context_length'])),timeout=300)
    if not response.ok:
        raise RuntimeError(f'Ollama HTTP {response.status_code}: {response.text}')
    data=response.json()
    if data.get('model')!=CONFIG['model']:
        raise RuntimeError('Unexpected embedding model')
    vectors=np.asarray(data['embeddings'],dtype=np.float32)
    if vectors.shape!=(len(texts),CONFIG['dimensions']):
        raise RuntimeError('Unexpected embedding dimensions')
    if not np.isfinite(vectors).all():
        raise RuntimeError('Invalid numerical values in embeddings')
    norms=np.linalg.norm(vectors,axis=1,keepdims=True)
    if np.any(norms<=0):
        raise RuntimeError('Zero magnitude embedding')
    return vectors/norms

def similarity(a,b):
    a=np.asarray(a,dtype=np.float32)
    b=np.asarray(b,dtype=np.float32)
    if a.shape!=b.shape or a.ndim!=1:
        raise ValueError('Incompatible vectors')
    denominator=float(np.linalg.norm(a)*np.linalg.norm(b))
    if denominator<=0:
        raise ValueError('Zero magnitude vector')
    return float(np.dot(a,b)/denominator)
