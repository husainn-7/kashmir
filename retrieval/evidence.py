import sqlite3
import json
from pathlib import Path
from contextlib import closing

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT / 'data/database/kashmir.db'

def get_evidence(record_id):
    with closing(sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)) as conn:
        conn.row_factory=sqlite3.Row
        row=conn.execute('SELECT r.*,f.collection,f.language,f.variant,f.relative_path,f.sha256 AS file_sha256,s.name AS source_name,s.repository,s.revision,s.licence_status FROM source_records r JOIN source_files f ON f.id=r.file_id JOIN sources s ON s.id=f.source_id WHERE r.id=?',(record_id,)).fetchone()
        if row is None:
            raise LookupError('Source record not found')
        item=dict(row)
        for key in ['hadith_number','arabic_number','original_reference','original_json']:
            if item[key] is not None:
                item[key]=json.loads(item[key])
        item['scholarly_grades']=[dict(g) for g in conn.execute('SELECT scholar,grade,original_json,verification_status FROM scholarly_grades WHERE record_id=? ORDER BY grade_index',(record_id,))]
        item['verification_status']='UNVERIFIED'
        item['usage']='LOCAL_RESEARCH_ONLY'
        return item
