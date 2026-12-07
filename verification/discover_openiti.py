import requests
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BASE='https://api.github.com/repos/OpenITI/RELEASE'
AUTHORS=['0256Bukhari','0261Muslim','0273IbnMaja','0275AbuDawud','0279Tirmidhi','0303Nasai']

def fetch(path):
    r=requests.get(BASE+path,timeout=60)
    r.raise_for_status()
    return r.json()

def main():
    results=[]
    for author in AUTHORS:
        print('Discovering:',author,flush=True)
        try:
            entries=fetch('/contents/data/'+author)
            books=[dict(name=e['name'],path=e['path'],type=e['type'],url=e.get('html_url')) for e in entries]
            results.append(dict(author=author,entries=books,status='DISCOVERED'))
            for book in books:
                print(book['name'])
        except Exception as e:
            results.append(dict(author=author,status='DISCOVERY_FAILED',error=str(e)))
            print('Discovery failed:',str(e))
    (ROOT / 'logs/openiti_discovery.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    print('Discovery report saved')

if __name__=='__main__':
    main()
