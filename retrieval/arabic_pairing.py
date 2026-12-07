import sqlite3
from pathlib import Path
from retrieval.evidence import get_evidence

ROOT=Path(__file__).resolve().parents[1]


def find_arabic_pair(record_id):
    c=sqlite3.connect((ROOT / 'data/database/kashmir.db').as_uri()+'?mode=ro',uri=True)
    c.row_factory=sqlite3.Row
    try:
        r=c.execute('SELECT r.*,f.source_id,f.collection,f.language FROM source_records r JOIN source_files f ON r.file_id=f.id WHERE r.id=?',(record_id,)).fetchone()
        if r is None:
            return dict(status='RECORD_NOT_FOUND',arabic=None)
        if r['language']=='ara':
            return dict(status='ALREADY_ARABIC',arabic=None)
        if r['language']=='mul' or r['text_status']!='STRUCTURALLY_USABLE_UNVERIFIED':
            return dict(status='PAIRING_UNAVAILABLE',arabic=None)
        keys=[r[k] for k in ('hadith_number','arabic_number','original_reference')]
        if any(v is None or str(v).strip() in ('','null') for v in keys):
            return dict(status='INSUFFICIENT_REFERENCE',arabic=None)
        matches=c.execute('SELECT r.id FROM source_records r JOIN source_files f ON r.file_id=f.id WHERE f.source_id=? AND f.collection=? AND f.language=? AND f.variant=? AND r.hadith_number=? AND r.arabic_number=? AND r.original_reference=? AND r.text_status=?',(r['source_id'],r['collection'],'ara','primary',*keys,'STRUCTURALLY_USABLE_UNVERIFIED')).fetchall()
        if len(matches)!=1:
            return dict(status='AMBIGUOUS_PAIR' if matches else 'NO_PAIR',arabic=None)
        return dict(status='SOURCE_METADATA_MATCH',arabic=get_evidence(matches[0]['id']),verification_status='UNVERIFIED')
    finally:
        c.close()
