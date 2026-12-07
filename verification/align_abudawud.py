import json
import sqlite3
from collections import defaultdict,Counter
from pathlib import Path
from rapidfuzz import fuzz
from verification.arabic_comparison_tiers import comparison_tiers

ROOT=Path(__file__).resolve().parents[1]
WINDOW=5

def main():
    candidates=json.loads((ROOT / 'data/processed/openiti_abudawud_candidates.json').read_text(encoding='utf-8'))
    c=sqlite3.connect((ROOT / 'data/database/kashmir.db').as_uri()+'?mode=ro',uri=True)
    rows=c.execute('SELECT r.id,f.relative_path,r.original_text,r.hadith_number,r.record_sha256 FROM source_records r JOIN source_files f ON r.file_id=f.id WHERE f.collection=? AND f.language IN (?,?)',('abudawud','ara','mul')).fetchall()
    c.close()
    index=defaultdict(lambda:defaultdict(list))
    excluded=[]
    for rid,path,text,num,sha in rows:
        if not text or not text.strip() or chr(65533) in text:
            excluded.append(dict(record_id=rid,path=path,reason='TEXT_DEFECT'))
            continue
        try:
            n=int(num)
        except (ValueError,TypeError):
            excluded.append(dict(record_id=rid,path=path,reason='NUMBER_UNAVAILABLE'))
            continue
        normalized=comparison_tiers(text)['tier3']
        if not normalized:
            excluded.append(dict(record_id=rid,path=path,reason='EMPTY_COMPARISON'))
            continue
        index[path][n].append((rid,normalized,sha))
    results=[]
    for i,r in enumerate(candidates,1):
        label=r['number_label']
        text=comparison_tiers(r['raw_text'],openiti=True)['tier3']
        datasets={}
        for path,numbers in index.items():
            matches=[]
            for n in range(max(1,label-WINDOW),label+WINDOW+1):
                for rid,normalized,sha in numbers.get(n,[]):
                    score=fuzz.ratio(text,normalized) if text else 0.0
                    matches.append(dict(record_id=rid,number=n,similarity=round(score,4),record_sha256=sha))
            matches.sort(key=lambda x:(-x['similarity'],x['record_id']))
            datasets[path]=matches[:3]
        results.append(dict(candidate_id=r['candidate_id'],number_label=label,datasets=datasets,verification_status='UNVERIFIED'))
        if i%500==0:
            print('Processed:',i,'/',len(candidates),flush=True)
    summary={}
    for path in index:
        best=[r['datasets'][path][0] for r in results if r['datasets'][path]]
        summary[path]=dict(candidates_with_matches=len(best),same_label=sum(bool(r['datasets'][path]) and r['datasets'][path][0]['number']==r['number_label'] for r in results),similarity_95_plus=sum(x['similarity']>=95 for x in best),similarity_80_to_95=sum(80<=x['similarity']<95 for x in best),similarity_below_80=sum(x['similarity']<80 for x in best),no_candidates=len(results)-len(best))
    report=dict(candidates=len(results),window=WINDOW,datasets=summary,excluded_records=excluded,results=results,independently_verified=0)
    (ROOT / 'logs/abudawud_alignment.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))
    print('Excluded records:',len(excluded))
    print('Independent verification: PENDING')

if __name__=='__main__':
    main()
