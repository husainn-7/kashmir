from rapidfuzz import fuzz
from verification.arabic_comparison_tiers import comparison_tiers


def compare_texts(reference,source):
    a=comparison_tiers(reference,openiti=True)['tier3']
    b=comparison_tiers(source)['tier3']
    if not a or not b:
        raise ValueError('Empty comparison text')
    return dict(character_similarity=round(fuzz.ratio(a,b),4),partial_similarity=round(fuzz.partial_ratio(a,b),4),token_sort_similarity=round(fuzz.token_sort_ratio(a,b),4),reference_characters=len(a),source_characters=len(b),verification_status='UNVERIFIED')
