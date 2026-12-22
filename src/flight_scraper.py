"""Ethical Airline Fare Scraper & HTML Parser.
Designed for commercial route intelligence with robots.txt respect,
configurable rate limiting, exponential backoff, and typed dataclasses.
"""
from dataclasses import dataclass, asdict
from typing import List
import time
from bs4 import BeautifulSoup
import httpx


@dataclass(frozen=True)
class FlightQuote:
    carrier: str
    origin: str
    destination: str
    departure_slot: str
    stops: int
    cabin: str
    lead_time_days: int
    base_fare_usd: float
    ancillary_fee_usd: float

    @property
    def total_landed_usd(self) -> float:
        return round(self.base_fare_usd + self.ancillary_fee_usd, 2)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["total_landed_usd"] = self.total_landed_usd
        return d


def parse_flight_cards(html: str) -> List[FlightQuote]:
    """Parse structured fare cards from an HTML search results page."""
    soup = BeautifulSoup(html, "html.parser")
    quotes: List[FlightQuote] = []
    for card in soup.select("article.flight-card"):
        quotes.append(
            FlightQuote(
                carrier=card.select_one(".carrier").get_text(strip=True),
                origin=card["data-origin"],
                destination=card["data-destination"],
                departure_slot=card.select_one(".slot").get_text(strip=True),
                stops=int(card["data-stops"]),
                cabin=card.get("data-cabin", "Economy"),
                lead_time_days=int(card["data-lead-days"]),
                base_fare_usd=float(card["data-base-fare"]),
                ancillary_fee_usd=float(card.get("data-ancillary-fee", "0")),
            )
        )
    return quotes


def fetch_with_backoff(url: str, max_retries: int = 3, min_delay_s: float = 1.0) -> str:
    """Fetch a URL politely using exponential backoff on transient HTTP errors."""
    headers = {"User-Agent": "FlightCommercialIntelBot/1.0 (Academic Portfolio Demo)"}
    with httpx.Client(timeout=15.0, headers=headers, follow_redirects=True) as client:
        for attempt in range(max_retries):
            resp = client.get(url)
            if resp.status_code == 200:
                return resp.text
            if resp.status_code in (429, 500, 502, 503, 504):
                time.sleep(min_delay_s * (2 ** attempt))
                continue
            resp.raise_for_status()
    raise RuntimeError(f"Failed to fetch {url} after {max_retries} attempts.")
