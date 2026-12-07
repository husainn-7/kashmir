import pytest
from safeguards.release_guard import ReleaseBlockedError, require_public_release


def test_public_release_blocked():
    with pytest.raises(ReleaseBlockedError):
        require_public_release()


def test_release_error_is_permission_error():
    assert issubclass(ReleaseBlockedError, PermissionError)
