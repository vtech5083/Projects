# Engine v2: valuation fixes, written 30 November 2026

Written before the v2 code and before any v2 backtest. Rule v1's business and price tests are unchanged; what changes is how the engine sets the margin, growth, reinvestment and long-run assumptions that every value and every price test rests on. v2 gets its own paper record; v1's record (from 20 November) stays separate and is not edited.

Why: on 25 November the engine valued the typical company at 0.44x its price and 76 of 171 companies were far from their price. Five causes were found (calibration test, `study/calibration_test.py`). Each fix below is chosen on its own logic, with guardrails Vivek set on 30 November, not to bring values closer to prices.

## The five fixes

| # | Was (v1) | Now (v2) | Guardrail |
|---|---|---|---|
| 1 Margin target | Average of adjusted operating margins: last 5 years, or last 10 for cyclical businesses | **Median** of the same years | Same 5/10-year windows; ceiling (gross margin minus 5 points) unchanged |
| 2 Growth, years 1-5 | Lower of last-twelve-months growth and the 3-year pace | **Median of the last five yearly revenue growth rates** (fewer if fewer years exist), **but no higher than the recent pace** (the higher of last-twelve-months growth and the 3-year rate) | Size caps unchanged (25/20/15/10%); never below -5%. The recent-pace limit was added on 30 Nov after the first live run, before the backtest: without it, post-COVID rebound years (Delta +69% in 2022) set Delta's growth at 14.8% |
| 3 Revenue gained per $1 reinvested | When acquisitions are over 20% of reinvestment, or the 3-year figure is unusable: revenue / invested capital today, which includes goodwill | Same paths, but invested capital **excludes goodwill and acquired intangibles** | Capped at **4.0** on this path, so serial acquirers whose growth came partly from acquisitions do not swing to looking cheap |
| 4 Return after year 10 (rule D4) | Every company earns exactly its cost of capital on new investment | **+2 points** above the cost of capital | Only when return on capital beat the cost of capital in **at least 8 of the last 10** fiscal years **and** the median return was at least 2 points above it; needs ten years of filings |
| 5 Where the model does not fit | Banks, insurers, real-estate trusts excluded | Also **utilities** (SEC industry codes 4911, 4924, 4931, 4932, 4939, 4941, 4991: electric, gas distribution, combined, water, cogeneration; pipelines and waste haulers stay in; Cheniere is filed under 4924 by the SEC and so is excluded by the rule, with no hand-picked exceptions) and companies with a **captive finance arm** carrying its own large debt: GM, Ford, Caterpillar, Deere, PACCAR, CarMax, Harley-Davidson, CNH | Verdict "Model does not fit"; no value is used |

Checked and not changed: International Paper's share count is correct (about 180 million shares were issued for DS Smith). Its value is wrong for another reason: IP reports no operating-profit line, and the engine's estimate (gross profit minus overheads) misses depreciation and mill-closure costs that IP reports on separate lines. The health check already blocks it ("profit outside ops" FAIL). Improving that estimate is left for a later version, because it touches every company that reports no operating profit.

## How v2 will be judged (decided before the backtest)

The same 960 company-dates (top-100 US non-financial companies at each year-end 2013-2024, IBKR prices), v1 against v2:

1. **Ranking, the main test.** Each year, the Spearman rank correlation between value-to-price and the return over the next 1 and 3 years, averaged over the years, with its t-statistic. Also the return of the top fifth by value-to-price minus the bottom fifth.
2. **The rule's picks.** Equal-weighted portfolio of companies passing the rule, held one year; against all companies and SPY.
3. **Not a test:** how close values come to prices. A model can sit far from prices and still rank well.

Decision: v2 replaces v1 for new verdicts **unless** its ranking is clearly worse: average 1-year and 3-year rank correlations both lower than v1's by more than 0.03. Whatever the result, the fixes are not tuned afterwards. Industry anchors (Damodaran's margins by industry) will be v3, with their own record.

## Backtest result (30 November, run once after this spec was written)

Same company-dates as v1, IBKR prices, judged as set out above (`study/compare_v1_v2.py`, `study/compare_v1_v2.txt`):

| | v1 | v2 |
|---|---|---|
| 1-year rank correlation, value/price vs return (t) | -0.059 (-1.12) | -0.036 (-0.78) |
| 3-year rank correlation (t) | -0.038 (-1.53) | **-0.070 (-2.35)** |
| Top fifth minus bottom fifth, 1 year / 3 years | -4.2% / -5.5% | -1.1% / -8.8% |
| Rule's picks, per year (all companies +12.6%, SPY +14.4%) | +13.3% | +12.9% |

Decision under the rule written in advance: v2 is worse by more than 0.03 on only one of the two horizons, so **v2 is adopted**.

What the numbers say, plainly: in 2014-2025 neither version's value/price ranked large US companies usefully. Both rank correlations are negative: the stocks the engine called cheapest did worse, not better, most clearly over three years under v2. This matches the earlier study (19 Nov): in a decade led by growth companies, "cheap on a DCF" among the largest US firms was more often a value trap than a bargain. The engine's value/price is therefore not to be used as a ranking signal on its own. The decision rests on the rule (good business, then a price that needs only realistic growth), whose picks were about the same under both versions.
