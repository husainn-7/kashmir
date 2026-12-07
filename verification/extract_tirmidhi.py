import re
import json
import hashlib
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
VERSION='0279Tirmidhi.Sunan.JK000140-ara1.completed'

def extract(text):
    digest=hashlib.sha256(text.encode('utf-8')).hexdigest()
    headings=list(re.finditer(r'(?m)^###[ 	]+\|+[ 	]*[^\r\n]*',text))
    rows=[]
    for i,m in enumerate(headings):
        label=re.fullmatch(r'###[ 	]+\|{3}[ 	]+([0-9]+)(?:[ 	]+ms[0-9]+)?[ 	]*',m.group())
        if label is None:
            continue
        start=m.start()
        end=headings[i+1].start() if i+1<len(headings) else len(text)
        raw=text[start:end]
        identity=hashlib.sha256((VERSION+':'+digest+':'+str(start)).encode('utf-8')).hexdigest()
        rows.append(dict(candidate_id=identity,version=VERSION,document_sha256=digest,number_label=int(label.group(1)),start=start,end=end,raw_text=raw,block_sha256=hashlib.sha256(raw.encode('utf-8')).hexdigest(),verification_status='UNVERIFIED',usage='LOCAL_RESEARCH_ONLY'))
    return rows

def main():
    p=next((ROOT / 'data/raw/openiti').rglob(VERSION))
    text=p.read_bytes().decode('utf-8')
    rows=extract(text)
    counts=Counter(r['number_label'] for r in rows)
    assert rows
    assert len(set(r['candidate_id'] for r in rows))==len(rows)
    assert all(text[r['start']:r['end']]==r['raw_text'] for r in rows)
    target=ROOT / 'data/processed/openiti_tirmidhi_candidates.json'
    target.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Candidates:',len(rows))
    print('Unique labels:',len(counts))
    print('Repeated labels:',len(rows)-len(counts))
    print('Label range:',min(counts),max(counts))
    print('Missing labels within range:',sorted(set(range(min(counts),max(counts)+1))-set(counts)))
    print('Valid source offsets: True')
    print('Verification status: UNVERIFIED')

if __name__=='__main__':
    main()
