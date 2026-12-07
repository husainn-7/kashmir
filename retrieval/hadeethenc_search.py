import sqlite3
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
LANGUAGES=dict(hin='hi',fas='fa',deu='de',ita='it',spa='es',msa='ms',swa='sw')


def search_translations(query,language,limit=20):
    if language not in LANGUAGES:
        raise ValueError('Unsupported language')
    query=query.strip()
    if not query or len(query)>500 or not 1<=limit<=50:
        raise ValueError('Invalid search parameters')
    code=LANGUAGES[language]
    path=ROOT / 'data/raw/hadeethenc' / (code+'_1.sqlite')
    c=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
    c.row_factory=sqlite3.Row
    try:
        rows=c.execute('SELECT * FROM hadeeths WHERE INSTR(LOWER(hadeeth),LOWER(?))>0 OR INSTR(LOWER(title),LOWER(?))>0 ORDER BY id LIMIT ?',(query,query,limit)).fetchall()
        results=[]
        for row in rows:
            r=dict(row)
            r.update(source_name='HadeethEnc',language=language,source_url='https://hadeethenc.com/'+code+'/browse/hadith/'+str(r['id']),coverage='PARTIAL_SELECTED_NARRATIONS',verification_status='UNVERIFIED',usage='LOCAL_RESEARCH_ONLY',collection_mapping='NOT_VERIFIED')
            results.append(r)
        return attach_english(results)
    finally:
        c.close()


def attach_english(results):
    path=ROOT / 'data/raw/hadeethenc/en_1.sqlite'
    c=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
    c.row_factory=sqlite3.Row
    try:
        for r in results:
            en=c.execute('SELECT * FROM hadeeths WHERE id=? AND ar_version=? AND hadeeth_ar=?',(r['id'],r['ar_version'],r['hadeeth_ar'])).fetchone()
            r['english_text']=None
            r['english_status']='UNAVAILABLE'
            if en and en['hadeeth'] and en['hadeeth'].strip():
                r['english_text']=en['hadeeth']
                r['english_status']='SOURCE_VERSION_MATCH'
                r['english_source']='HadeethEnc'
                r['english_version']=en['ar_version']
                r['english_record']=dict(en)
        return results
    finally:
        c.close()
