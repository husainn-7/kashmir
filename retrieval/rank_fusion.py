def reciprocal_rank_fusion(rankings,k=60):
    if k<=0:
        raise ValueError('Ranking constant must be positive')
    scores={}
    for ranking in rankings:
        seen=set()
        for rank,record_id in enumerate(ranking,1):
            if record_id in seen:
                continue
            seen.add(record_id)
            scores[record_id]=scores.get(record_id,0.0)+1.0/(k+rank)
    return sorted(scores.items(),key=lambda item:(-item[1],item[0]))
