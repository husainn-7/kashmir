from verification.openiti_blocks import build_blocks
from verification.edition_rules import classify_abudawud


def test_block_reconstruction():
    t='# 1 Example\n~~Continuation\n# 2 Another\n'
    assert ''.join(b['text'] for b in build_blocks(t))==t


def test_continuation_grouping():
    b=build_blocks('# 1 Example\n~~Continuation\n')
    assert len(b)==1


def test_duplicate_labels_preserved():
    assert len(build_blocks('# 1 First\n# 1 Second\n'))==2


def test_block_offsets():
    t='# 1 Example\n~~Continuation\n\nUnknown material\n'
    assert all(t[b['start']:b['end']]==b['text'] for b in build_blocks(t))


def test_chapter_heading():
    assert classify_abudawud('# | 1 Chapter')=='CHAPTER_HEADING_CANDIDATE'


def test_book_heading():
    assert classify_abudawud('# 1 '+chr(1603)+chr(1578)+chr(1575)+chr(1576)+' Example')=='BOOK_HEADING_CANDIDATE'


def test_unclassified_material_preserved():
    t='Unknown material\n~~Continuation\n'
    assert ''.join(b['text'] for b in build_blocks(t))==t
