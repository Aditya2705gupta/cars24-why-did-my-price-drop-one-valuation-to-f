# Plan: why did my price drop

## Who uses it at Cars24

- **The seller** (customer view): a first-time seller who got an instant estimate in the app, had the car inspected
  at home, and now has one final offer to accept or decline. They see one screen before the accept button.
- **Supply and inspections product team** (team view): owns valuation-to-acceptance conversion. Uses the team view
  to see which sizes of gap lose sellers and what the breakdown screen could win back.
- **CX team**: absorbs price-dispute contacts. Reads contacts per 1,000 inspections by gap size.

## The one question

When the final offer lands below the online estimate, how many sellers walk away or call support because nobody
showed them why, and how many would accept if the offer came with an itemised breakdown?

## Data model (synthetic, fixed seed, `generate_dataset.py`)

`data/journeys.csv`: one row per inspected car (4,000 over 8 weeks, Oct to Nov 2026).

| column | meaning |
|---|---|
| journey_id, week | id, week number 1 to 8 |
| city, city_tier | 13 cities; 62% tier 2, 38% metro (Gears of Growth 2025 share, RESEARCH.md) |
| model, segment, car_year, km | car |
| est_low, est_high | instant estimate range, ±5% around the midpoint (the walk-through showed ₹4.05L–₹4.48L for a 2020 Swift) |
| deductions_rs, n_deductions | sum and count of inspection findings |
| n_bids, highest_bid | dealer bids in the live auction and the highest one |
| final_offer | the offer shown (equals highest bid; no Cars24 fee is in the research, so fee = 0) |
| holdback_rs | money held for pending challans, released later |
| accepted, price_contact | today's outcome, simulated from the gap model below |

`data/deductions.csv`: one row per inspection finding: journey_id, item, category (mechanical, cosmetic,
documents), amount_rs, fixable, fix_cost_rs.

## Analysis

- **SQL (`sql/queries.sql`, Postgres on Neon):** acceptance and price contacts per 1,000 by gap bucket; the
  rupee bridge from estimate to offer (explained by findings vs. not); deductions by item with rank; acceptance
  by how much of the drop the findings explain; city tier and week view with `LAG`.
- **Python (`breakdown.py`):** the bridge per journey, a transparent seller model, the sizing, the "fix it
  first" estimate, the A/B sample size, and `app/breakdown.json` for the prototype.
- **Seller model (my assumptions, stated):** the seller reacts to the shortfall below the bottom of the online
  range. `P(accept) = logistic(1.4 − 14 × shortfall%)` (80% inside the range, 50% at 10% below, 20% at 20% below).
  `P(price contact) = logistic(−3.5 + 17 × shortfall%)`. Today the whole drop counts. With the breakdown, each
  itemised deduction counts only at `k = 40%` (the share a seller still holds against the offer); the part of
  the drop no finding explains still counts in full.

## Prototype screen

One Cars24-style phone screen between "final offer" and "accept": online estimate range, each deduction in
rupees (tap: photo tile, one-line reason, "fix it first" estimate), dealers who bid and the highest bid, any
holdback, and the amount that reaches the bank today. Switch to today's app (offer with no reasons). Two sample
cars: a clean car and a car with three deductions, plus more from the sample. Team view: the `k` slider and a
city-tier filter recompute acceptance and contacts by gap bucket; a journeys table with each car's deductions.

## Three test scenarios (unlike the main data, `tests/test_project.py`)

1. **Clean car:** no findings, offer inside the range. No deduction lines; amount to bank = offer; the breakdown
   changes nothing.
2. **Three findings explain the whole drop:** the bridge adds up to the offer to the rupee, acceptance rises, and
   "fix it first" is positive for a cheap fix and negative when the repair costs more than the deduction.
3. **Drop with no findings (weak auction) plus a challan holdback:** explained = 0, so the breakdown gives no lift
   (it can't explain a low bid), and amount to bank = offer − holdback.

## Headline number

Final-offer acceptance and price-dispute contacts per 1,000 inspections, today vs. with the breakdown, from
`breakdown.py` on the synthetic sample. Filled in README once the code runs.
