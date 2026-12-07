from verification.openiti_parser import parse_document,classify


def test_document_reconstruction():
    text='######OpenITI#\n#META# sample\n### | Chapter\n# 1 Example\n~~continued\n\nOther material\n'
    assert ''.join(r['text'] for r in parse_document(text))==text


def test_numbered_candidate():
    assert classify('# 123 Example')=='NUMBERED_CANDIDATE'


def test_duplicate_labels_preserved():
    rows=parse_document('# 1 First\n# 1 Second\n')
    assert [r['number_label'] for r in rows]==[1,1]


def test_unnumbered_material_preserved():
    rows=parse_document('# Unnumbered text\nOther text\n')
    assert len(rows)==2
    assert rows[0]['kind']=='UNNUMBERED_PARAGRAPH'
    assert rows[1]['kind']=='UNCLASSIFIED'


def test_offsets():
    text='# 1 Example\n~~Continuation\n'
    for r in parse_document(text):
        assert text[r['start']:r['end']]==r['text']


def test_unicode_and_line_endings():
    text=chr(65279)+chr(1575)+chr(1604)+'\r\n# 1 Example\r\n'
    assert ''.join(r['text'] for r in parse_document(text))==text
