"""
model_fit.py -- businesses this valuation model does not fit (engine v2, 30 Nov 2026).

A cash-flow valuation of the whole business, less its debt, breaks down when:
  * debt is a raw material, not financing: a captive finance arm lends to
    customers and carries its own large debt (GM Financial, Ford Credit,
    Cat Financial, John Deere Financial, PACCAR Financial, CarMax Auto
    Finance, Harley-Davidson Financial, CNH Capital);
  * returns are set by a regulator on a rate base: utilities (SEC industry
    codes 4900-4999).
Banks, insurers and real-estate trusts were never in the universe.
Such companies get the verdict "Model does not fit" and no value is used.
The finance-arm list is named because the SEC data does not tag these loans
consistently (GM's sit under its own labels; CarMax tags none).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FINANCE_ARMS = {"GM", "F", "CAT", "DE", "PCAR", "KMX", "HOG", "CNH", "CNHI"}
# Electric (4911), gas distribution (4924), electric and other services
# combined (4931, 4932), utilities not elsewhere classified (4939), water
# (4941), cogeneration and small power producers (4991). Pipelines (4922,
# 4923), LNG and waste haulers are not rate-regulated this way and stay in.
UTILITY_SIC = {4911, 4924, 4931, 4932, 4939, 4941, 4991}
_ciks = None


def _cik(ticker):
    global _ciks
    if _ciks is None:
        _ciks = {}
        f = ROOT / "edgar_cache" / "company_tickers.json"
        if f.exists():
            _ciks = {r["ticker"]: str(r["cik_str"]) for r in json.loads(f.read_text()).values()}
        u = ROOT / "study" / "universe.json"
        if u.exists():
            for cik, x in json.loads(u.read_text()).items():
                if x.get("price_ticker"):
                    _ciks.setdefault(x["price_ticker"], cik)
    return _ciks.get(ticker)


def sic(ticker):
    cik = _cik(ticker)
    f = ROOT / "edgar_cache" / f"info_{cik}.json"
    try:
        return int(json.loads(f.read_text()).get("sic") or 0)
    except Exception:
        return 0


def does_not_fit(ticker):
    """None, or the reason the model does not fit this company."""
    if ticker.upper() in FINANCE_ARMS:
        return ("its finance arm lends to customers and carries its own large debt, so a valuation "
                "of the business less its debt does not work")
    code = sic(ticker)
    if code in UTILITY_SIC:
        return (f"a utility (industry code {code}): returns are set by a regulator on its asset base, "
                "which this cash-flow model does not capture")
    return None
