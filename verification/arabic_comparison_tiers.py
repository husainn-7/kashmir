import re
import unicodedata
from verification.arabic_comparison import normalize_arabic,openiti_comparison_text


def remove_technical_markup(text):
    text=re.sub(re.escape(chr(92))+r'\s*[0-9]+\s*'+re.escape(chr(92))+r'\s*$','',text)
    text=text.replace(chr(42),' ')
    return normalize_arabic(text)


def relaxed_arabic(text):
    text=unicodedata.normalize('NFC',text)
    text=''.join(c for c in text if unicodedata.category(c) not in ('Mn','Me') and c!=chr(1600))
    text=''.join(' ' if unicodedata.category(c).startswith('P') else c for c in text)
    return normalize_arabic(text)


def comparison_tiers(text,openiti=False):
    strict=openiti_comparison_text(text) if openiti else normalize_arabic(text)
    cleaned=remove_technical_markup(strict) if openiti else strict
    return dict(tier1=strict,tier2=cleaned,tier3=relaxed_arabic(cleaned))
