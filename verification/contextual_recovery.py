import json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
LOGS = ROOT / 'logs'

def load(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def book(loc):
    return (loc.get('reference') or {}).get('book')

def usable(t):
    return isinstance(t,str) and bool(t.strip()) and chr(65533) not in t

def main():
    report = load(LOGS / 'cross_source_reconciliation.json')
    targets = load(LOGS / 'recovery_candidates_quarantined.json')
    results = []
    for c in report['collections']:
        name = c['summary']['collection']
        source = ROOT / f'data/raw/ahmedbaset/db/by_book/the_9_books/{name}.json'
        secondary = load(source)['hadiths']
        anchors = sorted([(g['fawaz'][0],g['ahmedbaset'][0]) for g in c['unique_candidates']],key=lambda p:p[0]['source_index'])
        used = {g['ahmedbaset'][0]['source_index'] for g in c['unique_candidates']}
        for item in targets:
            target = item['target']
            if target['collection'] != name:
                continue
            loc = target['locator']
            idx = loc['source_index']
            b = book(loc)
            compatible = [(f,a) for f,a in anchors if b is not None and b == book(f) and b == a.get('chapterId')]
            left = next((p for p in reversed(compatible) if p[0]['source_index'] < idx),None)
            right = next((p for p in compatible if p[0]['source_index'] > idx),None)
            candidates = []
            status = 'INSUFFICIENT_ANCHORS'
            if left and right:
                lo = left[1]['source_index']
                hi = right[1]['source_index']
                if lo >= hi:
                    status = 'ANCHOR_ORDER_CONFLICT'
                else:
                    for j in range(lo+1,hi):
                        r = secondary[j]
                        if j not in used and r.get('chapterId') == b and usable(r.get('arabic')):
                            candidates.append(dict(source_index=j,record=r))
                    status = 'NO_CONTEXTUAL_CANDIDATE' if not candidates else 'SINGLE_CONTEXTUAL_CANDIDATE' if len(candidates)==1 else 'MULTIPLE_CONTEXTUAL_CANDIDATES'
            results.append(dict(collection=name,target=target,left_anchor=left,right_anchor=right,candidates=candidates,status=status,verification_status='UNVERIFIED',approved=False))
    if len(results) != len(targets):
        raise RuntimeError('Recovery target accounting failed')
    output = LOGS / 'contextual_recovery.json'
    output.write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    print('KASHMIR - CONTEXTUAL RECOVERY v0.1.0')
    print('Targets accounted for:',len(results))
    for status,count in Counter(r['status'] for r in results).items():
        print(status,count)
    print('Approved recoveries: 0')
    print('Production release: BLOCKED')
    print('Report saved:',output)

if __name__ == '__main__':
    main()
