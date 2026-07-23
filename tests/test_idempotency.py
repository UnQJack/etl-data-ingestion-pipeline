from datetime import datetime


def test_newer_version():

    old = datetime.fromisoformat(
        "2026-07-20T10:00:00"
    )

    new = datetime.fromisoformat(
        "2026-07-22T10:00:00"
    )

    assert new > old