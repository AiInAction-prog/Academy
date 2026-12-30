import unittest
from datetime import datetime, timezone
from types import SimpleNamespace

from bot.broker import TopstepXClient

NEWEST_FIRST = [
    {"t": "2026-11-10T15:32:00+00:00", "c": 3},
    {"t": "2026-11-10T15:31:00+00:00", "c": 2},
    {"t": "2026-11-10T15:30:00+00:00", "c": 1},
]


def make_client(response):
    client = TopstepXClient(SimpleNamespace(base_url="https://example.invalid"))
    client._post = lambda path, payload: response
    return client


class BarOrderTests(unittest.TestCase):
    def test_recent_bars_come_back_oldest_first(self):
        bars = make_client({"success": True, "bars": NEWEST_FIRST}).retrieve_bars("CON.F.US.MNQ")
        self.assertEqual([b["c"] for b in bars], [1, 2, 3])

    def test_window_bars_come_back_oldest_first(self):
        start = datetime(2026, 11, 10, 15, 0, tzinfo=timezone.utc)
        end = datetime(2026, 11, 10, 16, 0, tzinfo=timezone.utc)
        bars = make_client(list(NEWEST_FIRST)).retrieve_bars_between("CON.F.US.MNQ", start, end)
        self.assertEqual([b["c"] for b in bars], [1, 2, 3])

    def test_quote_uses_the_latest_bar(self):
        quote = make_client({"success": True, "bars": NEWEST_FIRST}).get_quote("CON.F.US.MNQ")
        self.assertEqual(quote.last, 3)


if __name__ == "__main__":
    unittest.main()
