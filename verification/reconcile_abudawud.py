import json
import sqlite3
from pathlib import Path
from collections import defaultdict,Counter
from verification.arabic_comparison import comparison_fingerprint,openiti_comparison_text

ROOT=Path(__file__).resolve().parents[1]

def main():
    candidates=json.loads((ROOT / 'data/processed/openiti_abudawud_candidates.json').read_text(encoding='utf-8'))
    c=sqlite3.connect((ROOT / 'data/database/kashmir.db').as_uri()+'?mode=ro',uri=True)
    rows=c.execute('SELECT r.id,s.name,r.original_text,r.record_sha256,f.relative_path FROM source_records r JOIN source_files f ON r.file_id=f.id JOIN sources s ON f.source_id=s.id WHERE f.collection=? AND f.language IN (?,?)',('abudawud','ara','mul')).fetchall()
    c.close()
    index=defaultdict(list)
    for rid,source,text,sha,path in rows:
        if not text or not text.strip() or chr(65533) in text:
            continue
        index[comparison_fingerprint(text)].append(dict(record_id=rid,source=source,record_sha256=sha,path=path))
    results=[]
    for candidate in candidates:
        text=openiti_comparison_text(candidate['raw_text'])
        matches=index.get(comparison_fingerprint(text),[]) if text else []
        sources=sorted(set(m['source'] for m in matches))
        status='NO_EXACT_MATCH' if not sources else 'ONE_SOURCE_MATCH' if len(sources)==1 else 'MULTIPLE_SOURCE_MATCH'
        results.append(dict(candidate_id=candidate['candidate_id'],number_label=candidate['number_label'],matches=matches,matched_sources=sources,status=status,verification_status='UNVERIFIED'))
    summary=dict(candidates=len(candidates),database_records_examined=len(rows),statuses=dict(Counter(r['status'] for r in results)),independently_verified=0)
    (ROOT / 'logs/abudawud_reconciliation.json').write_text(json.dumps(dict(summary=summary,results=results),ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':
    main()
