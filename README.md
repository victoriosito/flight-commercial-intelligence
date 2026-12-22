# Flight Data Web Scraping & Commercial Fare Intelligence

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![BeautifulSoup4](https://img.shields.io/badge/BeautifulSoup4-HTML_Parsing-10b981)](https://www.crummy.com/software/BeautifulSoup/)
[![httpx](https://img.shields.io/badge/httpx-Backoff_Client-0ea5e9)](https://www.python-httpx.org/)
[![Commercial Analytics](https://img.shields.io/badge/Focus-Pricing_%26_Route_Strategy-f59e0b)](#executive-insights)

A **competitive fare intelligence & commercial analytics pipeline** demonstrating ethical airline web scraping (`httpx` + `BeautifulSoup4` with exponential backoff and offline unit-test fixtures) paired with pricing-elasticity modeling across **4,800 multi-carrier flight quotes**.

> **Portfolio Note:** To keep this repository reproducible and respectful of third-party site policies, `tests/test_scraper.py` validates HTML extraction against an offline fixture and `commercial_analysis.py` analyzes a synthetic LATAM/international route benchmark.

---

## Executive Insights

### 1. Booking Window Fare Elasticity
![Booking Window Price Curve](./reports/figures/01_booking_window_price_curve.png)

### 2. Route White-Space Opportunity Matrix
![Route White-Space Matrix](./reports/figures/02_route_whitespace_opportunity_matrix.png)

### 3. Carrier Base Fare vs Ancillary Fee Unbundling
![Carrier Ancillary Spread](./reports/figures/03_carrier_ancillary_unbundling_spread.png)

### 4. Departure Slot × Day-of-Week Pricing Power
![Departure Slot Heatmap](./reports/figures/04_departure_slot_margin_heatmap.png)

---

## Commercial Action Items
- **Optimal Marketing Timing:** Launch ad spend 21–45 days pre-departure where price elasticity maximizes conversion without sacrificing yield.
- **High-Yield White-Space Corridors:** Target underserved long-haul routes (`VVI-MAD`, `VVI-PTY`) with corporate B2B travel packages.
- **Total-Price Positioning:** Advertise **all-in landed fares** to counter low-cost unbundled ancillary fees.

---

## Reproducibility & Tests

```bash
pip install -r requirements.txt
python -m unittest tests/test_scraper.py
python src/commercial_analysis.py
```

---

## Author

**Victor Arellano** · B2B & Consultative Tech Sales · Commercial BI & Systems Engineering  
[LinkedIn](https://www.linkedin.com/in/victor-arellano-guzman/) · [victorfer2000@gmail.com](mailto:victorfer2000@gmail.com)
