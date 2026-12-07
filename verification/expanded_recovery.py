import json
import sqlite3
from pathlib import Path
from collections import Counter,defaultdict

ROOT=Path(__file__).resolve().parents[1]

def main():
    targets=json.loads((ROOT / 'logs/defective_record_review_queue.json').read_text(encoding='utf-8'))
    c=sqlite3.connect((ROOT / 'data/database/kashmir.db').as_uri()+'?mode=ro',uri=True)
    c.row_factory=sqlite3.Row
    print('Building recovery index...',flush=True)
    index=defaultdict(list)
    sql='SELECT r.id,r.file_id,r.hadith_number,r.arabic_number,r.original_reference,r.record_sha256,f.relative_path,f.source_id,f.collection FROM source_records r JOIN source_files f ON r.file_id=f.id WHERE f.language IN (?,?) AND r.text_status=?'
    for row in c.execute(sql,('ara','mul','STRUCTURALLY_USABLE_UNVERIFIED')):
        if row['hadith_number'] is not None:
            index[(row['collection'],row['hadith_number'])].append(row)
    print('Recovery index ready:',len(index),'keys',flush=True)
    results=[]
    for item in targets:
        target=c.execute('SELECT r.*,f.collection,f.relative_path,f.source_id FROM source_records r JOIN source_files f ON r.file_id=f.id WHERE r.id=?',(item['record_id'],)).fetchone()
        if target is None:
            raise RuntimeError('Missing target record')
        rows=[r for r in index.get((target['collection'],target['hadith_number']),[]) if r['file_id']!=target['file_id']]
        candidates=[]
        for row in rows:
            evidence=['HADITH_NUMBER_MATCH']
            if target['arabic_number'] and target['arabic_number']==row['arabic_number']:
                evidence.append('ARABIC_NUMBER_MATCH')
            if target['original_reference'] not in (None,'','null','{}') and target['original_reference']==row['original_reference']:
                evidence.append('REFERENCE_METADATA_MATCH')
            candidates.append(dict(row,evidence=evidence,same_source=target['source_id']==row['source_id'],approved=False))
        candidates.sort(key=lambda r:(-len(r['evidence']),r['id']))
        results.append(dict(record_id=target['id'],collection=target['collection'],target_sha256=target['record_sha256'],candidates=candidates,status='CANDIDATES_FOUND' if candidates else 'NO_CANDIDATES',verification_status='UNVERIFIED',approved=False))
    c.close()
    assert len(results)==len(targets)
    (ROOT / 'logs/expanded_recovery.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    print('Targets accounted for:',len(results))
    print(dict(Counter(r['status'] for r in results)))
    print('Total candidate associations:',sum(len(r['candidates']) for r in results))
    print('Approved replacements: 0')

if __name__=='__main__':
    main()
