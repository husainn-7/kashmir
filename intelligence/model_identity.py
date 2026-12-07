import requests


def validate_model(config):
    r=requests.get('http://localhost:11434/api/tags',timeout=15)
    r.raise_for_status()
    models=r.json().get('models',[])
    model=next((m for m in models if m.get('name')==config['model']),None)
    if model is None:
        raise RuntimeError('Required embedding model unavailable')
    if model.get('digest')!=config['model_digest']:
        raise RuntimeError('Embedding model fingerprint mismatch')
    return True
