import json
import sqlite3
import argparse
from pathlib import Path
from collections import defaultdict,Counter
from rapidfuzz import fuzz
from verification.arabic_comparison_tiers import comparison_tiers

ROOT=Path(__file__).resolve().parents[1]
COLLECTIONS=['bukhari','muslim','abudawud','tirmidhi','nasai','ibnmajah']

def shingles(text):
    words=text.split()
    return set(tuple(words[i:i+3]) for i in range(len(words)-2))

def align(collection):
    refs=json.loads((ROOT / ('data/processed/openiti_'+collection+'_candidates.json')).read_text(encoding='utf-8'))
    c=sqlite3.connect((ROOT / 'data/database/kashmir.db').as_uri()+'?mode=ro',uri=True)
    rows=c.execute('SELECT r.id,f.relative_path,r.original_text,r.hadith_number,r.record_sha256 FROM source_records r JOIN source_files f ON r.file_id=f.id WHERE f.collection=? AND f.language IN (?,?)',(collection,'ara','mul')).fetchall()
    c.close()
    datasets=defaultdict(list)
    excluded=[]
    for rid,path,text,num,sha in rows:
        if not text or not text.strip() or chr(65533) in text:
            excluded.append(dict(record_id=rid,path=path,reason='TEXT_DEFECT'))
            continue
        normalized=comparison_tiers(text)['tier3']
        if not normalized:
            excluded.append(dict(record_id=rid,path=path,reason='EMPTY_COMPARISON'))
            continue
        datasets[path].append((rid,num,sha,normalized))
    results=[dict(candidate_id=r['candidate_id'],number_label=r['number_label'],datasets={},verification_status='UNVERIFIED') for r in refs]
    normalized_refs=[comparison_tiers(r['raw_text'],openiti=True)['tier3'] for r in refs]
    summary={}
    for path,records in datasets.items():
        print('Dataset:',path,flush=True)
        exact=defaultdict(list)
        numbers=defaultdict(list)
        inverted=defaultdict(list)
        for i,(rid,num,sha,text) in enumerate(records):
            exact[text].append(i)
            try:
                numbers[int(num)].append(i)
            except (ValueError,TypeError):
                pass
            for key in shingles(text):
                inverted[key].append(i)
        for j,(ref,text) in enumerate(zip(refs,normalized_refs)):
            label=ref['number_label']
            pool=set(exact.get(text,[])) if text else set()
            if text:
                for n in range(max(1,label-5),label+6):
                    pool.update(numbers.get(n,[]))
                votes=Counter()
                for key in sorted(shingles(text),key=lambda k:(len(inverted.get(k,[])),k))[:40]:
                    hits=inverted.get(key,[])
                    if len(hits)<=500:
                        votes.update(hits)
                pool.update(i for i,v in votes.most_common(30))
            matches=[]
            for i in sorted(pool):
                rid,num,sha,source=records[i]
                matches.append(dict(record_id=rid,number=num,record_sha256=sha,similarity=round(fuzz.ratio(text,source),4),normalized_exact=text==source))
            matches.sort(key=lambda x:(-x['similarity'],x['record_id']))
            results[j]['datasets'][path]=matches[:3]
            if (j+1)%1000==0:
                print(collection,j+1,'/',len(refs),flush=True)
        best=[r['datasets'][path][0] for r in results if r['datasets'][path]]
        summary[path]=dict(source_records=len(records),matched_candidates=len(best),normalized_exact=sum(x['normalized_exact'] for x in best),similarity_95_plus=sum(x['similarity']>=95 for x in best),similarity_80_to_95=sum(80<=x['similarity']<95 for x in best),similarity_below_80=sum(x['similarity']<80 for x in best),no_candidates=len(refs)-len(best),distinct_best_records=len({x['record_id'] for x in best}))
    report=dict(collection=collection,reference_candidates=len(refs),source_records=len(rows),excluded_records=excluded,datasets=summary,results=results,independently_verified=0,verification_status='UNVERIFIED')
    (ROOT / ('logs/'+collection+'_unified_alignment.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))
    print('Excluded records:',len(excluded))
    print('Independent verification: PENDING')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('collection',choices=COLLECTIONS+['all'])
    args=p.parse_args()
    for collection in COLLECTIONS if args.collection=='all' else [args.collection]:
        align(collection)

if __name__=='__main__':
    main()
