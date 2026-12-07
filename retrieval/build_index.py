import sqlite3
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT / 'data/database/kashmir.db'
INDEX=ROOT / 'data/database/research_index.db'

def main():
    source=sqlite3.connect(SOURCE.as_uri()+'?mode=ro',uri=True)
    target=sqlite3.connect(INDEX)
    try:
        target.execute('BEGIN')
        target.execute('DROP TABLE IF EXISTS research_fts')
        target.execute('CREATE VIRTUAL TABLE research_fts USING fts5(record_id UNINDEXED,collection UNINDEXED,language UNINDEXED,content,tokenize=unicode61)')
        rows=source.execute('SELECT r.id,f.collection,f.language,r.original_text FROM source_records r JOIN source_files f ON f.id=r.file_id WHERE r.text_status=? ORDER BY r.id',('STRUCTURALLY_USABLE_UNVERIFIED',))
        total=0
        while True:
            batch=rows.fetchmany(2000)
            if not batch:
                break
            target.executemany('INSERT INTO research_fts VALUES(?,?,?,?)',batch)
            total+=len(batch)
            if total%20000==0:
                print('Indexed:',total,flush=True)
        actual=target.execute('SELECT COUNT(*) FROM research_fts').fetchone()[0]
        expected=source.execute('SELECT COUNT(*) FROM source_records WHERE text_status=?',('STRUCTURALLY_USABLE_UNVERIFIED',)).fetchone()[0]
        if actual!=expected or actual!=total:
            raise RuntimeError('Index accounting mismatch')
        target.commit()
        print('KASHMIR - RESEARCH SEARCH INDEX')
        print('Expected records:',expected)
        print('Indexed records:',actual)
        print('Index integrity:',target.execute('PRAGMA integrity_check').fetchone()[0])
        print('Verification status: UNVERIFIED')
        print('Usage: LOCAL RESEARCH ONLY')
        print('Public release: BLOCKED')
    except Exception:
        target.rollback()
        raise
    finally:
        source.close()
        target.close()

if __name__=='__main__':
    main()
