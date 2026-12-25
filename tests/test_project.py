import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
from breakdown import (K, ab_size, bridge, load, p_accept, p_contact, shortfall_with_breakdown,  # noqa: E402
                       size)
from generate_dataset import generate  # noqa: E402
from helpers import load as load_db, queries, run  # noqa: E402

NEON = os.environ.get("DATABASE_URL") or (Path(__file__).parent.parent / ".env").exists()


def car(est_low, est_high, offer, holdback=0):
    return {"est_low": est_low, "est_high": est_high, "final_offer": offer, "holdback_rs": holdback}


def finding(item, amount, fixable=0, fix_cost=0, category="Mechanical"):
    return {"item": item, "category": category, "amount_rs": amount, "fixable": fixable, "fix_cost_rs": fix_cost}


def test_data_reproduces():
    assert generate().read_text() == generate().read_text()


def test_queries_are_named():
    assert queries(), "sql/queries.sql has no '-- name:' queries"


# Scenario 1: a clean car, offer inside the range.
def test_clean_car_has_nothing_to_explain():
    b = bridge(car(400_000, 440_000, 425_000), [])
    assert b["lines"] == [] and b["deductions_rs"] == 0 and b["fix_first"] is None
    assert b["to_bank_today"] == 425_000 and b["shortfall_today"] == 0
    assert shortfall_with_breakdown(400_000, 425_000, b["explained_rs"]) == 0


# Scenario 2: three findings explain the whole drop; the bridge adds up to the rupee.
def test_three_findings_bridge_adds_up_and_lifts_acceptance():
    items = [finding("Two tyres worn", 9_000, 1, 10_000), finding("Clutch wear", 18_000, 1, 12_000),
             finding("Repainted door", 6_000, category="Cosmetic")]
    b = bridge(car(420_000, 460_000, 407_000), items)
    assert [l["item"] for l in b["lines"]] == ["Clutch wear", "Two tyres worn", "Repainted door"]
    assert b["mid"] - b["deductions_rs"] - b["auction_gap_rs"] == b["final_offer"]
    assert b["deductions_rs"] == 33_000 and b["explained_rs"] == 33_000      # drop from mid is 33,000
    assert b["fix_first"] == {"item": "Clutch wear", "repair_rs": 12_000, "net_rs": 6_000}
    today, fix = b["shortfall_today"], shortfall_with_breakdown(420_000, 407_000, b["explained_rs"])
    assert today == pytest.approx(13_000 / 420_000) and fix == 0             # half of 33,000 covers the 13,000
    assert p_accept(fix) > p_accept(today) and p_contact(fix) < p_contact(today)
    # When the repair costs more than the deduction, "fix it first" says so (negative net).
    worse = bridge(car(420_000, 460_000, 430_000), [finding("Insurance expired", 4_000, 1, 7_000, "Documents")])
    assert worse["fix_first"]["net_rs"] == -3_000


# Scenario 3: a weak auction with no findings, and a challan holdback.
def test_weak_auction_gets_no_lift_and_holdback_leaves_the_bank_amount():
    b = bridge(car(400_000, 440_000, 370_000, holdback=4_500), [])
    assert b["explained_rs"] == 0 and b["auction_gap_rs"] == 50_000
    assert shortfall_with_breakdown(400_000, 370_000, 0) == b["shortfall_today"]
    assert b["to_bank_today"] == 365_500


def test_model_never_worse_and_k_of_one_changes_nothing():
    j, _ = load()
    s = size(j)
    assert s["acceptance_fix"] >= s["acceptance_today"] and s["contacts_per_1000_fix"] <= s["contacts_per_1000_today"]
    same = size(j, k=1.0)
    assert same["acceptance_fix"] == pytest.approx(same["acceptance_today"])
    assert s["by_bucket"][0]["acc_fix"] == pytest.approx(s["by_bucket"][0]["acc_today"])   # inside the range: no change
    assert K == 0.5


def test_ab_size_textbook():
    assert ab_size(0.10, 0.05) == 686


@pytest.mark.skipif(not NEON, reason="needs DATABASE_URL (Neon)")
def test_every_query_runs_on_neon_and_sql_matches_pandas():
    generate()
    load_db()
    for name in queries():
        assert len(run(name)), f"{name} returned no rows"
    j, _ = load()
    sql = run("acceptance_by_gap")
    py = j.groupby("bucket").agg(n=("accepted", "size"), acc=("accepted", "mean"))
    assert list(sql.inspections) == list(py.n)
    assert list(sql.acceptance_pct) == [round(100 * a, 1) for a in py.acc]
    bridge_row = run("estimate_to_offer_bridge").iloc[0]
    mid = (j.est_low + j.est_high) / 2
    share = j.explained_rs.sum() / (mid - j.final_offer).clip(lower=0).sum()
    assert float(bridge_row.pct_of_drop_explained_by_findings) == round(100 * share, 1)
