import sqlite3
import argparse
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
INDEX=ROOT / 'data/database/research_index.db'
SOURCE=ROOT / 'data/database/kashmir.db'

def search(query,language=None,collection=None,limit=10):
    if not isinstance(query,str) or not query.strip():
        raise ValueError('Empty query')
    if len(query)>500:
        raise ValueError('Query too long')
    if not 1<=limit<=50:
        raise ValueError('Limit must be between 1 and 50')
    terms=query.split()
    if language=='eng':
        stopwords={'a','an','the','to','of','in','on','at','for','with','during','towards','toward','about','is','are','was','were','and','or'}
        filtered=[t for t in terms if t.lower() not in stopwords]
        if filtered:
            terms=filtered
    q=' OR '.join(chr(34)+t.replace(chr(34),chr(34)*2)+chr(34) for t in terms)
    sql='SELECT record_id,bm25(research_fts) AS score FROM research_fts WHERE research_fts MATCH ?'
    params=[q]
    if language:
        sql+=' AND language=?'
        params.append(language)
    if collection:
        sql+=' AND collection=?'
        params.append(collection)
    if language=='ara':
        sql+=' ORDER BY CASE WHEN record_id IN (SELECT r.id FROM corpus.source_records r JOIN corpus.source_files f ON r.file_id=f.id WHERE f.language=\'ara\' AND f.variant=\'primary\') THEN 0 ELSE 1 END,score,record_id LIMIT ?'
    else:
        sql+=' ORDER BY score,record_id LIMIT ?'
    params.append(limit)
    with sqlite3.connect(INDEX.as_uri()+'?mode=ro',uri=True) as idx, sqlite3.connect(SOURCE.as_uri()+'?mode=ro',uri=True) as src:
        src.row_factory=sqlite3.Row
        if language=='ara':
            idx.execute('ATTACH DATABASE ? AS corpus',(SOURCE.as_uri()+'?mode=ro',))
        hits=[]
        if language=='eng' and len(terms)>1:
            strict_query=' AND '.join(chr(34)+t.replace(chr(34),chr(34)*2)+chr(34) for t in terms)
            strict_params=[strict_query]+params[1:]
            hits=idx.execute(sql,strict_params).fetchall()
        if len(hits)<limit:
            seen={rid for rid,score in hits}
            fallback=idx.execute(sql,params).fetchall()
            hits.extend((rid,score) for rid,score in fallback if rid not in seen)
        hits=hits[:limit]
        results=[]
        for rid,score in hits:
            row=src.execute('SELECT r.id,r.original_text,r.hadith_number,r.arabic_number,r.original_reference,r.record_sha256,r.source_index,f.collection,f.language,f.relative_path,f.sha256 AS file_sha256,s.revision FROM source_records r JOIN source_files f ON f.id=r.file_id JOIN sources s ON s.id=f.source_id WHERE r.id=? AND r.text_status=?',(rid,'STRUCTURALLY_USABLE_UNVERIFIED')).fetchone()
            if row is None:
                raise RuntimeError('Search index inconsistent with source database')
            item=dict(row)
            item.update(score=score,verification_status='UNVERIFIED',usage='LOCAL_RESEARCH_ONLY')
            results.append(item)
        return results

def main():
    p=argparse.ArgumentParser(description='KASHMIR local research search')
    p.add_argument('query')
    p.add_argument('--language',default='eng')
    p.add_argument('--collection',default=None)
    p.add_argument('--limit',type=int,default=5)
    args=p.parse_args()
    results=search(args.query,args.language,args.collection,args.limit)
    print('KASHMIR - LOCAL RESEARCH SEARCH')
    print('UNVERIFIED SOURCE MATERIAL - NOT RELIGIOUS GUIDANCE')
    print('Results:',len(results))
    for r in results:
        print(json.dumps(r,ensure_ascii=True,indent=2))

if __name__=='__main__':
    main()
