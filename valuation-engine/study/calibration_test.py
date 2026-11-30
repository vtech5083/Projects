"""Which model choices make our values far from prices? Each candidate fix applied alone,
then all together, on the live universe. Run from the live folder."""
import json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, ".")
import valuation as va

E = Path("/home/claude/engine/edgar_cache")
runs = json.loads(Path("runs/latest.json").read_text())
tab = {r["ticker"]: str(r["cik_str"]) for r in json.loads((E / "company_tickers.json").read_text()).values()}
uni = json.loads(Path("study/universe.json").read_text())
for cik, x in uni.items():
    if x.get("price_ticker"):
        tab.setdefault(x["price_ticker"], cik)

def latest_instant(cik, tags):
    f = E / f"facts_{cik}.json"
    if not f.exists(): return 0.0
    g = json.loads(f.read_text())["facts"].get("us-gaap", {})
    total = 0.0
    for tag in tags:
        best = None
        for u in g.get(tag, {}).get("units", {}).values():
            for e in u:
                if e.get("start") is None and (best is None or e["end"] > best["end"]): best = e
        total += best["val"] if best else 0.0
    return total

def sic(cik):
    f = E / f"info_{cik}.json"
    try: return int(json.loads(f.read_text()).get("sic") or 0)
    except Exception: return 0

FINANCE_ARMS = {"GM", "F", "KMX", "CAT", "DE", "HOG", "PCAR", "TSLA", "HPE", "IBM", "CNH", "AN", "LAD"}
rows = []
for t, x in runs.items():
    a, v, p = x.get("assumptions"), x.get("valuation") or {}, x["data"]["price"]
    if not a or v.get("base_value_per_share") is None: continue
    an = pd.read_csv(f"{t}_statements.csv", index_col="line_item")
    if "operating_income" not in an.index or "revenue" not in an.index: continue
    yrs = list(an.columns)[-10:]
    off = a["margin"] - a["margin_reported"]
    m = (an.loc["operating_income", yrs] / an.loc["revenue", yrs]).dropna() + off
    rev = an.loc["revenue", yrs].dropna()
    cagr10 = (rev.iloc[-1] / rev.iloc[0]) ** (1 / (len(rev) - 1)) - 1 if len(rev) >= 6 and rev.iloc[0] > 0 else None
    # 1. median margin
    med = float(m.iloc[-10:].median() if a.get("cyclical") else m.iloc[-5:].median()) if len(m) >= 3 else a["target_margin"]
    tm1 = min(med, a["target_margin"] if a["target_margin"] > med else med)
    # 2. growth floor
    g2 = a["growth"]
    if g2 < 0 and cagr10 is not None and cagr10 > 0: g2 = 0.0
    # 3. reinvestment without goodwill
    cik = tab.get(t, "")
    gw = latest_instant(cik, ["Goodwill", "IntangibleAssetsNetExcludingGoodwill"])
    ic = a["revenue"] / a["sales_to_capital"] if a["sales_to_capital"] else None
    e_ = an.loc["total_equity"].dropna() if "total_equity" in an.index else []
    eq = e_.iloc[-1] if len(e_) else 0
    ic_now = eq + a["debt"] - a["cash"]
    s3 = a["sales_to_capital"]
    if ic_now - gw > 0:
        turn_ex = a["revenue"] / (ic_now - gw)
        if turn_ex > s3: s3 = min(turn_ex, max(4.0, s3), 10.0)
    # 4. lasting advantage: return on capital above cost every one of the last 10 years
    tax = 0.25
    ic_hist = (an.loc["total_equity", yrs] + an.loc["total_debt", yrs].fillna(0) - an.loc["cash", yrs].fillna(0)) if "total_debt" in an.index else None
    roic = (an.loc["operating_income", yrs] * (1 - tax) / ic_hist) if ic_hist is not None else None
    moat = roic is not None and len(roic.dropna()) >= 10 and all((r > a["wacc"]) or (i <= 0 and o > 0)
             for r, i, o in zip(roic, ic_hist, an.loc["operating_income", yrs]))
    prem = 0.05 if moat else 0.0
    # 5. does not fit
    s = sic(cik)
    nofit = ("utility" if 4900 <= s < 5000 else "finance arm" if t in FINANCE_ARMS else "")
    def val(**kw):
        g = kw.pop("growth", None)
        try: return va.project(dict(a, **kw), growth=g)[0]
        except Exception: return None
    base = v["base_value_per_share"]
    allv = val(target_margin=tm1, growth=g2, sales_to_capital=s3, terminal_roic_premium=prem)
    rows.append(dict(t=t, price=p, base=base, f1=val(target_margin=tm1), f2=val(growth=g2), f3=val(sales_to_capital=s3),
                     f4=val(terminal_roic_premium=prem), all=allv, nofit=nofit, moat=moat,
                     tm=a["target_margin"], tm1=tm1, g=a["growth"], g2=g2, s2c=a["sales_to_capital"], s3=s3))
d = pd.DataFrame(rows)
d.to_csv("/home/claude/engine/study/calibration_test.csv", index=False)
ok = d[d.nofit == ""]
def summ(col):
    k = ok[col] / ok.price
    anom = ((k < 0.35) | (k > 2.5) | (ok[col] <= 0)).sum()
    return f"median value/price {k.median():.2f}   anomalies {anom:3d} of {len(ok)}   within 0.67-1.5x of price {((k >= 0.67) & (k <= 1.5)).sum():3d}"
print(f"excluded as model does not fit: {(d.nofit != '').sum()} ({', '.join(d[d.nofit != ''].t)})")
for col, lab in [("base", "today's model"), ("f1", "1 median margin"), ("f2", "2 growth floor"), ("f3", "3 reinvestment ex goodwill"),
                 ("f4", "4 lasting advantage (D4)"), ("all", "all four")]:
    print(f"{lab:30s} {summ(col)}")
print("\ncompanies the fixes changed most (value per share):")
ok = ok.assign(change=ok["all"] / ok.base)
show = ok.reindex(ok.change.abs().sort_values(ascending=False).index).head(25)
print(show[["t", "price", "base", "f1", "f2", "f3", "f4", "all", "tm", "tm1", "g", "g2", "s2c", "s3", "moat"]].round(2).to_string(index=False))
