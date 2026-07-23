import pytest

from app.retry import fetch_from_index_with_retry
from app.source import TemporarySourceError


class FakeSource:

    def fetch_from_index(self, index):
        raise TemporarySourceError()
        yield


def test_retry():

    with pytest.raises(TemporarySourceError):
        fetch_from_index_with_retry(
            FakeSource(),
            0
        )