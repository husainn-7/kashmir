import sqlite3
from pathlib import Path
from retrieval.evidence import get_evidence

ROOT=Path(__file__).resolve().parents[1]

def find_english_pair(record_id):
    c=sqlite3.connect((ROOT / 'data/database/kashmir.db').as_uri()+'?mode=ro',uri=True)
    c.row_factory=sqlite3.Row
    try:
        r=c.execute('SELECT r.*,f.source_id,f.collection,f.language,f.variant FROM source_records r JOIN source_files f ON r.file_id=f.id WHERE r.id=?',(record_id,)).fetchone()
        if r is None:
            return dict(status='UNAVAILABLE',english=None)
        if r['language']=='eng':
            return dict(status='ALREADY_ENGLISH',english=None)
        keys=[r[k] for k in ('hadith_number','arabic_number','original_reference')]
        if r['language']=='mul' or r['variant']!='primary' or r['text_status']!='STRUCTURALLY_USABLE_UNVERIFIED' or any(v is None or str(v).strip() in ('','null') for v in keys):
            return dict(status='UNAVAILABLE',english=None)
        rows=c.execute('SELECT r.id FROM source_records r JOIN source_files f ON r.file_id=f.id WHERE f.source_id=? AND f.collection=? AND f.language=? AND f.variant=? AND r.hadith_number=? AND r.arabic_number=? AND r.original_reference=? AND r.text_status=?',(r['source_id'],r['collection'],'eng','primary',*keys,'STRUCTURALLY_USABLE_UNVERIFIED')).fetchall()
        if len(rows)!=1:
            return dict(status='UNAVAILABLE',english=None)
        return dict(status='SOURCE_METADATA_MATCH',english=get_evidence(rows[0]['id']),verification_status='UNVERIFIED')
    finally:
        c.close()
