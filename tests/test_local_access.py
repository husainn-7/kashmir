import pytest
from safeguards.release_guard import require_local_access,ReleaseBlockedError

@pytest.mark.parametrize('client,host',[('127.0.0.1','127.0.0.1:8000'),('::1','[::1]:8000'),('127.0.0.1','localhost')])
def test_local_access_allowed(client,host):
    require_local_access(client,host)

@pytest.mark.parametrize('client,host',[('192.168.1.10','localhost'),('8.8.8.8','localhost'),('127.0.0.1','example.com'),(None,'localhost'),('127.0.0.1',''),('127.0.0.1','localhost.example.com'),('0.0.0.0','localhost')])
def test_external_access_blocked(client,host):
    with pytest.raises(ReleaseBlockedError):
        require_local_access(client,host)
