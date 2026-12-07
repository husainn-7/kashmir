import hashlib
from verification.extract_tirmidhi import extract

SAMPLE='### ||| 1\n# First\n### ||| 2 ms0001\n# Second\n### ||| 2\n# Variant\n### || Chapter\n'

def test_numbered_headings():
    assert [r['number_label'] for r in extract(SAMPLE)]==[1,2,2]

def test_source_offsets():
    assert all(SAMPLE[r['start']:r['end']]==r['raw_text'] for r in extract(SAMPLE))

def test_hash_integrity():
    assert all(hashlib.sha256(r['raw_text'].encode('utf-8')).hexdigest()==r['block_sha256'] for r in extract(SAMPLE))

def test_repetitions_preserved():
    rows=extract(SAMPLE)
    assert len({r['candidate_id'] for r in rows})==3

def test_chapter_boundary():
    assert 'Chapter' not in extract(SAMPLE)[-1]['raw_text']
