import re
import hashlib
from verification.openiti_blocks import build_blocks
from verification.openiti_parser import classify


def extract_candidates(text,version,classifier=classify):
    document_sha=hashlib.sha256(text.encode('utf-8')).hexdigest()
    blocks=build_blocks(text,classifier)
    candidates=[]
    for b in blocks:
        if b['kind']!='NUMBERED_CANDIDATE':
            continue
        m=re.match(r'^#\s+([0-9]+)\s+',b['text'])
        if not m:
            raise RuntimeError('Candidate numbering mismatch')
        identity=hashlib.sha256((version+':'+document_sha+':'+str(b['start'])).encode('utf-8')).hexdigest()
        candidates.append(dict(candidate_id=identity,version=version,document_sha256=document_sha,block_index=b['block_index'],number_label=int(m.group(1)),start=b['start'],end=b['end'],raw_text=b['text'],block_sha256=b['sha256'],verification_status='UNVERIFIED',usage='LOCAL_RESEARCH_ONLY'))
    return candidates
