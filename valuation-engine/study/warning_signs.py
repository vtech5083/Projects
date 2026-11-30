"""Early-warning signs in one company's quarterly SEC filings: the trends that usually
move before a subscription business's revenue does. Usage: python3 study/warning_signs.py CIK"""
import json, sys
from datetime import date
import pandas as pd

cik = sys.argv[1]
g = json.load(open(f"edgar_cache/facts_{cik}.json"))["facts"]["us-gaap"]

def entries(tag):
    out = {}
    for unit in g.get(tag, {}).get("units", {}).values():
        for e in unit:
            k = (e.get("start"), e["end"])
            if k not in out or e["filed"] > out[k]["filed"]:
                out[k] = e
    return out

def days(s, e):
    return (date.fromisoformat(e) - date.fromisoformat(s)).days

def quarterly(tag):
    """Three-month values by quarter end; Q4 = full year minus nine months."""
    ent = entries(tag); q = {}
    for (s, e), x in ent.items():
        if s and 80 <= days(s, e) <= 100:
            q[e] = x["val"]
    for (s, e), x in ent.items():
        if s and 350 <= days(s, e) <= 380 and e not in q:
            nine = [y["val"] for (s2, e2), y in ent.items() if s2 == s and s2 and 260 <= days(s2, e2) <= 285]
            if nine:
                q[e] = x["val"] - nine[0]
    return pd.Series(q).sort_index()

def ttm(tag):
    """Trailing twelve months at each quarter end, from year-to-date figures."""
    ent = entries(tag); out = {}
    ytd = {e: (s, x["val"]) for (s, e), x in ent.items() if s}
    fy = {e: x["val"] for (s, e), x in ent.items() if s and 350 <= days(s, e) <= 380}
    for e, (s, v) in ytd.items():
        d = days(s, e)
        if 350 <= d <= 380:
            out[e] = v
        elif 80 <= d <= 285:
            prev_fy = [val for fe, val in fy.items() if 0 < days(fe, s) <= 10]  # year that ended just before this one began
            prior = [val for (s2, e2), x in ent.items() if s2 and 350 <= days(e2, e) <= 380 and abs(days(s2, e2) - d) <= 10
                     for val in [x["val"]]]
            if prev_fy and prior:
                out[e] = v + prev_fy[0] - prior[0]
    return pd.Series(out).sort_index()

def instant(tag):
    return pd.Series({e: x["val"] for (s, e), x in entries(tag).items() if s is None}).sort_index()

rev = quarterly("Revenues")
q = pd.DataFrame({"revenue": rev})
q["gross"] = quarterly("GrossProfit")
q["sm"] = quarterly("SellingAndMarketingExpense")
rd_tag = next((t for t in ("ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseSoftwareExcludingAcquiredInProcessCost") if t in g), None)
q["rd"] = quarterly(rd_tag) if rd_tag else None
q["op"] = quarterly("OperatingIncomeLoss")
q = q[q.index >= "2022-01-01"]
out = pd.DataFrame(index=q.index)
out["revenue $B"] = q.revenue / 1e9
out["revenue YoY"] = rev.pct_change(4).reindex(q.index)
rpo = instant("RevenueRemainingPerformanceObligation")
out["RPO YoY"] = rpo.pct_change(4).reindex(q.index) if len(rpo) > 4 else None
dr = instant("ContractWithCustomerLiabilityCurrent")
out["deferred rev YoY"] = dr.pct_change(4).reindex(q.index)
out["gross margin"] = q.gross / q.revenue
out["sales&mkt % rev"] = q.sm / q.revenue
out["R&D % rev"] = q.rd / q.revenue
out["op margin"] = q.op / q.revenue
cfo, capex, sbc, buy, rev12 = (ttm("NetCashProvidedByUsedInOperatingActivities"), ttm("PaymentsToAcquirePropertyPlantAndEquipment"),
                              ttm("ShareBasedCompensation"), ttm("PaymentsForRepurchaseOfCommonStock"), ttm("Revenues"))
out["FCF margin TTM"] = ((cfo - capex) / rev12).reindex(q.index)
out["stock pay % rev TTM"] = (sbc / rev12).reindex(q.index)
out["buybacks / FCF TTM"] = (buy / (cfo - capex)).reindex(q.index)
ar = instant("AccountsReceivableNetCurrent")
out["days to collect"] = (ar.reindex(q.index) / q.revenue * 91)
debt, cash = instant("LongTermDebt"), instant("CashAndCashEquivalentsAtCarryingValue")
out["debt $B"] = debt.reindex(q.index) / 1e9
out["cash $B"] = cash.reindex(q.index) / 1e9
pd.set_option("display.width", 250)
fmt = out.copy()
for c in fmt.columns:
    if "$B" in c: fmt[c] = fmt[c].map(lambda v: "" if pd.isna(v) else f"{v:.2f}")
    elif c == "days to collect": fmt[c] = fmt[c].map(lambda v: "" if pd.isna(v) else f"{v:.0f}")
    else: fmt[c] = fmt[c].map(lambda v: "" if pd.isna(v) else f"{v * 100:.1f}%")
print(fmt.T.to_string())
out.to_csv(f"study/warning_signs_{cik}.csv")
