import json
import hashlib
import requests
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
REVISION='cfc4157a3cf2054c0888f133970a4eaa3e22e58c'
BASE='https://raw.githubusercontent.com/OpenITI/RELEASE/'

def main():
    discovery=json.loads((ROOT / 'logs/openiti_editions.json').read_text(encoding='utf-8'))
    results=[]
    for book in discovery:
        for e in book['entries']:
            if e['type']!='file':
                continue
            url=BASE+REVISION+'/'+e['path']
            target=ROOT / 'data/raw/openiti' / e['path']
            item=dict(book=book['book'],source_path=e['path'],url=url,revision=REVISION,expected_git_sha=e['sha'],verification_status='UNVERIFIED',redistribution_approved=False)
            try:
                response=requests.get(url,timeout=120)
                response.raise_for_status()
                raw=response.content
                if len(raw)!=e['size']:
                    raise RuntimeError('File size mismatch')
                git_sha=hashlib.sha1(('blob '+str(len(raw))+chr(0)).encode('utf-8')+raw).hexdigest()
                if git_sha!=e['sha']:
                    raise RuntimeError('Git blob fingerprint mismatch')
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(raw)
                item.update(status='DOWNLOADED',bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),local_path=target.relative_to(ROOT).as_posix())
                print('Downloaded:',e['name'],len(raw),'bytes',flush=True)
            except Exception as ex:
                item.update(status='FAILED',error=str(ex))
                print('Failed:',e['name'],str(ex),flush=True)
            results.append(item)
    (ROOT / 'logs/openiti_download_manifest.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    print('DOWNLOAD SUMMARY:',dict(Counter(r['status'] for r in results)))
    print('Total downloaded bytes:',sum(r.get('bytes',0) for r in results))
    print('Religious verification: PENDING')
    print('Public release: BLOCKED')

if __name__=='__main__':
    main()
