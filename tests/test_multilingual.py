import pytest
from retrieval.keyword_search import search
from retrieval.hadeethenc_search import search_translations

ORIGINAL_CASES=[('ara','\u0627\u0644\u0644\u0647'),('eng','Allah'),('urd','\u0627\u0644\u0644\u0647'),('ben','\u0986\u09b2\u09cd\u09b2\u09be\u09b9'),('tur','Allah'),('ind','Allah'),('fra','Allah'),('rus','\u0410\u043b\u043b\u0430\u0445')]

ADDITIONAL_CASES=[('hin','\u0905'),('fas','\u0627'),('deu','Allah'),('ita','Allah'),('spa','Allah'),('msa','haji'),('swa','Allah')]

@pytest.mark.parametrize('language,query',ORIGINAL_CASES)
def test_original_language_retrieval(language,query):
    results=search(query,language=language,limit=3)
    assert results
    assert len(results)<=3
    for r in results:
        assert r['language']==language
        assert r['original_text'].strip()
        assert r['verification_status']=='UNVERIFIED'
        assert r['usage']=='LOCAL_RESEARCH_ONLY'

@pytest.mark.parametrize('language,query',ADDITIONAL_CASES)
def test_additional_language_retrieval(language,query):
    results=search_translations(query,language,limit=3)
    assert results
    assert len(results)<=3
    for r in results:
        assert r['language']==language
        assert r['hadeeth'].strip()
        assert r['hadeeth_ar'].strip()
        assert r['source_name']=='HadeethEnc'
        assert r['verification_status']=='UNVERIFIED'
        assert r['usage']=='LOCAL_RESEARCH_ONLY'
        assert r['collection_mapping']=='NOT_VERIFIED'
        assert r['coverage']=='PARTIAL_SELECTED_NARRATIONS'
