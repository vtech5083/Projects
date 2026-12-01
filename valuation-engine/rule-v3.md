# Engine v3: industry anchors, shadow record from 1 December 2026

v3 adds industry figures where a company's own history cannot be trusted. It runs **beside** v2 as a shadow record: v2 stays the engine behind the dashboard; v3's verdicts are saved separately (`runs_v3/`, `paper/*_v3_shadow*.json`) and are not mixed with v2's. Rule v1's business and price tests are unchanged.

## Why
On 25-30 November some companies' values made no sense because their own history describes a different business: GE (aerospace only since the 2024 spin-offs; v2 value $0.66 against a $319 price), Western Digital (SanDisk spun off), Uber (newly profitable). v2 fixed one-off bad years; it cannot fix a history that no longer applies.

## Data
Aswath Damodaran, US industry datasets, January 2026 (94 industries): operating margin after lease and R&D adjustments (the same basis as the engine's margin), sales per dollar of invested capital, unlevered beta corrected for cash. Saved in `industry/damodaran_us_2026-01.csv`; firm counts agree across the three tables and six rows were spot-checked against the pages.

Industry for a company: its SEC industry code, mapped in `industry/sic_map.py`. Six named overrides where the code describes a business the company no longer mainly runs: GE (aerospace), IBM (computer services), 3M (diversified), General Dynamics (aerospace/defense), ConocoPhillips (exploration and production), Icahn Enterprises (diversified). Industries with fewer than 10 firms in Damodaran's sample are not used (for example, 4 integrated oil companies would have given refiners a beta of 0.28).

## The three anchors

| | When | What |
|---|---|---|
| Margin, structural change (chosen by Vivek, 1 Dec) | Today's margin and each of the last two fiscal years' are more than 10 points from the company's own median, on the same side | Target = halfway between **today's** margin and the industry's |
| Margin, spec of 16 Nov | Otherwise: fewer than 5 years of history, or margin more than 10 points above the five-year average (a peak) | Target = halfway between the company's **median** and the industry's |
| Reinvestment | The company's own figure is unusable (previously a generic 1.5) | The industry's sales per dollar of invested capital |
| Beta | The measured beta is imprecise (give or take more than 0.25) | The industry's unlevered beta, relevered at the company's own debt and lease mix (previously: lean two-thirds toward 1) |

The margin ceiling (gross margin minus 5 points) still applies after the anchor.

## First run (prices of 25 November, 174 companies)
Margins anchored for 19 companies: Broadcom, Boeing, Bristol-Myers, Carnival, Expand Energy, GE, GE Vernova, Honeywell, Ingram Micro, Intel, Eli Lilly, Lumen, 3M, Micron, NVIDIA, Peloton, Tigo, Uber, Western Digital. GE's value $0.66 -> $77; Western Digital $31 -> $151; Uber -$82 -> $59 (price $65); NVIDIA $76 -> $100. 26 companies pass the rule under both v2 and v3; 11 verdicts differ, mostly through the beta anchor changing the cost of capital.

## How v3 will be judged
Damodaran's tables are January 2026 only. A backtest from 2014 with them would use future information (tech margins in particular rose a lot), so none is run. v3 is judged by:
1. A clean backtest once Damodaran's yearly archive spreadsheets (2014-2025) are downloaded on Vivek's Mac (this workspace cannot reach them), using each year's own table; same yardstick as v2 (rank correlation of value/price with 1- and 3-year returns; v3 replaces v2 unless both are lower by more than 0.03).
2. The shadow record against v2's, over the same period.
Until then v3 is not used for decisions.
