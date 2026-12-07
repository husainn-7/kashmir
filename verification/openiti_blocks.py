import hashlib
from verification.openiti_parser import classify


def build_blocks(text,classifier=classify):
    blocks=[]
    offset=0
    for line in text.splitlines(keepends=True):
        kind=classifier(line)
        if kind=='CONTINUATION' and blocks:
            blocks[-1]['text']+=line
            blocks[-1]['end']+=len(line)
        else:
            blocks.append(dict(block_index=len(blocks),kind=kind,start=offset,end=offset+len(line),text=line))
        offset+=len(line)
    for block in blocks:
        block['sha256']=hashlib.sha256(block['text'].encode('utf-8')).hexdigest()
        block['verification_status']='UNVERIFIED'
    if ''.join(b['text'] for b in blocks)!=text:
        raise RuntimeError('Block reconstruction failed')
    return blocks
