import json
import sqlite3
import hashlib
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / 'data/database/kashmir.db'
COLLECTIONS = ['bukhari','muslim','abudawud','tirmidhi','nasai','ibnmajah']

def dump(v):
    return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))

def sha(v):
    return hashlib.sha256(v).hexdigest()

def status(t):
    if not isinstance(t,str) or not t.strip():
        return 'EMPTY_OR_INVALID'
    if chr(65533) in t:
        return 'CORRUPTED_UNICODE'
    return 'STRUCTURALLY_USABLE_UNVERIFIED'

def ingest(conn,sid,path,collection,language,variant,field,expected_hash=None):
    raw=path.read_bytes()
    digest=sha(raw)
    if expected_hash is not None and digest != expected_hash:
        raise RuntimeError(f'Audited file changed: {path}')
    data=json.loads(raw.decode('utf-8-sig'))
    records=data['hadiths']
    relative=path.relative_to(ROOT).as_posix()
    conn.execute('INSERT OR IGNORE INTO source_files(source_id,relative_path,collection,language,variant,sha256,record_count) VALUES(?,?,?,?,?,?,?)',(sid,relative,collection,language,variant,digest,len(records)))
    fid=conn.execute('SELECT id FROM source_files WHERE source_id=? AND relative_path=? AND sha256=?',(sid,relative,digest)).fetchone()[0]
    for i,r in enumerate(records):
        original=dump(r)
        text=r.get(field)
        conn.execute('INSERT OR IGNORE INTO source_records(file_id,source_index,original_json,record_sha256,original_text,hadith_number,arabic_number,original_reference,text_status) VALUES(?,?,?,?,?,?,?,?,?)',(fid,i,original,sha(original.encode('utf-8')),text if isinstance(text,str) else None,dump(r.get('hadithnumber',r.get('idInBook'))),dump(r.get('arabicnumber')),dump(r.get('reference',r.get('chapterId'))),status(text)))
        rid=conn.execute('SELECT id FROM source_records WHERE file_id=? AND source_index=?',(fid,i)).fetchone()[0]
        grades=r.get('grades')
        if isinstance(grades,list):
            for gi,g in enumerate(grades):
                scholar=g.get('name') if isinstance(g,dict) else None
                grade=g.get('grade') if isinstance(g,dict) else None
                conn.execute('INSERT OR IGNORE INTO scholarly_grades(record_id,grade_index,scholar,grade,original_json) VALUES(?,?,?,?,?)',(rid,gi,scholar,grade,dump(g)))
    actual=conn.execute('SELECT COUNT(*) FROM source_records WHERE file_id=?',(fid,)).fetchone()[0]
    if actual != len(records):
        raise RuntimeError(f'Record count mismatch: {relative}')
    print(relative,actual,'records',flush=True)
    return actual

def main():
    registry=json.loads((ROOT / 'configs/source_registry.json').read_text(encoding='utf-8'))
    audit=json.loads((ROOT / 'logs/integrity_audit.json').read_text(encoding='utf-8'))
    conn=sqlite3.connect(DB)
    conn.execute('PRAGMA foreign_keys=ON')
    total=0
    try:
        conn.execute('BEGIN')
        for s in registry['sources']:
            revision=subprocess.check_output(['git','-C',str(ROOT / s['local_path']),'rev-parse','HEAD'],text=True).strip()
            if revision != s['commit']:
                raise RuntimeError('Source revision changed')
            conn.execute('INSERT OR IGNORE INTO sources(name,repository,revision,licence_status) VALUES(?,?,?,?)',(s['name'],s['repository'],revision,s['licence_status']))
            sid=conn.execute('SELECT id FROM sources WHERE repository=? AND revision=?',(s['repository'],revision)).fetchone()[0]
            if s['local_path'].endswith('fawaz'):
                for f in audit['files']:
                    path=ROOT / f['file']
                    m=re.fullmatch(r'([a-z]{3})-([a-z]+)([0-9]*)[.]json',path.name)
                    if not m or m.group(2) not in COLLECTIONS:
                        raise RuntimeError(f'Unexpected audited file: {path}')
                    language,collection,variant=m.groups()
                    total+=ingest(conn,sid,path,collection,language,variant or 'primary','text',f['file_sha256'])
            elif s['local_path'].endswith('ahmedbaset'):
                for collection in COLLECTIONS:
                    path=ROOT / f'data/raw/ahmedbaset/db/by_book/the_9_books/{collection}.json'
                    total+=ingest(conn,sid,path,collection,'mul','primary','arabic')
            else:
                raise RuntimeError('Unknown source')
        if conn.execute('PRAGMA foreign_key_check').fetchall():
            raise RuntimeError('Foreign key integrity failure')
        conn.commit()
        print('INGESTION COMPLETE')
        print('Records processed:',total)
        for table in ['sources','source_files','source_records','scholarly_grades','verification_reviews']:
            print(table,conn.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0])
        print('Production release:',conn.execute('SELECT status FROM release_control WHERE id=1').fetchone()[0])
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == '__main__':
    main()
