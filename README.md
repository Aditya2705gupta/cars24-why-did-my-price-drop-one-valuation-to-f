# Show sellers why the final offer is lower, before they accept

An independent project on **Cars24**, built with public information by Aditya Gupta, B.Tech, NSUT.
It is not affiliated with or endorsed by Cars24.

**Live prototype:** https://cars24-why-did-my-price-drop-one-va.vercel.app  ·  **Deck:** [report/report.pdf](report/report.pdf)

> Synthetic data: 4,000 inspected cars in 13 cities over 8 weeks, generated to a fixed seed and shaped to public
> facts and the phone walk-through. Findings are illustrative, not Cars24's real numbers.

## Problem

Cars24's sell flow promises a data-backed instant valuation, a free 300-point doorstep inspection, a live auction to
20,000+ verified dealers and instant payment ([Cars24 sell page](https://www.cars24.com/sell-car/),
[Cars24 article](https://www.cars24.com/article/how-to-sell-your-used-car-with-cars24/)). The weak point is the
moment after the auction: the final offer often lands below the instant estimate, and the seller gets one number.

Inspection and pricing disputes are a recurring review theme, next to RC-transfer delays and refund or listing
delays ([Vouchmeter, Nov 2026](https://www.vouchmeter.com/brand/cars24.com),
[Trustpilot Cars24 India](https://uk.trustpilot.com/review/cars24.com?page=2)). The research summary describes
sellers who feel the online quote is taken apart at inspection or after paying for a Pro or listing plan. These are
individual reviews, not adjudicated findings.

## The customer

A first-time seller with a 2020 Maruti Brezza, deciding today whether to sell.

1. They enter the car in the app and get an instant range of ₹4.07L to ₹4.50L. In my walk-through a 2020 Swift got
   "₹4.05L – ₹4.48L, based on 247.9K similar cars sold", with no line about condition (`research/teardown.md`).
2. The Sell tab keeps it as "Looking for a better price? Book inspection now!" (`report/screens/52_sell_saved_estimate.png`),
   so the range reads as a floor.
3. The inspection finds clutch wear, two worn tyres and a repainted door. 87 dealers bid. The final offer is
   ₹3,70,000: ₹37,000 below the bottom of the range.
4. Nothing says why. The only explanation in the app is a support FAQ, four taps and a typed search away: the
   estimate assumes "picture-perfect condition" (`report/screens/44_support_price_search.png`).
5. They decline and call support, or accept and feel cheated.

> "It's been more then 4 months and still they are unable to give me the physical copy of RC"
> ([Trustpilot, 1 Nov 2026](https://uk.trustpilot.com/review/cars24.com?page=2))

That quote is about paperwork, not price, but it shows the same pattern: the seller can't see what is happening
to their car or their money. A buyer review on the same page asks what the 300-point inspection actually checks
(paraphrased in RESEARCH.md).

## Findings

All from the synthetic sample (4,000 inspected cars, 8,992 inspection findings).

1. **66.3% of final offers land below the bottom of the instant range**, by ₹11,268 per inspection on average.
2. **Acceptance falls and complaints rise with the gap** (`acceptance_by_gap`): 79.1% accept when the offer is
   inside the range, 60.1% at 5 to 10% below, 29.0% at 15% or more below. Price-dispute contacts go from 30 to 98 to
   344 per 1,000 inspections.
3. **59.2% of the rupee drop from the estimate's midpoint is explained by inspection findings** the seller never
   sees itemised (`estimate_to_offer_bridge`). The rest is the auction coming in under the condition-adjusted value.
4. **Justified drops lose sellers too.** When findings explain 90% or more of the drop, 65.8% accept; when they
   explain under half, 67.1% accept, at a similar shortfall (4.8% vs 4.6%) (`acceptance_by_explained_share`). Today
   the seller can't tell the two apart.
5. **Clutch wear is the largest deduction by rupees** (₹12,549 on average, in 23.3% of cars), and for about half
   the cars with findings (51.0%) the top finding is cheaper to repair than the deduction (`deductions_by_item`).
6. **With the breakdown, acceptance rises from 69.2% to 75.7%**, about 65 more acceptances per 1,000 inspections,
   and price-dispute contacts fall from 70 to 42 per 1,000. This assumes a seller still holds half of each itemised
   deduction against the offer. The part of the drop no finding explains still counts in full, so a weak auction
   gets no lift (`breakdown.py`).

## Recommendations

1. **Add the breakdown screen between the final offer and Accept.** Owner: supply and inspections product.
   It shows the estimate, each deduction in rupees with its photo and reason, dealer bids, any holdback and the
   amount that reaches the bank. Expected impact in this sample: acceptance 69.2% to 75.7%. Test: A/B by seller.
2. **Move the "picture-perfect condition" line onto the estimate screen.** Owner: the sell-funnel team. It already
   exists in the support FAQ. The cost is a few early drop-offs, and the gain is fewer surprises at the offer.
3. **Give CX the same breakdown.** Owner: CX. An agent who opens the seller's breakdown answers "why did my price
   drop" in one screen. Track price-dispute contacts per 1,000 inspections by gap bucket (`acceptance_by_gap`).

## Product thinking

- **Why this first:** the inspection findings and the bids already exist. Showing the arithmetic before Accept is
  cheaper than explaining it on a support call afterwards, and it changes neither inspection standards nor dealer
  bidding.
- **Success metric:** final-offer acceptance among sellers whose offer is below the range.
- **Guardrails:** price-dispute contacts per 1,000 inspections, and the share of accepted deals later cancelled or
  disputed.
- **Smallest version worth shipping:** the ledger (estimate, deductions, bids, final offer, bank amount) with one
  reason line per deduction. Photos and "fix it first" can follow.
- **Trade-off:** showing harsh findings plainly may lose some acceptances that a bare number would have won. I
  accept that: a seller who accepts knowing why is less likely to dispute or warn others off. My model can't show
  that loss (a reason can only soften the gap in it), so the A/B test has to measure it.
- **A/B plan:** randomise by seller at the final-offer step. 3,958 sellers per arm detect +3 points from 63.7%
  acceptance (offers below the range), alpha 0.05, power 0.8. Run 4 weeks to cover weekday and weekend inspections.
  Ship if acceptance rises 3+ points and contacts per 1,000 don't rise.
- **What to test next:** the AI variant, a short guided explainer that answers "why did my price drop" from
  approved pricing and inspection content only, and hands the seller to a person with the inspection report
  attached when they dispute a finding.

## SQL queries

| Query | Purpose | Rows |
|---|---|---|
| `acceptance_by_gap` | Inspections, acceptance % and price contacts per 1,000 by gap below the estimate (CASE, window share, `FILTER`) | 5 |
| `estimate_to_offer_bridge` | Average estimate, findings, auction gap, offer and holdback per inspection; share of the drop explained | 1 |
| `deductions_by_item` | Each finding: how often, average rupees, `RANK` by rupees, share worth fixing first | 11 |
| `acceptance_by_explained_share` | Offers below range: acceptance by how much of the drop the findings explain | 3 |
| `weekly_trend` | Weekly acceptance, change vs last week (`LAG`) and running total of contacts | 8 |
| `tier_segment` | Metro vs tier 2 by segment: dealer bids, shortfall, acceptance, contacts | 6 |

`breakdown.py` builds the per-car bridge and the sizing in pandas. A test checks it counts the same cars and
acceptance per gap bucket as `acceptance_by_gap`, and the same explained share as `estimate_to_offer_bridge`.

## Walkthrough

1. Open the prototype. The flowchart shows today's path and the fix. "Customer view" and "With breakdown" are on.
   "Guide me" walks through the steps below.
2. The phone shows the 2020 Brezza: final offer ₹3,70,000, "₹37,000 below your estimate", and the ledger: online
   estimate ₹4,28,500 (middle of ₹4.07L to ₹4.50L), clutch wear −₹20,400, two tyres worn −₹11,900, repainted door
   −₹6,900, dealer bids −₹19,300, final offer ₹3,70,000, reaches your bank today ₹3,70,000.
3. Tap "Clutch wear": the inspection photo, a one-line reason and "What if I fix this first?": a repair costs about
   ₹17,500 and could add about ₹2,900.
4. Tap "Accept ₹3,70,000", then "Accept offer".
5. Switch to "Today's app": one number and "Why is my offer lower?", which opens the generic FAQ and a "Chat with
   support" button.
6. Pick another sample car: a clean 2023 Swift (offer inside the range, nothing deducted), a weak auction with no
   findings, and a car with a challan holdback where the bank amount is lower than the offer.
7. Flip to "Cars24 team view". Move the slider (how much a seller holds an itemised deduction against the offer) or
   pick a city tier: acceptance, contacts per 1,000 and the chart by gap recompute. Search, filter and sort the
   4,000 cars and open one to see its deductions. "Check the numbers" links each number to its SQL lines and CSV.

## Tested with

The three scenarios from PLAN.md, each a small hand-made case unlike the main data (`tests/test_project.py`):

| Scenario | Expected | Result |
|---|---|---|
| Clean car, offer inside the range | no deduction lines, bank amount = offer, breakdown changes nothing | passed |
| Three findings explain the whole ₹33,000 drop | bridge adds up to the rupee, lines sorted by amount, acceptance up and contacts down, fix-first +₹6,000; a repair dearer than the deduction gives −₹3,000 | passed |
| ₹50,000 drop with no findings, ₹4,500 challan holdback | explained = 0 so no lift; bank amount ₹3,65,500 | passed |

Also tested: the data reproduces from the seed, every query returns rows on Neon, SQL and pandas agree, the model
never makes acceptance worse and changes nothing when sellers hold the whole deduction (slider at 100%), and the A/B
formula gives the textbook 686 per arm for 10% to 15%.

## How I used AI and how I checked it

Claude (an AI assistant) drafted the data generator, the SQL, the bridge and sizing code, the prototype and the deck
from RESEARCH.md and the phone walk-through. I checked the Brezza ledger by hand (₹4,28,500 − 20,400 − 11,900 − 6,900
− 19,300 = ₹3,70,000), made SQL and pandas agree through a test, and wrote three hand-made scenarios with known
answers. One correction: my first pandas check cut the gap buckets closed on the right, while the SQL uses
left-closed edges, so the counts disagreed (1,352 vs 1,348 cars at 0 to 5% below). `breakdown.py` now uses the SQL
edges and a test holds them equal. I also lowered the assumed effect of an itemised deduction (from 60% of it
accepted to 50%) to keep the claim modest, and swapped the first three-deduction sample (a ₹1.5L car with small
deductions) for one near the walk-through's ₹4L estimate.

## Decisions

- **Product track, synthetic data.** Cars24's inspection, auction and offer data is not public.
- **The seller model is mine:** acceptance and contacts are logistic curves in the shortfall below the bottom of the
  range (80% accept inside the range, 50% at 10% below). With the breakdown, an explained rupee counts at 50%. The
  constants sit at the top of `generate_dataset.py` and `breakdown.py`, and the team view slider shows how much the
  result depends on the 50%.
- **Shortfall is measured from the bottom of the range**, since that is the number a seller anchors on.
- **No Cars24 fee line.** RESEARCH.md shows no seller fee, so the ledger has none; the challan holdback line appears
  only when there is one. A platform that charges a fee adds one line.
- **Paid Pro or listing plans left out.** The review theme exists, but the research has no plan prices or terms.
- **"Fix it first" only for the top deduction**, as in the idea, using an assumed repair cost per finding.
- **Inspection photos are drawn as tiles**, since no real inspection photos are available.
- **Font:** Figtree from the design master. I couldn't read cars24.com's CSS offline; the app screens show a similar
  geometric sans. The phone uses Cars24 blue and the white Cars24 logo from `app/logo-source.txt`, only in its top bar.
- **Today's final-offer screen is my reconstruction.** The walk-through stopped before booking an inspection; the
  FAQ text in it is from the real support screens (`44_support_price_search.png`, `45_support_price_how.png`).
- **Tableau left out.** It belongs to the data track; the charts are in the team view.

## Limitations

- Synthetic data: 69.2%, 75.7% and 70 to 42 contacts show the method, not Cars24's numbers.
- The 50% is a guess about how sellers react to a reason. Only the A/B test can measure it; at 100% the lift is zero.
- The model ignores trust effects beyond the gap: a seller might accept more once they have seen a clean breakdown
  before, or less if one finding looks wrong.
- No phone walk-through past the estimate, so the inspection, auction and offer screens are reconstructions.
- Review evidence is from summaries in RESEARCH.md; I could not count how often the price complaint appears.

## Reproduce

Needs a Postgres connection string in `.env` as `DATABASE_URL` (a free Neon database works).

```bash
pip install -r requirements.txt
python generate_dataset.py      # writes data/*.csv (fixed seed)
python helpers.py               # loads the CSVs into Postgres and runs every query in sql/queries.sql
python breakdown.py             # bridge, sizing and A/B size; writes app/breakdown.json for the prototype
python -m pytest -q
```
