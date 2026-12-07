def classify_alignment(record):
    flags=[]
    high=0
    for path,matches in record['datasets'].items():
        if not matches:
            flags.append(dict(dataset=path,reason='NO_CANDIDATE'))
            continue
        best=matches[0]
        if best['similarity']>=95:
            high+=1
        if best['similarity']<80:
            flags.append(dict(dataset=path,reason='LOW_SIMILARITY'))
        if best['number']!=record['number_label']:
            flags.append(dict(dataset=path,reason='NUMBERING_DIFFERENCE'))
        if len(matches)>1 and best['similarity']-matches[1]['similarity']<=2:
            flags.append(dict(dataset=path,reason='COMPETING_MATCHES'))
    if high==0:
        flags.append(dict(reason='NO_HIGH_SIMILARITY_MATCH'))
    urgent=any(f['reason'] in ('LOW_SIMILARITY','NO_CANDIDATE','NO_HIGH_SIMILARITY_MATCH') for f in flags)
    return dict(candidate_id=record['candidate_id'],number_label=record['number_label'],priority='HIGH' if urgent else 'STANDARD',high_similarity_datasets=high,flags=flags,datasets=record['datasets'],review_status='PENDING',verification_status='UNVERIFIED')
