from retrieval.hybrid_search import hybrid_search
from retrieval.evidence import get_evidence


def test_hybrid_no_candidates():
    result=hybrid_search('xyznonexistent987654')
    assert result['results']==[]
    assert result['status']=='NO_KEYWORD_CANDIDATES'


def test_hybrid_retrieval():
    result=hybrid_search('patience',candidate_limit=5,limit=3)
    assert result['status']=='SUCCESS'
    assert len(result['results'])==3
    assert result['errors']==[]


def test_hybrid_source_preservation():
    result=hybrid_search('patience',candidate_limit=5,limit=3)
    for r in result['results']:
        original=get_evidence(r['id'])
        assert r['original_text']==original['original_text']
        assert r['record_sha256']==original['record_sha256']


def test_hybrid_verification_labels():
    result=hybrid_search('patience',candidate_limit=5,limit=3)
    assert result['results']
    assert all(r['verification_status']=='UNVERIFIED' and r['usage']=='LOCAL_RESEARCH_ONLY' for r in result['results'])
