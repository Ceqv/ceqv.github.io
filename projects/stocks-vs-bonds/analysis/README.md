# Stocks vs bonds through 150 years

**What:** Real total returns of the S&P 500 and a synthetic 10-year US government bond, and of monthly rebalanced 0/10/.../100% stock portfolios, 1871 to today.

**Run:** `python3 analysis/build.py` (downloads Shiller's CSV into `analysis/.cache/`, writes `data/returns.json` and `data/mixes.json`).

**Bond approximation (important):** the dataset has only the 10-year yield, not bond prices. Monthly nominal return = last month's yield / 12 (coupon income) minus duration x change in yield, with a constant modified duration of 7.5. Real = (1 + r) / (1 + CPI inflation) - 1. This ignores convexity, credit/transaction costs and the fact that duration varies with the yield level, so treat bond results as a good approximation, not an index.

**Metrics:** CAGR, annualized volatility, max drawdown, Sharpe vs CPI (real excess return over inflation divided by volatility), worst rolling 10-year annualized real return. The dashboard recomputes everything in JS for any period, stock weight and rebalancing rule (monthly / yearly / never).

**Danish leg (added, `data/dk.json`):** Statistics Denmark API (cached in `analysis/.cache/`). Bond: MPK3 "10-years central government bond (redemption yield)", monthly 1987M01-; same duration model (D = 7.5). CPI: PRIS113 (1980M01-2025M12) spliced with PRIS01 (2026M01-, rescaled at the join). Stocks remain the S&P 500 in USD, deflated with Danish CPI, no FX. Overlap 1987-02..2026-11: Danish bonds 3.5% real CAGR vs 2.0% for US bonds (US CPI); 60/40 6.8% vs 5.8%. The dashboard toggles between the two legs.
