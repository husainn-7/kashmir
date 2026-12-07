import pytest
from unittest.mock import patch,Mock
from intelligence.model_identity import validate_model

CONFIG=dict(model='test-model',model_digest='expected-digest')

def response(models):
    r=Mock()
    r.json.return_value=dict(models=models)
    return r

def test_correct_fingerprint():
    with patch('intelligence.model_identity.requests.get',return_value=response([dict(name='test-model',digest='expected-digest')])):
        assert validate_model(CONFIG) is True

def test_incorrect_fingerprint():
    with patch('intelligence.model_identity.requests.get',return_value=response([dict(name='test-model',digest='wrong-digest')])):
        with pytest.raises(RuntimeError,match='fingerprint mismatch'):
            validate_model(CONFIG)

def test_unavailable_model():
    with patch('intelligence.model_identity.requests.get',return_value=response([])):
        with pytest.raises(RuntimeError,match='unavailable'):
            validate_model(CONFIG)
