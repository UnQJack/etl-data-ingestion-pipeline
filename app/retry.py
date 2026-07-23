import logging

from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log,
)

from app.source import (
    TemporarySourceError,
    RateLimitError,
)

logger = logging.getLogger(__name__)


@retry(
    retry=retry_if_exception_type(
        (TemporarySourceError, RateLimitError)
    ),
    stop=stop_after_attempt(5),
    wait=wait_exponential(
        multiplier=1,
        min=1,
        max=10,
    ),
    before_sleep=before_sleep_log(logger, logging.WARNING),
    reraise=True,
)
def fetch_from_index_with_retry(source, start_index):
    """
    Reads records from the source with automatic retry.

    Retries are performed for transient failures
    (timeouts, 5xx errors, rate limiting)
    using exponential backoff.
    """
    return list(source.fetch_from_index(start_index))