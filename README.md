# ShopFlow Product Analytics: Funnel, Retention & A/B Test Analysis

Python-based product analytics case project analyzing a simulated 90-day 
e-commerce event dataset (42K users, 72K+ events) to answer three product 
questions: where do users drop off in the purchase funnel, does that vary 
by acquisition channel, and did a checkout redesign actually work.

## Business Questions
1. Where in the funnel (view item → add to cart → begin checkout → purchase) 
   do users drop off, and does that differ by channel?
2. Do users come back? What's Day 1 / 7 / 30 retention by channel?
3. Did the checkout redesign increase purchase completion, or is the 
   observed difference just noise?

## Tools
Python (pandas, NumPy, SciPy, Matplotlib) — no SQL/BigQuery, by design, 
to demonstrate a pure-Python analytics workflow.

## Key Findings
- **Funnel:** The biggest leak isn't checkout — it's add-to-cart. Only 
  38.4% of users who view an item add it to cart, the lowest conversion 
  rate of any funnel stage.
- **Channel:** Funnel conversion is not independent of channel 
  (chi-square test, chi2 = 905.5, p ≈ 0). Email converts best; Social 
  converts worst across every single stage.
- **Retention:** The channel gap compounds over time — Social's Day 30 
  retention (3.7%) is roughly a quarter of Email's (14.5%), suggesting 
  a traffic quality issue rather than a one-time conversion problem.
- **A/B Test:** The checkout redesign increased purchase-given-checkout 
  rate from 61.9% (control) to 72.0% (variant) — a statistically 
  significant lift (two-proportion z-test, z = 7.02, p < 0.001). 
  Recommendation: ship to 100% of traffic.

## Files
- `01_generate_data.py` — builds the simulated dataset
- `02_analysis.py` — funnel analysis, chi-square test, retention cohorts, 
  A/B test, chart generation
- `users.csv` / `events.csv` / `sessions.csv` — generated data
- `funnel_chart.png` / `ab_test_chart.png` — output charts
