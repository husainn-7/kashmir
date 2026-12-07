import pytest
from intelligence.passage_engine import segment


def test_short_text():
    assert len(segment('Example research text'))==1


def test_long_text_reconstruction():
    text='Example research text. '*500
    assert ''.join(p['text'] for p in segment(text))==text


def test_unicode_preservation():
    text=(chr(1575)+chr(1604)+chr(1593)+chr(1604)+chr(1605)+' ')*1000
    assert ''.join(p['text'] for p in segment(text))==text


def test_passage_offsets():
    text='Example research text. '*500
    for p in segment(text):
        assert text[p['start']:p['end']]==p['text']


def test_maximum_passage_length():
    assert all(len(p['text'])<=600 for p in segment('a'*10000))


def test_empty_input():
    with pytest.raises(ValueError):
        segment('   ')
