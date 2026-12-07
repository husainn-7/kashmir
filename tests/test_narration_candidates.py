from verification.narration_candidates import extract_candidates
from verification.edition_rules import classify_abudawud


def test_candidate_extraction():
    assert len(extract_candidates('# 1 Example\n# 2 Another\n','test'))==2


def test_repeated_labels_preserved():
    rows=extract_candidates('# 1 First\n# 1 Second\n','test')
    assert len(rows)==2
    assert rows[0]['candidate_id']!=rows[1]['candidate_id']


def test_candidate_offsets():
    t='# 1 Example\n~~Continuation\n'
    assert all(t[r['start']:r['end']]==r['raw_text'] for r in extract_candidates(t,'test'))


def test_heading_exclusion():
    t='# 1 '+chr(1603)+chr(1578)+chr(1575)+chr(1576)+' Example\n# 1 Narration\n'
    assert len(extract_candidates(t,'test',classify_abudawud))==1


def test_unverified_status():
    assert extract_candidates('# 1 Example\n','test')[0]['verification_status']=='UNVERIFIED'


def test_deterministic_identity():
    t='# 1 Example\n'
    assert extract_candidates(t,'test')==extract_candidates(t,'test')
