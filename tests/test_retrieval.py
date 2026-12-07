import pytest
from retrieval.keyword_search import search
from retrieval.evidence import get_evidence

def test_keyword_retrieval():
    assert len(search('patience','eng',limit=3))==3

def test_collection_filter():
    results=search('prayer','eng','bukhari',3)
    assert results
    assert all(r['collection']=='bukhari' for r in results)

def test_language_filter():
    results=search('charity','eng',limit=3)
    assert results
    assert all(r['language']=='eng' for r in results)

def test_nonexistent_query():
    assert search('xyznonexistent987654','eng')==[]

def test_empty_query():
    with pytest.raises(ValueError):
        search('   ')

def test_invalid_limit():
    with pytest.raises(ValueError):
        search('patience',limit=100)

def test_unverified_status():
    results=search('charity','eng',limit=3)
    assert results
    assert all(r['verification_status']=='UNVERIFIED' and r['usage']=='LOCAL_RESEARCH_ONLY' for r in results)

def test_evidence_provenance():
    results=search('charity','eng',limit=1)
    assert results
    r=get_evidence(results[0]['id'])
    assert r['record_sha256']==results[0]['record_sha256']
    assert r['original_text']==results[0]['original_text']
    assert r['revision']
    assert r['verification_status']=='UNVERIFIED'
