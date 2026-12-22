"""Generates a 4,800-quote multi-carrier commercial route fare benchmark and
produces 4 high-resolution 300-DPI executive charts for pricing, marketing
timing, ancillary unbundling, and route white-space analysis.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
FIGS = ROOT / "reports" / "figures"
PROC.mkdir(parents=True, exist_ok=True)
FIGS.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", context="notebook")
rng = np.random.default_rng(7)

ROUTES = [
    ("VVI-MIA", 460, 0.22, 3),
    ("VVI-MAD", 890, 0.18, 2),
    ("VVI-GRU", 265, 0.16, 5),
    ("VVI-LIM", 290, 0.14, 4),
    ("LPB-LIM", 240, 0.12, 4),
    ("LPB-SCL", 320, 0.15, 3),
    ("VVI-EZE", 340, 0.19, 3),
    ("VVI-PTY", 410, 0.17, 2),
]
CARRIERS = [
    ("LATAM", 1.08, 42),
    ("Copa Airlines", 1.12, 38),
    ("BoA", 0.96, 30),
    ("GOL", 0.88, 62),
    ("Avianca", 0.94, 58),
]
SLOTS = ["00:00-06:00", "06:00-12:00", "12:00-18:00", "18:00-24:00"]
DOWS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def main() -> None:
    rows = []
    for _ in range(4800):
        route, base_ref, vol, comp_freq = ROUTES[int(rng.integers(0, len(ROUTES)))]
        carrier, mult, anc_base = CARRIERS[int(rng.integers(0, len(CARRIERS)))]
        lead = int(rng.choice([1, 3, 7, 14, 21, 30, 45, 60, 90]))
        slot = SLOTS[int(rng.integers(0, len(SLOTS)))]
        dow = DOWS[int(rng.integers(0, len(DOWS)))]
        # Elasticity curve: last-minute fares surge sharply
        lead_mult = 1.0 + 0.58 * np.exp(-lead / 14.0) - 0.12 * (lead >= 45)
        dow_mult = 1.12 if dow in ("Thu", "Fri", "Sun") else (0.93 if dow in ("Tue", "Wed") else 1.0)
        slot_mult = 1.09 if slot == "06:00-12:00" else (0.91 if slot == "00:00-06:00" else 1.0)
        base_fare = round(max(95.0, base_ref * mult * lead_mult * dow_mult * slot_mult * rng.normal(1.0, vol * 0.4)), 2)
        ancillary = round(max(0.0, anc_base * rng.uniform(0.75, 1.35)), 2)
        rows.append({
            "route": route,
            "carrier": carrier,
            "lead_time_days": lead,
            "departure_slot": slot,
            "day_of_week": dow,
            "competitor_freq_daily": comp_freq,
            "base_fare_usd": base_fare,
            "ancillary_fee_usd": ancillary,
            "total_landed_usd": round(base_fare + ancillary, 2),
        })
    df = pd.DataFrame(rows)
    df.to_csv(PROC / "route_fare_benchmark.csv", index=False)

    # --- FIG 1: Booking Window Price Elasticity ---
    fig, ax = plt.subplots(figsize=(10, 4.8), dpi=300)
    curve = df.groupby(["lead_time_days", "route"], as_index=False)["total_landed_usd"].mean()
    top_routes = ["VVI-MAD", "VVI-MIA", "VVI-PTY", "VVI-GRU"]
    sns.lineplot(data=curve[curve["route"].isin(top_routes)], x="lead_time_days", y="total_landed_usd", hue="route", marker="o", linewidth=2.2, ax=ax)
    ax.set_title("Booking Window Fare Elasticity (Days Before Departure vs Total Ticket Price)", fontsize=12.5, fontweight="bold")
    ax.set_xlabel("Booking Lead Time (Days Before Departure)")
    ax.set_ylabel("Mean Total Landed Fare (USD)")
    plt.tight_layout()
    plt.savefig(FIGS / "01_booking_window_price_curve.png", dpi=300)
    plt.close()

    # --- FIG 2: Route White-Space Opportunity Matrix ---
    rm = df.groupby("route", as_index=False).agg(
        avg_fare=("total_landed_usd", "mean"),
        fare_std=("total_landed_usd", "std"),
        comp_freq=("competitor_freq_daily", "first"),
    )
    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=300)
    sc = ax.scatter(rm["comp_freq"], rm["avg_fare"], s=rm["fare_std"] * 4.5, alpha=0.78, c=rm["avg_fare"], cmap="viridis", edgecolors="black")
    for _, r in rm.iterrows():
        ax.text(r["comp_freq"] + 0.08, r["avg_fare"] + 12, r["route"], fontsize=9.5, fontweight="bold")
    ax.set_title("Route White-Space Matrix (Yield vs Daily Competitor Frequency)", fontsize=12.5, fontweight="bold")
    ax.set_xlabel("Competitor Daily Frequency (Lower = Less Saturated)")
    ax.set_ylabel("Average Total Landed Fare (USD)")
    plt.colorbar(sc, label="Yield Proxy (USD)")
    plt.tight_layout()
    plt.savefig(FIGS / "02_route_whitespace_opportunity_matrix.png", dpi=300)
    plt.close()

    # --- FIG 3: Carrier Ancillary Unbundling Spread ---
    cm = df.groupby("carrier", as_index=False)[["base_fare_usd", "ancillary_fee_usd"]].mean().sort_values("base_fare_usd")
    fig, ax = plt.subplots(figsize=(9.5, 4.8), dpi=300)
    ax.barh(cm["carrier"], cm["base_fare_usd"], color="#0ea5e9", label="Base Fare (USD)")
    ax.barh(cm["carrier"], cm["ancillary_fee_usd"], left=cm["base_fare_usd"], color="#f59e0b", label="Baggage & Ancillaries (USD)")
    ax.set_title("Carrier Pricing Strategy: Base Fare vs Ancillary Fee Unbundling", fontsize=12.5, fontweight="bold")
    ax.set_xlabel("Mean Ticket Cost (USD)")
    ax.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(FIGS / "03_carrier_ancillary_unbundling_spread.png", dpi=300)
    plt.close()

    # --- FIG 4: Day-of-Week x Departure Slot Margin Heatmap ---
    piv = df.pivot_table(index="departure_slot", columns="day_of_week", values="total_landed_usd", aggfunc="mean")[DOWS]
    fig, ax = plt.subplots(figsize=(9.8, 4.6), dpi=300)
    sns.heatmap(piv, annot=True, fmt=".0f", cmap="YlGnBu", cbar_kws={"label": "Avg Fare (USD)"}, ax=ax)
    ax.set_title("Pricing Power Heatmap: Departure Window × Day of Week", fontsize=12.5, fontweight="bold")
    ax.set_xlabel("")
    ax.set_ylabel("Departure Slot")
    plt.tight_layout()
    plt.savefig(FIGS / "04_departure_slot_margin_heatmap.png", dpi=300)
    plt.close()

    print(f"FLIGHT_ANALYSIS_OK: quotes={len(df)}")


if __name__ == "__main__":
    main()
