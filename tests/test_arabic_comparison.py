from verification.arabic_comparison_tiers import comparison_tiers,remove_technical_markup,relaxed_arabic


def test_trailing_annotation():
    t='Example '+chr(92)+' 1 '+chr(92)
    assert remove_technical_markup(t)=='Example'


def test_diacritic_insensitive_comparison():
    a=chr(1576)+chr(1614)
    b=chr(1576)
    assert relaxed_arabic(a)==relaxed_arabic(b)


def test_different_letters_preserved():
    assert relaxed_arabic(chr(1576))!=relaxed_arabic(chr(1578))


def test_original_preserved():
    t='# 1 Example\n~~Continuation\n'
    original=t
    comparison_tiers(t,openiti=True)
    assert t==original


def test_different_words_not_equal():
    assert relaxed_arabic('First word')!=relaxed_arabic('Second word')


def test_tier_structure():
    assert set(comparison_tiers('Example'))=={'tier1','tier2','tier3'}
