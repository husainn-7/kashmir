from difflib import SequenceMatcher
from verification.arabic_comparison_tiers import comparison_tiers


def identify_differences(reference,source):
    a=comparison_tiers(reference,openiti=True)['tier3']
    b=comparison_tiers(source)['tier3']
    matcher=SequenceMatcher(None,a,b,autojunk=False)
    differences=[]
    for operation,i,j,k,l in matcher.get_opcodes():
        if operation!='equal':
            differences.append(dict(operation=operation,reference_start=i,reference_end=j,source_start=k,source_end=l,reference_text=a[i:j],source_text=b[k:l]))
    return differences
