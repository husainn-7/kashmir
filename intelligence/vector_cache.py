from intelligence.model_identity import validate_model
import sqlite3
import hashlib
import json
import numpy as np
from pathlib import Path
from contextlib import closing
from intelligence.embedding_engine import embed,CONFIG

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT / 'data/database/vector_cache.db'
MODEL_KEY=hashlib.sha256(json.dumps(CONFIG,sort_keys=True).encode('utf-8')).hexdigest()

def initialize():
    with closing(sqlite3.connect(DB)) as c:
        c.execute('CREATE TABLE IF NOT EXISTS vectors (cache_key TEXT PRIMARY KEY,record_sha256 TEXT NOT NULL,text_sha256 TEXT NOT NULL,model_key TEXT NOT NULL,dimensions INTEGER NOT NULL,vector BLOB NOT NULL,created_at TEXT DEFAULT CURRENT_TIMESTAMP)')
        c.commit()

def get_vector(text,record_sha256):
    initialize()
    text_sha=hashlib.sha256(text.encode('utf-8')).hexdigest()
    key=hashlib.sha256((record_sha256+text_sha+MODEL_KEY).encode('utf-8')).hexdigest()
    with closing(sqlite3.connect(DB)) as c:
        row=c.execute('SELECT dimensions,vector FROM vectors WHERE cache_key=?',(key,)).fetchone()
        if row is not None:
            v=np.frombuffer(row[1],dtype='float32').copy()
            if row[0]!=CONFIG['dimensions'] or v.shape!=(CONFIG['dimensions'],) or not np.isfinite(v).all() or not np.isclose(np.linalg.norm(v),1.0,atol=0.0001):
                raise RuntimeError('Invalid cached vector')
            return v,True
        validate_model(CONFIG)
        v=embed(text)[0].astype('float32')
        c.execute('INSERT OR IGNORE INTO vectors(cache_key,record_sha256,text_sha256,model_key,dimensions,vector) VALUES(?,?,?,?,?,?)',(key,record_sha256,text_sha,MODEL_KEY,len(v),v.tobytes()))
        c.commit()
        return v,False

def stats():
    initialize()
    with closing(sqlite3.connect(DB)) as c:
        return dict(vectors=c.execute('SELECT COUNT(*) FROM vectors').fetchone()[0],bytes=DB.stat().st_size)
