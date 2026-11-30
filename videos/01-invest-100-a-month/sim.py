"""Simulate 10,000 Americans investing $100/month (today's dollars) in the S&P 500 for 40 years.

Data: Robert Shiller's monthly S&P 500 dataset (via github.com/datasets/s-and-p-500), 1871-01 to
2023-06. Returns are TOTAL returns (price + dividends reinvested), adjusted for inflation (CPI), so
every dollar amount is in constant dollars. No fees, no taxes.

Each simulated life is 40 years assembled from real 3-year stretches of market history drawn at
random (block bootstrap), so crashes and recoveries keep their real shape. As a reality check we
also run every real, unshuffled 40-year window in the data.

Scenarios on the SAME 10,000 market paths:
  steady   - invests $100 every month, never sells
  panic    - same, but sells everything to cash after a 30% drop from the portfolio's peak and
             only buys back once the market has fully recovered to its pre-panic level.
             Cash keeps pace with inflation (0% real), contributions keep going into cash.
  late     - starts 10 years later: 30 years of $100/month
  double   - starts 10 years later with $200/month for 30 years (more money in: $72,000)
"""
import json, os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
RNG = np.random.default_rng(20261130)

N, YEARS, BLOCK = 10_000, 40, 36
MONTHS = YEARS * 12
PMT = 100.0
PANIC_DD = 0.30

df = pd.read_csv(os.path.join(HERE, "data", "sp500_shiller.csv"), parse_dates=["Date"])
df = df[(df["Consumer Price Index"] > 0) & (df["Date"] <= "2023-06-01")].reset_index(drop=True)
p, d, cpi = df["SP500"].values, df["Dividend"].values, df["Consumer Price Index"].values
nominal = (p[1:] + d[1:] / 12.0) / p[:-1]
real = nominal * cpi[:-1] / cpi[1:]                 # real monthly gross total return
dates = df["Date"].values[1:]
T = len(real)


def bootstrap_paths(n, months):
    starts = RNG.integers(0, T - BLOCK, size=(n, months // BLOCK + 1))
    idx = (starts[:, :, None] + np.arange(BLOCK)[None, None, :]).reshape(n, -1)[:, :months]
    return real[idx], idx


def run(R, pmt=PMT, start=0, panic=False):
    """R: (n, months) gross real returns. Contribution at start of month, then the month's return."""
    n, m = R.shape
    inv = np.zeros(n); cash = np.zeros(n); peak = np.zeros(n)
    idx_level = np.ones(n); reentry = np.full(n, np.inf); idx_at_peak = np.ones(n)
    out_mkt = np.zeros(n, bool); ever_panicked = np.zeros(n, bool)
    months_out = np.zeros(n)
    hist = np.zeros((n, m))
    for t in range(m):
        if t >= start:
            inv += np.where(out_mkt, 0, pmt); cash += np.where(out_mkt, pmt, 0)
        inv *= R[:, t]
        idx_level *= R[:, t]
        if panic:
            # back in once the market regains the level it had when they sold
            back = out_mkt & (idx_level >= reentry)
            inv[back] += cash[back]; cash[back] = 0; out_mkt[back] = False
            total = inv
            new_peak = (~out_mkt) & (total >= peak)
            peak = np.where(new_peak, total, peak)
            idx_at_peak = np.where(new_peak, idx_level, idx_at_peak)
            sell = (~out_mkt) & (total < (1 - PANIC_DD) * peak) & (peak > 0)
            cash[sell] += inv[sell]; inv[sell] = 0
            reentry[sell] = idx_at_peak[sell]  # wait until the market is back to its old high
            out_mkt |= sell; ever_panicked |= sell
            peak[sell] = 0
            months_out += out_mkt
        hist[:, t] = inv + cash
    return hist, ever_panicked, months_out


R, idx = bootstrap_paths(N, MONTHS)
steady, _, _ = run(R)
panic, panicked, mout = run(R, panic=True)
late, _, _ = run(R, start=120)
double, _, _ = run(R, pmt=200, start=120)

# Reality check: every real 40-year window, unshuffled
W = T - MONTHS + 1
real_windows = np.stack([real[s:s + MONTHS] for s in range(W)])
real_hist, _, _ = run(real_windows)
real_final = real_hist[:, -1]
best_w, worst_w = int(real_final.argmax()), int(real_final.argmin())

f = steady[:, -1]
pct = lambda a, q: float(np.percentile(a, q))
contrib = PMT * MONTHS
order = np.argsort(f)
res = {
    "data_range": f"{str(df['Date'].iloc[0])[:7]} to {str(df['Date'].iloc[-1])[:7]}",
    "n": N, "years": YEARS, "contributed": contrib,
    "steady": {"median": pct(f, 50), "p10": pct(f, 10), "p90": pct(f, 90), "p1": pct(f, 1), "p99": pct(f, 99),
               "min": float(f.min()), "max": float(f.max()), "mean": float(f.mean()),
               "share_below_contrib": float((f < contrib).mean()),
               "share_above_250k": float((f > 250_000).mean()),
               "share_above_500k": float((f > 500_000).mean())},
    "panic": {"median": pct(panic[:, -1], 50), "share_panicked": float(panicked.mean()),
              "median_among_panickers": pct(panic[panicked, -1], 50),
              "steady_median_same_people": pct(f[panicked], 50),
              "median_years_out_among_panickers": float(np.median(mout[panicked]) / 12)},
    "late": {"contributed": PMT * (MONTHS - 120), "median": pct(late[:, -1], 50)},
    "double": {"contributed": 2 * PMT * (MONTHS - 120), "median": pct(double[:, -1], 50)},
    "real_windows": {"count": W, "median": pct(real_final, 50), "p10": pct(real_final, 10),
                     "p90": pct(real_final, 90), "min": float(real_final.min()), "max": float(real_final.max()),
                     "best_start": str(dates[best_w])[:7], "worst_start": str(dates[worst_w])[:7],
                     "share_below_contrib": float((real_final < contrib).mean())},
    "examples": {"unluckiest_id": int(order[0]), "luckiest_id": int(order[-1]), "median_id": int(order[N // 2])},
}
json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
np.savez_compressed(os.path.join(OUT, "paths.npz"), steady=steady.astype(np.float32),
                    panic=panic.astype(np.float32), late=late.astype(np.float32),
                    double=double.astype(np.float32), panicked=panicked,
                    real_final=real_final.astype(np.float32))
print(json.dumps(res, indent=1))
