import json
from pathlib import Path
from collections import Counter
from verification.narration_candidates import extract_candidates

ROOT=Path(__file__).resolve().parents[1]
VERSIONS={
    'bukhari':'0256Bukhari.Sahih.JK000110-ara1.completed',
    'muslim':'0261Muslim.Sahih.JK000109-ara1',
    'ibnmajah':'0273IbnMaja.Sunan.JK000141-ara1',
    'nasai':'0303Nasai.SunanSughra.JK000130-ara1.mARkdown'
}

def main():
    summary={}
    for collection,version in VERSIONS.items():
        p=next((ROOT / 'data/raw/openiti').rglob(version))
        text=p.read_bytes().decode('utf-8')
        rows=extract_candidates(text,version)
        counts=Counter(r['number_label'] for r in rows)
        assert len(set(r['candidate_id'] for r in rows))==len(rows)
        assert all(text[r['start']:r['end']]==r['raw_text'] for r in rows)
        target=ROOT / ('data/processed/openiti_'+collection+'_candidates.json')
        target.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
        summary[collection]=dict(version=version,candidates=len(rows),unique_labels=len(counts),repeated_labels=len(rows)-len(counts),valid_offsets=True,verification_status='UNVERIFIED')
        print(collection,summary[collection],flush=True)
    (ROOT / 'logs/reference_candidate_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')

if __name__=='__main__':
    main()
