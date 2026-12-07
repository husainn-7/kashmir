import re
import unicodedata
import hashlib


def normalize_arabic(text):
    if not isinstance(text,str):
        raise TypeError('Expected text string')
    return ' '.join(unicodedata.normalize('NFC',text).split())


def openiti_comparison_text(text):
    text=re.sub(r'^###[ \t]+[|]{3}[ \t]+[0-9]+(?:[ \t]+ms[0-9]+)?[ \t]*\r?\n','',text,count=1)
    text=re.sub(r'^#[ \t]+(?![0-9])','',text,flags=re.M)
    text=re.sub(r'^#[ \t]+[0-9]+[ \t]+','',text,count=1)
    text=re.sub(r'^~~','',text,flags=re.M)
    text=re.sub(r'\bPageV[0-9]+P[0-9]+\b',' ',text)
    text=re.sub(r'\bms[0-9]+\b',' ',text)
    return normalize_arabic(text)


def comparison_fingerprint(text):
    return hashlib.sha256(normalize_arabic(text).encode('utf-8')).hexdigest()
