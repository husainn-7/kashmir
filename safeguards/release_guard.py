class ReleaseBlockedError(PermissionError):
    pass


def require_public_release():
    raise ReleaseBlockedError('KASHMIR: Public retrieval is disabled pending independent textual verification, licensing clearance and scholarly review.')
