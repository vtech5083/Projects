"""Engine v2 against v2.1 (same yardstick as v1 against v2) on the same company-dates, judged as written in rule-v2.md
(30 Nov 2026, before this was run):
  1. ranking: Spearman rank correlation of value/price with the next 1- and 3-year
     return, per year, averaged (t-statistic across years); top fifth minus bottom fifth;
  2. the rule's picks: equal-weighted, held one year, against all companies and SPY.
Decision: v2.1 replaces v2 unless both average rank correlations are lower by more than 0.03 (rule-v2.1.md).
"""
import json, math
from pathlib import Path
import pandas as pd

RET = pd.read_csv("study/backtest2_results_v1.csv")[["date", "ticker", "ret_1y", "ret_3y", "spy_1y"]]
DIRS = {"v2": Path("/tmp/valuation_backtest2_v2"), "v2.1": Path("/tmp/valuation_backtest2")}
OLD, NEW = "v2", "v2.1"


def load(name):
    rows = []
    for d in sorted(p.name for p in DIRS[name].iterdir() if p.name[:2] == "20"):
        f = DIRS[name] / d / "runs" / "latest.json"
        if not f.exists():
            continue
        for t, x in json.loads(f.read_text()).items():
            v = (x.get("valuation") or {}).get("base_value_per_share")
            fits = x.get("verdict") != "Model does not fit"
            rows.append({"date": d, "ticker": t, "vp": v / x["data"]["price"] if v is not None and x["data"]["price"] else None,
                         "passes": bool(x.get("passes_rule")), "fits": fits, "verdict": x.get("verdict")})
    return pd.DataFrame(rows).merge(RET, on=["date", "ticker"], how="inner")


def ic_stats(df, col):
    ics = []
    for d, g in df.dropna(subset=["vp", col]).groupby("date"):
        if len(g) >= 20:
            ics.append(g["vp"].rank().corr(g[col].rank()))
    m = sum(ics) / len(ics)
    sd = (sum((x - m) ** 2 for x in ics) / (len(ics) - 1)) ** 0.5
    return m, m / (sd / len(ics) ** 0.5), len(ics)


def spread(df, col):
    out = []
    for d, g in df.dropna(subset=["vp", col]).groupby("date"):
        if len(g) >= 20:
            q = pd.qcut(g["vp"].rank(method="first"), 5, labels=False)
            out.append(g[q == 4][col].mean() - g[q == 0][col].mean())
    return sum(out) / len(out)


def rule(df):
    yr, al, sp = [], [], []
    for d, g in df.dropna(subset=["ret_1y"]).groupby("date"):
        k = g[g.passes]
        yr.append(k.ret_1y.mean() if len(k) else 0.0); al.append(g.ret_1y.mean()); sp.append(g.spy_1y.iloc[0])
    avg = lambda xs: sum(xs) / len(xs)
    return avg(yr), math.prod(1 + x for x in yr), min(yr), sum(r > a for r, a in zip(yr, al)), len(yr), avg(al), avg(sp)


lines = []
p = lambda s="": lines.append(s)
data = {n: load(n) for n in DIRS}
common = set(map(tuple, data[OLD][data[OLD].fits].dropna(subset=["vp"])[["date", "ticker"]].values)) & \
         set(map(tuple, data[NEW][data[NEW].fits].dropna(subset=["vp"])[["date", "ticker"]].values))
for label, sel in (("each version on the companies it values", lambda n, d: d[d.fits]),
                   ("same company-dates in both (either version's 'model does not fit' left out of both)",
                    lambda n, d: d[[ (a, b) in common for a, b in zip(d.date, d.ticker)]])):
    p(f"== {label} ==")
    p("        companies  1-yr rank corr (t)   3-yr rank corr (t)   top-minus-bottom fifth 1y / 3y")
    res = {}
    for n, d in data.items():
        s = sel(n, d)
        i1, t1, _ = ic_stats(s, "ret_1y"); i3, t3, _ = ic_stats(s, "ret_3y")
        res[n] = (i1, i3)
        p(f"  {n}   {len(s.dropna(subset=['vp'])):6d}     {i1:+.3f} ({t1:+.2f})       {i3:+.3f} ({t3:+.2f})        "
          f"{spread(s, 'ret_1y'):+.1%} / {spread(s, 'ret_3y'):+.1%}")
    p()
for n, d in data.items():
    a, c, w, beat, ny, al, sp = rule(d)
    p(f"rule picks, {n}: {a:+.1%}/yr, $1 -> {c:.2f}, worst year {w:+.1%}, beat all companies {beat}/{ny} "
      f"(all {al:+.1%}, SPY {sp:+.1%}); picks per year {d[d.passes].groupby('date').size().mean():.0f}")
i1v1, i3v1 = [ic_stats(data[OLD][data[OLD].fits], c)[0] for c in ("ret_1y", "ret_3y")]
i1v2, i3v2 = [ic_stats(data[NEW][data[NEW].fits], c)[0] for c in ("ret_1y", "ret_3y")]
worse = (i1v1 - i1v2 > 0.03) and (i3v1 - i3v2 > 0.03)
p()
p("decision rule (written in advance): v2.1 replaces v2 unless both rank correlations are lower by more than 0.03 -> "
  + ("KEEP v2" if worse else "ADOPT v2.1"))
Path("study/compare_v2_v21.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
