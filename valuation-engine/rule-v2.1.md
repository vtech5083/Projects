# Engine v2.1: "cyclical" means a cyclical industry, 1 December 2026

Written before the v2.1 backtest. One change to engine v2; everything else, and rule v1's tests, stay as they are.

## The flaw
v2 called a company "cyclical" when its operating margin had swung by more than about 8 points over ten years, and then set its target margin from the median of the last **ten** years instead of five. A swing can come from a cycle, but also from a one-way change or from one-off charges:
- GE: margins 2%, 0%, -6%, -3%, -7%, -15%, 2%, 11%, 14%, 19% (spin-offs, then a pure aerospace business). Ten-year median 1.8% against 18% today: value $0.66 against a $317 price.
- Uber: -29%, -66%, -44%, -22%, -6%, 3%, 6%, 11% (losses to steady profit). Ten-year median -12%: a negative value.
- Mastercard, Philip Morris, drug makers: swings from one-off legal or acquisition charges.

A test on the company's own history alone (for example, "margins fell at least twice") cannot separate these: GE's margins really did fall twice before its turnaround, and one-off charges look like falls.

## v2.1
A company is cyclical only if its margins swing by more than about 8 points **and** it is in an industry whose profits rise and fall with the economy or commodity prices. The list is set from economic logic, not fitted to data (`industry/sic_map.py`, `CYCLICAL_INDUSTRIES`): oil and gas (all four), oilfield services, coal, metals and mining, precious metals, steel, basic and diversified chemicals, paper, airlines, autos and parts, tires, homebuilding, building materials, construction supplies, semiconductors and equipment, computers and storage, shipbuilding, trucking, transportation, hotels and gaming, recreation (including cruise lines), machinery, engineering and construction, farming. Industry from the SEC industry code (with the six named overrides of v3). If the industry is unknown, the swing alone decides, as in v2.

On today's companies, 19 stop being called cyclical (among them GE, Uber, Mastercard, Philip Morris, Netflix, 3M, Boeing and the drug makers); oil, airlines, chip makers, Tesla and cruise lines stay cyclical.

## How v2.1 will be judged (decided in advance)
Same 960 company-dates and yardstick as v2 against v1: rank correlation of value/price with 1- and 3-year returns. v2.1 replaces v2 unless both are lower by more than 0.03. The industry list uses no data from after each date. v3 (industry anchors, shadow) is rebuilt on v2.1 and restarts its shadow record on the same day.

## Backtest result (1 December, run once after this spec was written)

| | v2 | v2.1 |
|---|---|---|
| 1-year rank correlation (t) | -0.036 (-0.78) | -0.036 (-0.81) |
| 3-year rank correlation (t) | -0.070 (-2.35) | -0.067 (-2.09) |
| Top fifth minus bottom fifth, 1y / 3y | -1.1% / -8.8% | -1.4% / -8.3% |
| Rule's picks per year | +12.9% | +12.9% |

Decision under the rule written in advance: **v2.1 adopted**. In 2014-2025 the change made almost no difference to rankings or to the rule's picks: among the largest US companies few had GE- or Uber-like histories at any one date. Its value is in not producing broken numbers for transformed companies today (GE $0.66 -> $60, Uber -$82 -> $7.50), which still sit well below their prices because a five-year median lags a company that keeps improving.
