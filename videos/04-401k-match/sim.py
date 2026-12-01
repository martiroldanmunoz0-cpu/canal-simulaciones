"""Vídeo 04 · 401k match. Every real 43-year career (age 22 -> 65) in US stock market history since 1871.

Data: Robert Shiller's monthly S&P 500 dataset (same file as video 01), 1871-01 to 2023-06.
TOTAL real returns (price + dividends, adjusted by CPI): all dollars are today's dollars. No fees, no taxes.

Example worker: $50,000 salary (constant in today's dollars, an illustrative round number, not a statistic).
Example plan: employer matches 50 cents per dollar on the first 6% of pay (Vanguard's 'typical plan design' benchmark).
Contributions every month, invested in a US stock index fund (the S&P 500 here, a simplification:
many 401ks default to target-date funds).

Scenarios (per year, % of salary):
  default3  : worker 3% (the auto-enrollment default in 32% of Vanguard auto-enrollment plans, 2025) -> match 1.5%
  full6     : worker 6% -> match 3%
  gap       : the missed match alone (1.5% = $750/yr), what the 3% default leaves on the table
  late32    : full 6% but starting at 32 (33 years)
"""
import json, os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
SAL = 50_000.0; YEARS = 43

df = pd.read_csv(os.path.join(ROOT, "videos", "01-invest-100-a-month", "data", "sp500_shiller.csv"), parse_dates=["Date"])
df = df[(df["Consumer Price Index"] > 0) & (df["Date"] <= "2023-06-01")].reset_index(drop=True)
p, d, cpi = df["SP500"].values, df["Dividend"].values, df["Consumer Price Index"].values
real = (p[1:] + d[1:] / 12.0) / p[:-1] * cpi[:-1] / cpi[1:]
dates = pd.to_datetime(df["Date"].values[1:])
M = YEARS * 12


def career(start, rate, months=M, skip=0):
    """rate: % of salary per year contributed. Contribution at start of month. Returns path (months,)."""
    v, path, pmt = 0.0, np.zeros(months), SAL * rate / 12
    for i in range(months):
        if i >= skip: v += pmt
        v *= real[start + i]; path[i] = v
    return path


starts = range(0, len(real) - M + 1)
res = {k: [] for k in ("default3", "full6", "gap", "late32", "own3extra")}
paths = {}
for s in starts:
    a = career(s, .045); b = career(s, .09); g = career(s, .015); l = career(s, .09, skip=120)
    res["default3"].append(a[-1]); res["full6"].append(b[-1]); res["gap"].append(g[-1]); res["late32"].append(l[-1])
    res["own3extra"].append(career(s, .03)[-1])
    if s % 12 == 0: paths[str(dates[s].year)] = {"gap": g[::12].round(0).tolist(), "full6": b[::12].round(0).tolist(), "default3": a[::12].round(0).tolist(), "late32": l[::12].round(0).tolist()}
R = {k: np.array(v) for k, v in res.items()}
q = lambda x: {"p10": float(np.percentile(x, 10)), "median": float(np.median(x)), "p90": float(np.percentile(x, 90)), "min": float(x.min()), "max": float(x.max())}
worst = int(R["gap"].argmin()); best = int(R["gap"].argmax())
out = {
    "n_careers": len(R["gap"]), "first_start": str(dates[0].date()), "last_start": str(dates[len(R["gap"]) - 1].date()),
    "salary": SAL, "years": YEARS,
    "missed_match_per_year": SAL * .015, "missed_match_total_contributed": SAL * .015 * YEARS,
    "gap": q(R["gap"]), "default3": q(R["default3"]), "full6": q(R["full6"]), "late32": q(R["late32"]), "own3extra": q(R["own3extra"]),
    "gap_worst_start": str(dates[worst].date()), "gap_best_start": str(dates[best].date()),
    "share_gap_over_100k": float((R["gap"] > 100_000).mean()), "share_gap_over_200k": float((R["gap"] > 200_000).mean()),
    "full_minus_default_median": float(np.median(R["full6"] - R["default3"])),
    "late_cost_median": float(np.median(R["full6"] - R["late32"])),
    # vesting example: 3-year cliff, quit after 2 years 11 months at 6%/3% match, money not invested-adjusted (cash value)
    "vesting_forfeit_35months": SAL * .03 / 12 * 35,
    "gap_hist": np.histogram(R["gap"], bins=40)[0].tolist(), "gap_hist_edges": np.histogram(R["gap"], bins=40)[1].round(0).tolist(),
}
out["gap_all"] = R["gap"].round(0).tolist()
json.dump(out, open(os.path.join(OUT, "results.json"), "w"), indent=1)
json.dump(paths, open(os.path.join(OUT, "paths.json"), "w"))
for k, v in out.items():
    if k not in ("gap_hist", "gap_hist_edges", "gap_all"): print(k, v)
