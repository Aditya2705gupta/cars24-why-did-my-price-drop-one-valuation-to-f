"""Synthetic seller journeys: instant estimate -> home inspection -> dealer auction -> final offer -> accept or walk.
Fixed seed, so it reproduces exactly. Not Cars24 data. Public anchors (RESEARCH.md):
- tier-2 cities were 62% of used-car sales in 2025, metros 38% (Cars24 Gears of Growth Report 2025)
- the auction reaches 20,000+ verified dealers; inspection is 300-point; the estimate draws on 10 lakh+ transactions
- the walk-through (research/teardown.md) showed a 2020 Swift VXI, 40-50k km, estimated at Rs 4.05L-4.48L (about +-5%)
Everything else (finding rates, rupee amounts, bids, seller behaviour) is my assumption, set in the constants below."""
import csv
import math
import random
from pathlib import Path

SEED = 42
N = 4000                      # inspected cars over 8 weeks
DATA = Path(__file__).parent / "data"

METROS = ["Delhi", "Mumbai", "Bengaluru", "Hyderabad", "Chennai"]
TIER2 = ["Jaipur", "Lucknow", "Kochi", "Patna", "Rajkot", "Visakhapatnam", "Agra", "Indore"]
# model: (segment, value when new in Rs, share of cars)
MODELS = {
    "Maruti Swift": ("Hatchback", 720_000, 14), "Hyundai i20": ("Hatchback", 820_000, 10),
    "Maruti Baleno": ("Hatchback", 780_000, 10), "Tata Tiago": ("Hatchback", 620_000, 8),
    "Maruti Wagon R": ("Hatchback", 560_000, 8), "Honda City": ("Sedan", 1_250_000, 8),
    "Maruti Dzire": ("Sedan", 780_000, 8), "Hyundai Verna": ("Sedan", 1_200_000, 5),
    "Hyundai Creta": ("SUV", 1_450_000, 9), "Maruti Brezza": ("SUV", 1_050_000, 8),
    "Tata Nexon": ("SUV", 1_050_000, 7), "Mahindra XUV300": ("SUV", 1_100_000, 5),
}
# item: (category, deduction as share of estimate (low, high), weight, fixable, fix cost as share of deduction)
FINDINGS = {
    "Clutch wear": ("Mechanical", (0.030, 0.050), 10, True, (0.65, 0.95)),
    "Two tyres worn": ("Mechanical", (0.018, 0.028), 14, True, (0.90, 1.15)),
    "Repainted door": ("Cosmetic", (0.012, 0.020), 12, False, None),
    "Dents and scratches": ("Cosmetic", (0.008, 0.022), 16, True, (0.45, 0.75)),
    "Weak battery": ("Mechanical", (0.008, 0.013), 9, True, (0.95, 1.25)),
    "AC not cooling": ("Mechanical", (0.012, 0.028), 7, True, (0.60, 0.90)),
    "Suspension noise": ("Mechanical", (0.015, 0.035), 7, True, (0.70, 1.05)),
    "Service record missing": ("Documents", (0.012, 0.022), 9, False, None),
    "Insurance expired": ("Documents", (0.010, 0.018), 7, True, (1.40, 2.20)),
    "Extra owner on RC": ("Documents", (0.025, 0.040), 5, False, None),
    "Accident repair": ("Mechanical", (0.060, 0.110), 4, False, None),
}
# Seller behaviour today, against the shortfall below the bottom of the estimate (see PLAN.md). Same constants in breakdown.py.
ACCEPT_A, ACCEPT_B = 1.4, 14.0
CONTACT_C, CONTACT_D = -3.5, 17.0


def logistic(x: float) -> float:
    return 1 / (1 + math.exp(-x))


def generate() -> Path:
    rng = random.Random(SEED)
    DATA.mkdir(exist_ok=True)
    names, weights = list(MODELS), [m[2] for m in MODELS.values()]
    items, item_w = list(FINDINGS), [f[2] for f in FINDINGS.values()]
    journeys, deductions = [], []
    for jid in range(1, N + 1):
        tier = "Tier 2" if rng.random() < 0.62 else "Metro"
        city = rng.choice(TIER2 if tier == "Tier 2" else METROS)
        model = rng.choices(names, weights)[0]
        segment, new_value, _ = MODELS[model]
        age = rng.choices(range(2, 13), [6, 10, 12, 12, 12, 11, 10, 9, 7, 6, 5])[0]
        km = max(8_000, int(rng.gauss(11_500 * age, 3_500 * age) // 1000 * 1000))
        mid = new_value * 0.86 ** age * (1 - max(0, km - 11_500 * age) / 1_000_000) * rng.uniform(0.96, 1.04)
        est_low, est_high = round(mid * 0.95, -3), round(mid * 1.05, -3)
        mid = (est_low + est_high) / 2

        # Inspection: older cars have more findings. Each item at most once.
        n_find = min(6, sum(rng.random() < min(0.9, 0.08 + 0.045 * age) for _ in range(6)))
        found = []
        while len(found) < n_find:
            it = rng.choices(items, item_w)[0]
            if it not in found:
                found.append(it)
        ded_total = 0
        for it in found:
            cat, (lo, hi), _, fixable, fix = FINDINGS[it]
            amount = round(mid * rng.uniform(lo, hi), -2)
            fix_cost = round(amount * rng.uniform(*fix), -2) if fixable else 0
            ded_total += amount
            deductions.append([jid, it, cat, int(amount), int(fixable), int(fix_cost)])

        # Auction: dealers bid on the inspected car; more bids pull the top bid up a little. No Cars24 fee in the research.
        n_bids = max(12, int(rng.lognormvariate(math.log(140 if tier == "Metro" else 110), 0.45)))
        market = rng.gauss(0.975 + 0.012 * math.log(n_bids / 120), 0.035)
        highest_bid = round((mid - ded_total) * market, -3)
        final_offer = highest_bid
        holdback = round(rng.uniform(1_000, 6_000), -2) if rng.random() < 0.08 else 0

        shortfall = max(0.0, (est_low - final_offer) / est_low)
        accepted = int(rng.random() < logistic(ACCEPT_A - ACCEPT_B * shortfall))
        contact = int(rng.random() < logistic(CONTACT_C + CONTACT_D * shortfall))
        journeys.append([jid, 1 + (jid - 1) * 8 // N, city, tier, model, segment, 2026 - age, km,
                         int(est_low), int(est_high), int(ded_total), len(found), n_bids, int(highest_bid),
                         int(final_offer), int(holdback), accepted, contact])

    with (DATA / "journeys.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["journey_id", "week", "city", "city_tier", "model", "segment", "car_year", "km", "est_low",
                    "est_high", "deductions_rs", "n_deductions", "n_bids", "highest_bid", "final_offer",
                    "holdback_rs", "accepted", "price_contact"])
        w.writerows(journeys)
    with (DATA / "deductions.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["journey_id", "item", "category", "amount_rs", "fixable", "fix_cost_rs"])
        w.writerows(deductions)
    return DATA / "journeys.csv"


if __name__ == "__main__":
    print(f"wrote {generate()} and {DATA / 'deductions.csv'}")
