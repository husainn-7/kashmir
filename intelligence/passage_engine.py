import hashlib


def segment(text,max_chars=600):
    if not isinstance(text,str) or not text.strip():
        raise ValueError('Invalid source text')
    if max_chars<1:
        raise ValueError('Invalid passage size')
    passages=[]
    start=0
    while start<len(text):
        end=min(start+max_chars,len(text))
        if end<len(text):
            boundary=text.rfind(' ',start+1,end)
            if boundary>start+max_chars//2:
                end=boundary+1
        content=text[start:end]
        passages.append(dict(passage_index=len(passages),start=start,end=end,text=content,sha256=hashlib.sha256(content.encode('utf-8')).hexdigest()))
        start=end
    if ''.join(p['text'] for p in passages)!=text:
        raise RuntimeError('Passage reconstruction failed')
    return passages
