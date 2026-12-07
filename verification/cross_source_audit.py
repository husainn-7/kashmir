import json
import hashlib
from pathlib import Path
from collections import defaultdict
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
FAWAZ = ROOT / 'data/raw/fawaz/editions'
AHMED = ROOT / 'data/raw/ahmedbaset/db/by_book/the_9_books'
OUTPUT = ROOT / 'logs/cross_source_reconciliation.json'
COLLECTIONS = ['bukhari', 'muslim', 'abudawud', 'tirmidhi', 'nasai', 'ibnmajah']

def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))['hadiths']

def normalise(text):
    return ' '.join(text.split()) if isinstance(text, str) else ''

def usable(text):
    return isinstance(text, str) and bool(text.strip()) and chr(65533) not in text

def checksum(record):
    return hashlib.sha256(json.dumps(record, ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()

def inventory(records, path, field):
    groups = defaultdict(list)
    entries = []
    for i, record in enumerate(records):
        loc = {'source_file': path.relative_to(ROOT).as_posix(), 'source_index': i, 'record_sha256': checksum(record), 'hadithnumber': record.get('hadithnumber'), 'arabicnumber': record.get('arabicnumber'), 'reference': record.get('reference'), 'id': record.get('id'), 'idInBook': record.get('idInBook'), 'chapterId': record.get('chapterId'), 'bookId': record.get('bookId'), 'usable_text': usable(record.get(field))}
        entries.append(loc)
        if loc['usable_text']:
            groups[normalise(record[field])].append(loc)
    return groups, entries

def reconcile(c):
    fp = FAWAZ / f'ara-{c}.json'
    ap = AHMED / f'{c}.json'
    f = load(fp)
    a = load(ap)
    fg, fi = inventory(f, fp, 'text')
    ag, ai = inventory(a, ap, 'arabic')
    unique, ambiguous = [], []
    linked_f, linked_a = set(), set()
    for text in sorted(fg.keys() & ag.keys()):
        left, right = fg[text], ag[text]
        entry = {'comparison_sha256': hashlib.sha256(text.encode('utf-8')).hexdigest(), 'fawaz': left, 'ahmedbaset': right, 'verification_status': 'UNVERIFIED'}
        if len(left) == 1 and len(right) == 1:
            unique.append(entry)
        else:
            ambiguous.append(entry)
        linked_f.update(r['source_index'] for r in left)
        linked_a.update(r['source_index'] for r in right)
    uf = [r for r in fi if r['source_index'] not in linked_f]
    ua = [r for r in ai if r['source_index'] not in linked_a]
    assert len(linked_f) + len(uf) == len(f)
    assert len(linked_a) + len(ua) == len(a)
    summary = dict(collection=c, fawaz_records=len(f), ahmedbaset_records=len(a), unique_candidates=len(unique), ambiguous_groups=len(ambiguous), fawaz_unresolved=len(uf), ahmedbaset_unresolved=len(ua), fawaz_accounted_for=len(fi), ahmedbaset_accounted_for=len(ai), independently_verified=0)
    return dict(summary=summary, unique_candidates=unique, ambiguous_groups=ambiguous, fawaz_unresolved=uf, ahmedbaset_unresolved=ua)

def main():
    print('=' * 72)
    print('KASHMIR - CROSS-SOURCE RECONCILIATION v0.1.0')
    print('=' * 72)
    results = []
    for c in COLLECTIONS:
        result = reconcile(c)
        results.append(result)
        print()
        print(c.upper())
        for key, value in result['summary'].items():
            print(f'  {key}: {value}')
        print('  Source accounting: PASSED')
    totals = {k: sum(r['summary'][k] for r in results) for k in results[0]['summary'] if k != 'collection'}
    report = dict(timestamp_utc=datetime.now(timezone.utc).isoformat(), collections=results, totals=totals, release_status='BLOCKED')
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print()
    print('FINAL SUMMARY')
    for k, v in totals.items():
        print(f'{k}: {v:,}')
    print('Production release: BLOCKED')
    print(f'Report saved: {OUTPUT}')

if __name__ == '__main__':
    main()
