import pytest
from retrieval.rank_fusion import reciprocal_rank_fusion


def test_shared_results_rank_highly():
    result=reciprocal_rank_fusion([[1,2,3],[2,1,4]])
    assert set(x[0] for x in result[:2])=={1,2}


def test_empty_rankings():
    assert reciprocal_rank_fusion([[],[]])==[]


def test_duplicate_protection():
    assert reciprocal_rank_fusion([[1,1,1]])==[(1,1/61)]


def test_invalid_constant():
    with pytest.raises(ValueError):
        reciprocal_rank_fusion([[1]],k=0)


def test_deterministic_ranking():
    rankings=[[3,2,1],[1,2,3]]
    assert reciprocal_rank_fusion(rankings)==reciprocal_rank_fusion(rankings)
