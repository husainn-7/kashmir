import json
import sqlite3
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]

def main():
    c=sqlite3.connect((ROOT / 'data/database/kashmir.db').as_uri()+'?mode=ro',uri=True)
    c.row_factory=sqlite3.Row
    review=[]
    for p in sorted((ROOT / 'logs').glob('*_unified_alignment.json')):
        d=json.loads(p.read_text(encoding='utf-8'))
        excluded={r['record_id'] for r in d['excluded_records']}
        for path,s in d['datasets'].items():
            selected={r['datasets'][path][0]['record_id'] for r in d['results'] if r['datasets'][path]}
            rows=c.execute('SELECT r.id,r.hadith_number,r.arabic_number,r.record_sha256,r.source_index,r.original_reference FROM source_records r JOIN source_files f ON r.file_id=f.id WHERE f.relative_path=?',(path,)).fetchall()
            missing=[dict(r) for r in rows if r['id'] not in selected and r['id'] not in excluded]
            assert len(missing)==s['source_records']-s['distinct_best_records']
            for r in missing:
                review.append(dict(r,collection=d['collection'],source_file=path,reason='NOT_SELECTED_AS_BEST_MATCH',review_status='PENDING',approved=False))
    c.close()
    assert len({r['id'] for r in review})==len(review)
    (ROOT / 'logs/reverse_coverage_review.json').write_text(json.dumps(review,indent=2),encoding='utf-8')
    print('Records queued:',len(review))
    print('By collection:',dict(Counter(r['collection'] for r in review)))
    print('Approved:',0)

if __name__=='__main__':
    main()
