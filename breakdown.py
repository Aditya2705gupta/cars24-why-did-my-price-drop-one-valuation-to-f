"""The valuation-to-final-offer breakdown: the bridge per car, the seller model, the sizing and the A/B size.
Writes app/breakdown.json for the prototype. Synthetic data from generate_dataset.py; every rate is my assumption.

Seller model (same constants as generate_dataset.py): a seller reacts to the shortfall below the bottom of the online
range. Today they see one number, so the whole shortfall counts. With the breakdown, each rupee of the drop that an
itemised inspection finding explains counts only at K (the share a seller still holds against the offer); the part no
finding explains (a weak auction) still counts in full."""
import json
import math
from pathlib import Path

import pandas as pd

from generate_dataset import ACCEPT_A, ACCEPT_B, CONTACT_C, CONTACT_D

ROOT = Path(__file__).parent
K = 0.50   # assumption: share of an itemised deduction the seller still holds against the offer
BUCKETS = ["Inside the range", "0 to 5% below", "5 to 10% below", "10 to 15% below", "15% or more below"]
REASONS = {  # one plain line per finding, shown when the seller opens it
    "Clutch wear": "Clutch slips under load on the test drive; a dealer prices in a clutch plate.",
    "Two tyres worn": "Two tyres are below the safe tread depth and need replacing soon.",
    "Repainted door": "Paint thickness on one door differs from the rest of the body.",
    "Dents and scratches": "Visible dents or deep scratches on the body panels.",
    "Weak battery": "Battery voltage dropped on the cranking test.",
    "AC not cooling": "Cabin air stays warm; likely a gas top-up or compressor service.",
    "Suspension noise": "Knocking from the front suspension over bumps.",
    "Service record missing": "No service history could be checked for the last 2 years.",
    "Insurance expired": "The policy has lapsed; a buyer has to renew before driving.",
    "Extra owner on RC": "The RC shows one more owner than entered for the estimate.",
    "Accident repair": "Signs of a past repair to the body structure.",
}


def logistic(x: float) -> float:
    return 1 / (1 + math.exp(-x))


def p_accept(shortfall: float) -> float:
    return logistic(ACCEPT_A - ACCEPT_B * shortfall)


def p_contact(shortfall: float) -> float:
    return logistic(CONTACT_C + CONTACT_D * shortfall)


def bucket(shortfall: float) -> int:
    """0..4, the same edges as acceptance_by_gap in sql/queries.sql (left-closed)."""
    return 0 if shortfall <= 0 else 1 if shortfall < 0.05 else 2 if shortfall < 0.10 else 3 if shortfall < 0.15 else 4


def bridge(j: dict, items: list[dict]) -> dict:
    """The breakdown screen for one car: estimate, each finding, the auction's own gap, offer, holdback, bank."""
    mid = (j["est_low"] + j["est_high"]) / 2
    ded = sum(i["amount_rs"] for i in items)
    drop = max(0.0, mid - j["final_offer"])
    explained = min(ded, drop)
    lines = sorted(items, key=lambda i: -i["amount_rs"])
    top = lines[0] if lines else None
    fix = None
    if top and top["fixable"]:
        fix = {"item": top["item"], "repair_rs": top["fix_cost_rs"], "net_rs": top["amount_rs"] - top["fix_cost_rs"]}
    return {
        "est_low": j["est_low"], "est_high": j["est_high"], "mid": mid,
        "lines": [{"item": i["item"], "category": i["category"], "amount_rs": i["amount_rs"],
                   "reason": REASONS[i["item"]]} for i in lines],
        "deductions_rs": ded,
        "auction_gap_rs": mid - ded - j["final_offer"],   # negative when the auction beat the condition-adjusted estimate
        "final_offer": j["final_offer"], "holdback_rs": j["holdback_rs"],
        "to_bank_today": j["final_offer"] - j["holdback_rs"],
        "explained_rs": explained,
        "shortfall_today": max(0.0, (j["est_low"] - j["final_offer"]) / j["est_low"]),
        "fix_first": fix,
    }


def shortfall_with_breakdown(est_low: float, final_offer: float, explained_rs: float, k: float = K) -> float:
    return max(0.0, (est_low - final_offer - (1 - k) * explained_rs) / est_low)


def load() -> tuple[pd.DataFrame, pd.DataFrame]:
    j = pd.read_csv(ROOT / "data" / "journeys.csv")
    d = pd.read_csv(ROOT / "data" / "deductions.csv")
    mid = (j.est_low + j.est_high) / 2
    j["explained_rs"] = j.deductions_rs.clip(upper=(mid - j.final_offer).clip(lower=0))
    j["shortfall"] = ((j.est_low - j.final_offer) / j.est_low).clip(lower=0)
    j["bucket"] = j.shortfall.map(bucket)
    return j, d


def size(j: pd.DataFrame, k: float = K) -> dict:
    """Expected acceptance and price contacts per 1,000 inspections, today vs with the breakdown, overall and by bucket."""
    s_fix = [shortfall_with_breakdown(a, b, c, k) for a, b, c in zip(j.est_low, j.final_offer, j.explained_rs)]
    t = pd.DataFrame({"bucket": j.bucket, "acc_today": j.shortfall.map(p_accept), "acc_fix": [p_accept(s) for s in s_fix],
                      "con_today": j.shortfall.map(p_contact), "con_fix": [p_contact(s) for s in s_fix],
                      "obs_acc": j.accepted, "obs_con": j.price_contact})
    by = t.groupby("bucket").agg(n=("acc_today", "size"), acc_today=("acc_today", "mean"), acc_fix=("acc_fix", "mean"),
                                 con_today=("con_today", "mean"), con_fix=("con_fix", "mean"),
                                 obs_acc=("obs_acc", "mean"), obs_con=("obs_con", "mean")).reindex(range(5))
    n = len(t)
    return {
        "k": k, "inspections": n,
        "acceptance_today": t.acc_today.mean(), "acceptance_fix": t.acc_fix.mean(),
        "contacts_per_1000_today": 1000 * t.con_today.mean(), "contacts_per_1000_fix": 1000 * t.con_fix.mean(),
        "accepts_saved_per_1000": 1000 * (t.acc_fix.mean() - t.acc_today.mean()),
        "contacts_avoided_per_1000": 1000 * (t.con_today.mean() - t.con_fix.mean()),
        "observed_acceptance": t.obs_acc.mean(), "observed_contacts_per_1000": 1000 * t.obs_con.mean(),
        "by_bucket": [{"gap": BUCKETS[b], "n": int(r.n) if r.n == r.n else 0,
                       **{c: (None if r[c] != r[c] else float(r[c])) for c in
                          ["acc_today", "acc_fix", "con_today", "con_fix", "obs_acc", "obs_con"]}}
                      for b, r in by.iterrows()],
    }


def ab_size(p0: float, lift: float, z_a: float = 1.96, z_b: float = 0.8416) -> int:
    """Sellers per arm to detect p0 -> p0 + lift (two proportions, alpha 0.05 two-sided, power 0.8)."""
    p1 = p0 + lift
    pbar = (p0 + p1) / 2
    n = (z_a * math.sqrt(2 * pbar * (1 - pbar)) + z_b * math.sqrt(p0 * (1 - p0) + p1 * (1 - p1))) ** 2 / lift ** 2
    return math.ceil(n)


def pick_examples(j: pd.DataFrame, d: pd.DataFrame) -> list[int]:
    """The cars the prototype walks through: a clean car, a car with three deductions (both Swifts like the
    walk-through), a weak auction with no findings, and a car with a challan holdback."""
    items = d.groupby("journey_id").item.apply(set)
    near = lambda x, rs: x.iloc[(x.est_low - rs).abs().argsort()]   # closest to the walk-through's Rs 4.05L estimate
    swift = j[j.model == "Maruti Swift"]
    clean = near(swift[(swift.n_deductions == 0) & (swift.bucket == 0)], 405_000)
    three = j[(j.n_deductions == 3) & (j.bucket == 2) & (j.holdback_rs == 0)]
    three = near(three[three.journey_id.map(lambda i: {"Clutch wear", "Two tyres worn"} <= items.get(i, set()))], 420_000)
    weak = near(j[(j.n_deductions == 0) & (j.bucket == 2)], 400_000)
    hold = near(j[(j.holdback_rs > 0) & (j.n_deductions == 1) & (j.bucket == 1)], 400_000)
    return [int(x.journey_id.iloc[0]) for x in (clean, three, weak, hold) if len(x)]


def build() -> dict:
    j, d = load()
    s = size(j)
    rows = {jid: g.to_dict("records") for jid, g in d.groupby("journey_id")}
    ex_ids = pick_examples(j, d)
    labels = ["Clean car", "Car with three deductions", "No findings, weak auction", "Challan holdback"]
    examples = []
    for label, jid in zip(labels, ex_ids):
        r = j[j.journey_id == jid].iloc[0].to_dict()
        b = bridge(r, rows.get(jid, []))
        examples.append({"label": label, "journey_id": jid, "model": r["model"], "car_year": int(r["car_year"]),
                         "km": int(r["km"]), "city": r["city"], "n_bids": int(r["n_bids"]), "highest_bid": int(r["highest_bid"]), **b})
    below = j[j.bucket > 0]
    p0 = below.shortfall.map(p_accept).mean()
    top = d.sort_values("amount_rs", ascending=False).drop_duplicates("journey_id")
    fixable_top = top[top.fixable == 1]
    out = {
        "summary": {
            **{k: v for k, v in s.items() if k != "by_bucket"},
            "pct_below_range": float((j.bucket > 0).mean()),
            "avg_shortfall_rs": float((j.est_low - j.final_offer).clip(lower=0).mean()),
            "pct_drop_explained": float(j.explained_rs.sum() / (((j.est_low + j.est_high) / 2 - j.final_offer).clip(lower=0)).sum()),
            "pct_with_findings": float((j.n_deductions > 0).mean()),
            "avg_bids": float(j.n_bids.mean()),
            "pct_top_fix_worth_it": float((fixable_top.amount_rs > fixable_top.fix_cost_rs).sum() / len(top)),
            "acceptance_below_range_today": float(p0),
            "ab_per_arm_3pts": ab_size(p0, 0.03),
            "deductions": int(len(d)),
        },
        "by_bucket": s["by_bucket"],
        # same numbers as deductions_by_item in sql/queries.sql
        "items": [{"item": it, "pct_found": len(g) / len(j), "avg_rs": float(g.amount_rs.mean()),
                   "pct_worth_fixing": float(((g.fixable == 1) & (g.fix_cost_rs < g.amount_rs)).mean())}
                  for it, g in sorted(d.groupby("item"), key=lambda x: -x[1].amount_rs.sum())],
        "model": {"accept_a": ACCEPT_A, "accept_b": ACCEPT_B, "contact_c": CONTACT_C, "contact_d": CONTACT_D, "k": K},
        "examples": examples,
        # compact rows for the team view: id, city, tier, model, year, est_low, est_high, deductions, n, bids, offer, holdback, accepted, contact
        "journeys": j[["journey_id", "city", "city_tier", "model", "car_year", "est_low", "est_high", "deductions_rs",
                       "n_deductions", "n_bids", "final_offer", "holdback_rs", "accepted", "price_contact"]].values.tolist(),
        "deductions": {int(k): [[r["item"], int(r["amount_rs"])] for r in v] for k, v in rows.items()},
    }
    return out


if __name__ == "__main__":
    out = build()
    (ROOT / "app" / "breakdown.json").write_text(json.dumps(out, separators=(",", ":"), default=int))
    s = out["summary"]
    print(f"inspections {s['inspections']}, below the range {s['pct_below_range']:.1%}, avg shortfall Rs {s['avg_shortfall_rs']:,.0f}")
    print(f"share of the drop explained by findings {s['pct_drop_explained']:.1%}")
    print(f"acceptance today {s['acceptance_today']:.1%} (observed {s['observed_acceptance']:.1%}) -> with breakdown {s['acceptance_fix']:.1%}")
    print(f"price contacts per 1,000 today {s['contacts_per_1000_today']:.0f} (observed {s['observed_contacts_per_1000']:.0f}) -> {s['contacts_per_1000_fix']:.0f}")
    print(f"acceptances saved per 1,000: {s['accepts_saved_per_1000']:.1f}; contacts avoided per 1,000: {s['contacts_avoided_per_1000']:.1f}")
    print(f"A/B: {s['ab_per_arm_3pts']} sellers per arm for +3 pts from {s['acceptance_below_range_today']:.1%} (offers below range)")
    for b in out["by_bucket"]:
        print(f"  {b['gap']:<18} n={b['n']:<5} accept {b['acc_today']:.1%} -> {b['acc_fix']:.1%}   contacts {1000*b['con_today']:.0f} -> {1000*b['con_fix']:.0f}")
    for e in out["examples"]:
        print(f"  {e['label']}: #{e['journey_id']} {e['model']} {e['car_year']} est {e['est_low']}-{e['est_high']} "
              f"lines {[(l['item'], l['amount_rs']) for l in e['lines']]} offer {e['final_offer']} bank {e['to_bank_today']} fix {e['fix_first']}")
