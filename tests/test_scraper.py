"""Offline deterministic unit tests for flight fare HTML parsing."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from flight_scraper import parse_flight_cards


class TestFlightScraper(unittest.TestCase):
    def test_parse_sample_results(self):
        fixture = ROOT / "tests" / "fixtures" / "sample_search_results.html"
        quotes = parse_flight_cards(fixture.read_text(encoding="utf-8"))
        self.assertEqual(len(quotes), 3)
        self.assertEqual(quotes[0].carrier, "BoA")
        self.assertEqual(quotes[0].origin, "VVI")
        self.assertEqual(quotes[0].destination, "MIA")
        self.assertAlmostEqual(quotes[0].total_landed_usd, 485.0)
        self.assertEqual(quotes[1].lead_time_days, 30)
        self.assertEqual(quotes[2].stops, 0)


if __name__ == "__main__":
    unittest.main()
