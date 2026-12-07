import json
import sqlite3
from pathlib import Path
from collections import defaultdict,Counter
from verification.arabic_comparison_tiers import comparison_tiers

ROOT=Path(__file__).resolve().parents[1]
TIERS=('tier1','tier2','tier3')

def main():
    candidates=json.loads((ROOT / 'data/processed/openiti_abudawud_candidates.json').read_text(encoding='utf-8'))
    c=sqlite3.connect((ROOT / 'data/database/kashmir.db').as_uri()+'?mode=ro',uri=True)
    rows=c.execute('SELECT r.id,s.name,r.original_text,r.record_sha256,f.relative_path FROM source_records r JOIN source_files f ON r.file_id=f.id JOIN sources s ON f.source_id=s.id WHERE f.collection=? AND f.language IN (?,?)',('abudawud','ara','mul')).fetchall()
    c.close()
    indexes={t:defaultdict(list) for t in TIERS}
    excluded=0
    for rid,source,text,sha,path in rows:
        if not text or not text.strip() or chr(65533) in text:
            excluded+=1
            continue
        values=comparison_tiers(text)
        for tier,value in values.items():
            if value:
                indexes[tier][value].append(dict(record_id=rid,source=source,path=path,record_sha256=sha))
    results=[]
    for candidate in candidates:
        values=comparison_tiers(candidate['raw_text'],openiti=True)
        matches={t:indexes[t].get(values[t],[]) for t in TIERS}
        strongest=next((t for t in TIERS if matches[t]),'NO_MATCH')
        results.append(dict(candidate_id=candidate['candidate_id'],number_label=candidate['number_label'],strongest_match=strongest,matches=matches,verification_status='UNVERIFIED'))
    summary=dict(candidates=len(candidates),database_records=len(rows),excluded_database_records=excluded,strongest_matches=dict(Counter(r['strongest_match'] for r in results)),matches_by_tier={t:sum(bool(r['matches'][t]) for r in results) for t in TIERS},independently_verified=0)
    (ROOT / 'logs/abudawud_tiered_reconciliation.json').write_text(json.dumps(dict(summary=summary,results=results),ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':
    main()
