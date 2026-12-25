-- Every query starts with "-- name: <query_name>". helpers.py runs them by name.
-- Postgres (Neon). helpers.py sets the search_path to this project's schema, so use bare table names.
-- Shortfall = how far the final offer sits below the bottom of the online estimate range, as a share of it.

-- name: acceptance_by_gap
WITH j AS (
  SELECT *, GREATEST(0, (est_low - final_offer)::numeric / est_low) AS shortfall FROM journeys
), b AS (
  SELECT *, CASE WHEN shortfall = 0 THEN 1 WHEN shortfall < 0.05 THEN 2 WHEN shortfall < 0.10 THEN 3
                 WHEN shortfall < 0.15 THEN 4 ELSE 5 END AS bucket FROM j
)
SELECT bucket,
       (ARRAY['Inside the range', '0 to 5% below', '5 to 10% below', '10 to 15% below', '15% or more below'])[bucket] AS gap,
       COUNT(*) AS inspections,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_of_inspections,
       ROUND(100.0 * AVG(accepted), 1) AS acceptance_pct,
       ROUND(1000.0 * AVG(price_contact)) AS contacts_per_1000,
       ROUND(AVG(est_low - final_offer) FILTER (WHERE shortfall > 0)) AS avg_shortfall_rs
FROM b
GROUP BY bucket
ORDER BY bucket;

-- name: estimate_to_offer_bridge
-- Average rupees per inspection: estimate midpoint, minus inspection findings, minus the auction's own gap, = offer.
SELECT COUNT(*) AS inspections,
       ROUND(AVG((est_low + est_high) / 2.0)) AS avg_estimate_mid,
       ROUND(AVG(deductions_rs)) AS avg_findings_rs,
       ROUND(AVG((est_low + est_high) / 2.0 - deductions_rs - final_offer)) AS avg_auction_gap_rs,
       ROUND(AVG(final_offer)) AS avg_final_offer,
       ROUND(AVG(holdback_rs)) AS avg_holdback_rs,
       ROUND(AVG(GREATEST(0, est_low - final_offer))) AS avg_shortfall_below_range_rs,
       ROUND(100.0 * SUM(LEAST(deductions_rs, GREATEST(0, (est_low + est_high) / 2.0 - final_offer)))
             / NULLIF(SUM(GREATEST(0, (est_low + est_high) / 2.0 - final_offer)), 0), 1) AS pct_of_drop_explained_by_findings
FROM journeys;

-- name: deductions_by_item
SELECT item, category,
       COUNT(*) AS times_found,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM journeys), 1) AS pct_of_inspections,
       ROUND(AVG(amount_rs)) AS avg_deduction_rs,
       SUM(amount_rs) AS total_rs,
       RANK() OVER (ORDER BY SUM(amount_rs) DESC) AS rank_by_rupees,
       ROUND(100.0 * AVG(fixable), 0) AS pct_fixable,
       ROUND(100.0 * AVG(CASE WHEN fixable = 1 AND fix_cost_rs < amount_rs THEN 1 ELSE 0 END), 0) AS pct_worth_fixing_first
FROM deductions
GROUP BY item, category
ORDER BY rank_by_rupees;

-- name: acceptance_by_explained_share
-- Offers below the range only: does it matter today whether the findings justify the drop? (The seller can't see them.)
WITH j AS (
  SELECT *, (est_low + est_high) / 2.0 - final_offer AS drop_rs FROM journeys WHERE final_offer < est_low
), s AS (
  SELECT *, LEAST(1, deductions_rs / drop_rs) AS explained FROM j
)
SELECT CASE WHEN explained < 0.5 THEN 'Under half' WHEN explained < 0.9 THEN 'Half to 90%' ELSE '90% or more' END AS drop_explained_by_findings,
       COUNT(*) AS inspections,
       ROUND(100.0 * AVG((est_low - final_offer)::numeric / est_low), 1) AS avg_shortfall_pct,
       ROUND(100.0 * AVG(accepted), 1) AS acceptance_pct,
       ROUND(1000.0 * AVG(price_contact)) AS contacts_per_1000
FROM s
GROUP BY 1
ORDER BY MIN(explained);

-- name: weekly_trend
WITH w AS (
  SELECT week, COUNT(*) AS inspections, SUM(accepted) AS accepted, SUM(price_contact) AS contacts
  FROM journeys GROUP BY week
)
SELECT week, inspections,
       ROUND(100.0 * accepted / inspections, 1) AS acceptance_pct,
       ROUND(100.0 * accepted / inspections - 100.0 * LAG(accepted) OVER (ORDER BY week) / LAG(inspections) OVER (ORDER BY week), 1) AS change_pts,
       ROUND(1000.0 * contacts / inspections) AS contacts_per_1000,
       SUM(contacts) OVER (ORDER BY week) AS contacts_running_total
FROM w
ORDER BY week;

-- name: tier_segment
SELECT city_tier, segment,
       COUNT(*) AS inspections,
       ROUND(AVG(n_bids)) AS avg_dealer_bids,
       ROUND(100.0 * AVG(GREATEST(0, (est_low - final_offer)::numeric / est_low)), 1) AS avg_shortfall_pct,
       ROUND(100.0 * AVG(accepted), 1) AS acceptance_pct,
       ROUND(1000.0 * AVG(price_contact)) AS contacts_per_1000
FROM journeys
GROUP BY city_tier, segment
ORDER BY city_tier, segment;
