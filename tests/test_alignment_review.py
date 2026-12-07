from verification.alignment_review import classify_alignment
from verification.textual_similarity import compare_texts
from verification.textual_differences import identify_differences


def record(score=98,number=1):
    return dict(candidate_id='test',number_label=1,datasets=dict(test=[dict(similarity=score,number=number)]))


def test_identical_similarity():
    assert compare_texts('Example','Example')['character_similarity']==100


def test_identical_difference():
    assert identify_differences('Example','Example')==[]


def test_low_similarity_priority():
    assert classify_alignment(record(50))['priority']=='HIGH'


def test_numbering_difference():
    assert any(f['reason']=='NUMBERING_DIFFERENCE' for f in classify_alignment(record(98,2))['flags'])


def test_high_similarity_not_approval():
    r=classify_alignment(record(100))
    assert r['review_status']=='PENDING'
    assert r['verification_status']=='UNVERIFIED'


def test_no_candidate():
    r=record()
    r['datasets']['test']=[]
    assert classify_alignment(r)['priority']=='HIGH'


def test_competing_matches():
    r=record()
    r['datasets']['test'].append(dict(similarity=97,number=2))
    assert any(f['reason']=='COMPETING_MATCHES' for f in classify_alignment(r)['flags'])
