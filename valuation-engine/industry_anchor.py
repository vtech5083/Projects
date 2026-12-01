"""
industry_anchor.py -- engine v3 (1 December 2026): industry figures where a
company's own history cannot be trusted. Runs only when VALUATION_ENGINE=v3,
as a shadow record beside v2; see rule-v3.md.

Data: Aswath Damodaran, US industry datasets, January 2026 (margin.html,
capex.html, Betas.html), saved in industry/damodaran_us_2026-01.csv.
Industry for a company: its SEC industry code (industry/sic_map.py), with six
named overrides where the code describes a business the company no longer runs.
Industries with fewer than 10 firms in Damodaran's sample are not used.

Three uses (spec of 16 Nov 2026, "Industry anchors", plus the structural-change
trigger chosen by Vivek on 1 Dec 2026):
  margin     a) structural change -- today's margin, and each of the last two
                fiscal years', more than 10 points from the company's own
                median, all on the same side: target = halfway between today's
                margin and the industry's
             b) otherwise, fewer than five years of history or a margin at a
                peak: target = halfway between the company's median and the
                industry's
  reinvestment  when the company's own figure is unusable (the generic 1.5
                fallback), the industry's revenue per dollar of invested capital
  beta       when the measured beta is imprecise (give or take more than 0.25),
             the industry's unlevered beta relevered at the company's own debt mix
"""
import os
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "industry"))
from sic_map import SIC_TO_INDUSTRY, OVERRIDES, CYCLICAL_INDUSTRIES  # noqa: E402

ENABLED = os.environ.get("VALUATION_ENGINE", "v2").lower() == "v3"
DATA = ROOT / "industry" / "damodaran_us_2026-01.csv"
DATA_AS_OF = "January 2026"
STRUCTURAL_GAP = 0.10
MIN_FIRMS = 10          # an industry average over fewer firms is not an anchor (e.g. 4 integrated oil companies)
_table = None


def industry(ticker):
    """{'name', 'margin', 'sales_to_capital', 'unlevered_beta'} or None."""
    global _table
    if _table is None:
        _table = pd.read_csv(DATA).set_index("industry")
    import model_fit as mf
    name = OVERRIDES.get(ticker.upper()) or SIC_TO_INDUSTRY.get(mf.sic(ticker))
    if not name or name not in _table.index:
        return None
    row = _table.loc[name]
    if row.firms_margin < MIN_FIRMS:
        return None
    return {"name": name, "margin": row.adj_margin / 100, "sales_to_capital": float(row.sales_to_capital),
            "unlevered_beta": float(row.unlevered_beta_cash), "as_of": DATA_AS_OF}


def industry_name(ticker):
    import model_fit as mf
    return OVERRIDES.get(ticker.upper()) or SIC_TO_INDUSTRY.get(mf.sic(ticker))


def cyclical_industry(ticker):
    """True or False; None when the company's industry is not known."""
    name = industry_name(ticker)
    return None if name is None else name in CYCLICAL_INDUSTRIES


def structural_change(margin_now, fiscal_margins, median):
    """Today's margin and each of the last two fiscal years' are more than 10
    points from the company's own median, on the same side."""
    if len(fiscal_margins) < 2:
        return False
    side = lambda v: 1 if v - median > STRUCTURAL_GAP else (-1 if v - median < -STRUCTURAL_GAP else 0)
    s = side(margin_now)
    return s != 0 and side(fiscal_margins[-1]) == s and side(fiscal_margins[-2]) == s
