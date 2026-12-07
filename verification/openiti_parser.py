import re
import hashlib


def classify(line):
    if not line.strip():
        return 'BLANK'
    if line.startswith('######OpenITI#'):
        return 'SIGNATURE'
    if line.startswith('#META#'):
        return 'METADATA'
    if line.startswith('###'):
        return 'HEADING'
    if re.match(r'^#\s+([0-9]+)\s+',line):
        return 'NUMBERED_CANDIDATE'
    if line.startswith('~~'):
        return 'CONTINUATION'
    if line.startswith('# '):
        return 'UNNUMBERED_PARAGRAPH'
    return 'UNCLASSIFIED'


def parse_document(text):
    records=[]
    offset=0
    for i,line in enumerate(text.splitlines(keepends=True)):
        kind=classify(line)
        match=re.match(r'^#\s+([0-9]+)\s+',line) if kind=='NUMBERED_CANDIDATE' else None
        records.append(dict(line_index=i,start=offset,end=offset+len(line),kind=kind,number_label=int(match.group(1)) if match else None,page_markers=re.findall(r'PageV[0-9]+P[0-9]+',line),text=line))
        offset+=len(line)
    if ''.join(r['text'] for r in records)!=text:
        raise RuntimeError('Document reconstruction failed')
    return records
