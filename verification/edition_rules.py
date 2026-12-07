import re
from verification.openiti_parser import classify


def classify_abudawud(line):
    if re.match(r'^#\s+\|+',line):
        return 'CHAPTER_HEADING_CANDIDATE'
    if re.match(r'^#\s+[0-9]+\s+'+chr(1603)+chr(1578)+chr(1575)+chr(1576)+r'(?:\s|$)',line):
        return 'BOOK_HEADING_CANDIDATE'
    return classify(line)
