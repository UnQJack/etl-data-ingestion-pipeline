import json
import os
import random
import time


class RateLimitError(Exception):
    """Simulate rate limiting (HTTP 429)."""
    pass


class TemporarySourceError(Exception):
    """Simulate a temporary error (HTTP 500 / timeout)."""
    pass


class DataSource:
    def __init__(self):
        self.source_file = os.getenv(
            "SOURCE_FILE",
            "simulated_source/data.json"
        )

    def _simulate_failures(self):
        """
        Simulates the behavior of a real source.

        Approximately:
        - 10% timeouts / 5xx errors
        - 5% rate limiting
        """

        r = random.random()

        if r < 0.10:
            raise TemporarySourceError(
                "Temporary source failure (timeout)"
            )

        if r < 0.15:
            raise RateLimitError(
                "Rate limit exceeded"
            )

    def fetch_records(self):
        """
        Returns all records from the JSON file.

        Potential transient errors are simulated before reading.
        """

        self._simulate_failures()

        with open(self.source_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        return data

    def fetch_from_index(self, start_index):
        """
        Return only the records starting from the checkpoint.
        """

        records = self.fetch_records()

        for index in range(start_index, len(records)):
            yield index, records[index]

    @staticmethod
    def respect_rate_limit():
        """
        Simulate the inability to read the source very quickly.
        """

        time.sleep(0.1)