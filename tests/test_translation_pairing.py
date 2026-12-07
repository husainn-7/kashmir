import pytest
from retrieval.english_pairing import find_english_pair
from retrieval.arabic_pairing import find_arabic_pair
from retrieval.hadeethenc_search import search_translations

@pytest.mark.parametrize('rid,expected',[(304829,135119),(26435,117168),(502,104098),(50171,128998),(41238,127628),(51374,130201)])
def test_known_english_pair(rid,expected):
    r=find_english_pair(rid)
    assert r['status']=='SOURCE_METADATA_MATCH'
    assert r['english']['id']==expected
    assert r['verification_status']=='UNVERIFIED'

@pytest.mark.parametrize('rid',[30778,5776,55936,48801,57139])
def test_alternative_arabic_pair_rejected(rid):
    r=find_english_pair(rid)
    assert r['status']=='UNAVAILABLE'
    assert r['english'] is None

def test_known_arabic_pair():
    r=find_arabic_pair(135119)
    assert r['status']=='SOURCE_METADATA_MATCH'
    assert r['arabic']['id']==62057
    assert r['verification_status']=='UNVERIFIED'

def test_missing_record():
    assert find_english_pair(-1)['english'] is None
    assert find_arabic_pair(-1)['arabic'] is None

@pytest.mark.parametrize('language,query',[('msa','haji'),('deu','Allah'),('spa','Allah'),('ita','Allah'),('swa','Allah'),('hin','\u0905'),('fas','\u0627')])
def test_hadeethenc_english_integrity(language,query):
    results=search_translations(query,language,limit=5)
    assert results
    for r in results:
        if r['english_text']:
            en=r['english_record']
            assert en['id']==r['id']
            assert en['ar_version']==r['ar_version']
            assert en['hadeeth_ar']==r['hadeeth_ar']
            assert en['hadeeth']==r['english_text']
            assert r['english_status']=='SOURCE_VERSION_MATCH'
        else:
            assert r['english_status']=='UNAVAILABLE'
