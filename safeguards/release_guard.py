class ReleaseBlockedError(PermissionError):
    pass


def require_public_release():
    raise ReleaseBlockedError('KASHMIR: Public retrieval is disabled pending independent textual verification, licensing clearance and scholarly review.')


def require_local_access(client_host,host_header):
    allowed_clients={'127.0.0.1','::1'}
    allowed_hosts={'localhost','127.0.0.1','[::1]'}
    host=host_header.lower().strip()
    if host.startswith('['):
        host=host.split(']',1)[0]+']'
    else:
        host=host.split(':',1)[0]
    if client_host not in allowed_clients or host not in allowed_hosts:
        require_public_release()
