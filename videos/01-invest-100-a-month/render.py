"""Render the video scene by scene: matplotlib frames piped into ffmpeg.

    python3 render.py               # all scenes, burned-in captions, then concat (+ audio if present)
    python3 render.py s05_run       # one scene
    CAPTIONS=0 python3 render.py    # no burned captions

Scene length = narration audio length (audio/<id>.wav) if it exists, else an estimate at 150 wpm.
"""
import json, os, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.collections import LineCollection
from actores import ACT

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "..", "marca", "fonts")
for f in os.listdir(FONTS):
    font_manager.fontManager.addfont(os.path.join(FONTS, f))
SERIF, MONO, HAND = "DM Serif Display", "IBM Plex Mono", "Caveat"
BG, PAPER, RED, DIM, MID, GOLD = "#12261C", "#F3EBDD", "#E0493D", "#2f5243", "#7FA38F", "#E9C46A"
W, H, FPS = 1920, 1080, 30
CAPTIONS = os.environ.get("CAPTIONS", "1") == "1"

S = json.load(open(os.path.join(HERE, "script.json")))["scenes"]
R = json.load(open(os.path.join(HERE, "out", "results.json")))
P = dict(np.load(os.path.join(HERE, "out", "paths.npz")))
SCENES_DIR = os.path.join(HERE, "out", "scenes"); os.makedirs(SCENES_DIR, exist_ok=True)


def duration(scene):
    wav = os.path.join(HERE, "audio", scene["id"] + ".wav")
    if os.path.exists(wav):
        with wave.open(wav) as w:
            return w.getnframes() / w.getframerate() + 0.5
    return len(scene["text"].split()) / 150 * 60 + 0.8


def money(v):
    if v >= 1e6: return f"${v/1e6:.1f}M"
    if v >= 1e3: return f"${v/1e3:,.0f}K"
    return f"${v:,.0f}"


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def new_fig():
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=BG)
    return fig


def chart_ax(fig, rect=(0.09, 0.17, 0.84, 0.66)):
    ax = fig.add_axes(rect, facecolor=BG)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    for s in ("left", "bottom"): ax.spines[s].set_color(DIM)
    ax.tick_params(colors=MID, labelsize=20)
    for lab in ax.get_xticklabels() + ax.get_yticklabels(): lab.set_fontfamily(MONO)
    ax.grid(color=DIM, alpha=0.35, linewidth=1)
    if getattr(fig, "_main_ax", None) is None: fig._main_ax = ax
    return ax


def title(fig, text, sub=None, alpha=1.0):
    fig.text(0.09, 0.9, text, color=PAPER, fontsize=46, fontfamily=SERIF, alpha=alpha, va="center")
    if sub: fig.text(0.09, 0.845, sub, color=MID, fontsize=22, fontfamily=MONO, alpha=alpha, va="center")


def caption(fig, scene, t):
    if not CAPTIONS: return
    words = scene["text"].split()
    chunks = [words[i:i + 9] for i in range(0, len(words), 9)]
    i = min(int(t * len(chunks)), len(chunks) - 1)
    fig.text(0.5, 0.045, " ".join(chunks[i]), color=PAPER, fontsize=28, fontfamily=MONO, ha="center",
             va="center", bbox=dict(boxstyle="round,pad=0.4", fc="#0b1711", ec="none", alpha=0.85))


def watermark(fig):
    fig.text(0.985, 0.965, "Margin Notes", color=DIM, fontsize=20, fontfamily=SERIF, ha="right", va="center")


# ---------------------------------------------------------------- data shortcuts
MONTHS = P["steady"].shape[1]
YRS = np.arange(MONTHS) / 12 + 1 / 12
RNG = np.random.default_rng(7)
SAMPLE = RNG.choice(P["steady"].shape[0], 350, replace=False)
FINAL = P["steady"][:, -1]
NEAR = lambda v: int(np.abs(FINAL - v).argmin())


def lines(ax, data, upto, color=MID, alpha=0.18, lw=1.2):
    segs = [np.column_stack([YRS[:upto], row[:upto]]) for row in data]
    ax.add_collection(LineCollection(segs, colors=color, alpha=alpha, linewidths=lw))


# ---------------------------------------------------------------- scenes
def sc_fan(fig, t, s):
    ax = chart_ax(fig, (0.09, 0.17, 0.78, 0.66))
    up = max(2, int(ease(t / 0.7) * MONTHS))
    ax.set_xlim(0, 40); ax.set_ylim(0, 900_000)
    ax.yaxis.set_major_formatter(lambda v, _: money(v))
    lines(ax, P["steady"][SAMPLE], up)
    lo, hi = NEAR(R["steady"]["p10"]), NEAR(R["steady"]["p90"])
    for idx, c in ((lo, RED), (hi, GOLD)):
        ax.plot(YRS[:up], P["steady"][idx, :up], color=c, lw=4)
    if t > 0.72:
        a = ease((t - 0.72) / 0.15)
        ax.text(40.3, P["steady"][hi, -1], money(R["steady"]["p90"]), color=GOLD, fontsize=34, fontfamily=MONO, va="center", alpha=a)
        ax.text(40.3, P["steady"][lo, -1] + 40000, money(R["steady"]["p10"]), color=RED, fontsize=34, fontfamily=MONO, va="center", alpha=a)
    fig._ctx = dict(YRS=YRS, paths=P["steady"], up=up, lo=lo, hi=hi)
    ax.set_xlabel("years investing", color=MID, fontsize=22, fontfamily=MONO)
    title(fig, "$100 a month. 40 years. Same money.", "10,000 simulated lives · today's dollars")


def sc_deal(fig, t, s):
    rows = [("$100", "every month"), ("× 480", "months (age 25 to 65)"), ("= $48,000", "of their own money")]
    for i, (big, small) in enumerate(rows):
        a = ease((t - i * 0.18) / 0.15)
        y = 0.68 - i * 0.17
        fig.text(0.18, y, big, color=GOLD if i == 2 else PAPER, fontsize=92, fontfamily=SERIF, alpha=a, va="center")
        fig.text(0.56, y, small, color=MID, fontsize=34, fontfamily=MONO, alpha=a, va="center")
    a = ease((t - 0.62) / 0.15)
    fig.text(0.18, 0.2, "today's dollars  ·  no fees  ·  no taxes  ·  just the market", color=RED,
             fontsize=36, fontfamily=HAND, alpha=a, va="center")


HIST = None
def history_index():
    import pandas as pd
    df = pd.read_csv(os.path.join(HERE, "data", "sp500_shiller.csv"), parse_dates=["Date"])
    df = df[(df["Consumer Price Index"] > 0) & (df["Date"] <= "2023-06-01")].reset_index(drop=True)
    p, d, c = df["SP500"].values, df["Dividend"].values, df["Consumer Price Index"].values
    g = (p[1:] + d[1:] / 12) / p[:-1] * c[:-1] / c[1:]
    idx = np.concatenate([[1.0], np.cumprod(g)])
    yrs = df["Date"].dt.year.values + (df["Date"].dt.month.values - 1) / 12
    return yrs, idx


def sc_history(fig, t, s):
    global HIST
    if HIST is None: HIST = history_index()
    yrs, idx = HIST
    ax = chart_ax(fig)
    ax.set_yscale("log"); ax.set_xlim(1871, 2024); ax.set_ylim(idx.min() * 0.7, idx.max() * 12)
    up = max(2, int(ease(t / 0.8) * len(yrs)))
    ax.plot(yrs[:up], idx[:up], color=GOLD, lw=3)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}×" if v >= 1 else f"{v:.1f}×")
    fig._ctx = dict(idx=idx, now=yrs[up - 1], crashes=[(yr, int(np.abs(yrs - yr).argmin())) for yr in (1929.7, 1973, 2000.2, 2008.7)])
    for yr, lab, dx in ((1929.7, "1929", 0), (1973, "1970s", 0), (2000.2, "dot-com", -40), (2008.7, "2008", 40)):
        if yrs[up - 1] > yr + 1:
            k = int(np.abs(yrs - yr).argmin())
            ax.annotate(lab, (yrs[k], idx[k]), xytext=(dx, 70), textcoords="offset points", color=RED,
                        fontsize=34, fontfamily=HAND, ha="center", arrowprops=dict(arrowstyle="-", color=RED, lw=2))
    title(fig, "152 years of the US stock market", "Shiller data 1871-2023 · dividends reinvested · after inflation · log scale")


def sc_blocks(fig, t, s):
    ax = fig.add_axes((0.06, 0.12, 0.84, 0.7)); ax.axis("off"); ax.set_xlim(1871, 2024); ax.set_ylim(0, 10); fig._main_ax = ax
    ax.add_patch(plt.Rectangle((1871, 8), 152.5, 0.8, color=DIM))
    ax.text(1871, 9.2, "1871", color=MID, fontsize=20, fontfamily=MONO)
    ax.text(2023, 9.2, "2023", color=MID, fontsize=20, fontfamily=MONO, ha="right")
    rng = np.random.default_rng(3)
    cols = [GOLD, RED, MID, PAPER]
    for person in range(3):
        y = 5.6 - person * 2.2
        ax.text(1871, y + 0.95, f"life #{rng.integers(1, 10000):,}", color=PAPER, fontsize=22, fontfamily=MONO)
        starts = rng.integers(1871, 2020, 14)
        for b, st in enumerate(starts):
            k = ease((t - person * 0.22 - b * 0.012) / 0.1)
            if k <= 0: continue
            x_end = 1871 + b * 3 * (152 / 42) * 1.0
            x = st + (x_end - st) * k
            yy = 8 + (y - 8) * k
            ax.add_patch(plt.Rectangle((x, yy), 3 * (152 / 42) * 0.95, 0.8, color=cols[int(st) % 4], alpha=0.85))
    title(fig, "Real history, shuffled into 10,000 lives", "random 3-year stretches stitched into 40 years")


def sc_run(fig, t, s):
    ax = chart_ax(fig)
    up = max(2, int(min(t / 0.92, 1) * MONTHS))
    ax.set_xlim(0, 40); ax.set_ylim(0, 1_000_000)
    ax.yaxis.set_major_formatter(lambda v, _: money(v))
    lines(ax, P["steady"][SAMPLE], up, alpha=0.2)
    med = np.median(P["steady"][:, :up], axis=0)
    ax.plot(YRS[:up], med, color=GOLD, lw=4)
    ax.text(YRS[up - 1] + 0.4, med[-1], "median", color=GOLD, fontsize=26, fontfamily=HAND, va="center")
    order = np.argsort(P["steady"][SAMPLE, -1])
    fig._ctx = dict(YRS=YRS, paths=P["steady"], up=up, med=med[-1], riders=[NEAR(np.percentile(FINAL, q)) for q in (5, 30, 55, 80, 96)])
    fig.text(0.9, 0.9, f"year {YRS[up-1]:4.1f}", color=PAPER, fontsize=40, fontfamily=MONO, ha="right", va="center")
    title(fig, "10,000 lives, 40 years")


def hist_ax(fig, data, bins, t, color=MID, alpha=1.0, ax=None):
    if ax is None:
        ax = chart_ax(fig); ax.set_xscale("log")
    h, e = np.histogram(data, bins=bins)
    ax.bar(e[:-1], h * ease(t), width=np.diff(e), align="edge", color=color, alpha=alpha, edgecolor=BG)
    return ax, h.max()


BINS = np.logspace(np.log10(10_000), np.log10(5_000_000), 70)


def sc_hist(fig, t, s):
    ax, m = hist_ax(fig, FINAL, BINS, t / 0.3)
    ax.set_ylim(0, m * 1.35); ax.set_yticks([])
    ax.xaxis.set_major_formatter(lambda v, _: money(v))
    marks = [(R["contributed"], "you put in $48K ", PAPER, 0.3, "right", 1.25), (R["steady"]["median"], f" median {money(R['steady']['median'])}", GOLD, 0.45, "left", 1.25),
             (R["steady"]["p10"], f"1 in 10 below {money(R['steady']['p10'])} ", RED, 0.62, "right", 1.1), (R["steady"]["p90"], f" 1 in 10 above {money(R['steady']['p90'])}", GOLD, 0.75, "left", 1.1)]
    for i, (x, lab, c, at, ha, yy) in enumerate(marks):
        a = ease((t - at) / 0.08)
        if a <= 0: continue
        ax.axvline(x, color=c, lw=3, alpha=a)
        ax.text(x, m * yy, lab, color=c, fontsize=28, fontfamily=MONO, alpha=a, va="center", ha=ha,
                bbox=dict(fc=BG, ec="none", alpha=0.8, pad=2))
    title(fig, "Where 10,000 retirements landed", "final balance at 65 · log scale")
    fig._ctx = dict(p10=R["steady"]["p10"], p90=R["steady"]["p90"], med=R["steady"]["median"])


def sc_extremes(fig, t, s):
    ax = chart_ax(fig); ax.set_yscale("log")
    lo, hi = int(FINAL.argmin()), int(FINAL.argmax())
    up = max(2, int(ease(t / 0.6) * MONTHS))
    ax.set_xlim(0, 44); ax.set_ylim(1_000, 6_000_000)
    ax.yaxis.set_major_formatter(lambda v, _: money(v))
    contrib = 100 * np.arange(1, MONTHS + 1)
    ax.plot(YRS[:up], contrib[:up], color=PAPER, lw=2, ls="--")
    ax.plot(YRS[:up], P["steady"][hi, :up], color=GOLD, lw=4)
    ax.plot(YRS[:up], P["steady"][lo, :up], color=RED, lw=4)
    if t > 0.62:
        a = ease((t - 0.62) / 0.1)
        ax.text(40.4, FINAL[hi], money(FINAL[hi]), color=GOLD, fontsize=34, fontfamily=MONO, va="center", alpha=a)
        ax.text(40.4, FINAL[lo], money(FINAL[lo]), color=RED, fontsize=34, fontfamily=MONO, va="center", alpha=a)
        ax.text(40.4, contrib[-1], "$48K in", color=PAPER, fontsize=26, fontfamily=MONO, va="center", alpha=a)
    title(fig, "Luckiest vs. unluckiest", "same $100 a month · only the order of the years differs")
    fig._ctx = dict(YRS=YRS, paths=P["steady"], up=up, imax=hi, imin=lo)


def sc_windows(fig, t, s):
    ax = chart_ax(fig)
    rf = P["real_final"]
    start_years = 1871 + 1 / 12 + np.arange(len(rf)) / 12
    n = max(1, int(ease(t / 0.45) * len(rf)))
    ax.bar(start_years[:n], rf[:n], width=1 / 12, color=MID)
    ax.set_xlim(1870, 1985); ax.set_ylim(0, 600_000)
    ax.yaxis.set_major_formatter(lambda v, _: money(v))
    ax.axhline(R["contributed"], color=PAPER, ls="--", lw=2)
    ax.text(1871, R["contributed"] + 15000, "$48K put in", color=PAPER, fontsize=24, fontfamily=MONO)
    ax.set_xlabel("year they started investing", color=MID, fontsize=22, fontfamily=MONO)
    w, b = int(rf.argmin()), int(rf.argmax())
    if t > 0.5:
        a = ease((t - 0.5) / 0.1)
        ax.bar(start_years[w], rf[w], width=0.6, color=RED, alpha=a)
        ax.annotate(f"worst: started {R['real_windows']['worst_start']}\n{money(rf[w])}", (start_years[w], rf[w]), xytext=(90, 190),
                    textcoords="offset points", color=RED, fontsize=26, fontfamily=MONO, alpha=a, bbox=dict(fc=BG, ec="none", alpha=0.85), arrowprops=dict(arrowstyle="-", color=RED))
    if t > 0.62:
        a = ease((t - 0.62) / 0.1)
        ax.bar(start_years[b], rf[b], width=0.6, color=GOLD, alpha=a)
        ax.annotate(f"best: started {R['real_windows']['best_start']}\n{money(rf[b])}", (start_years[b], rf[b]), xytext=(40, -10),
                    textcoords="offset points", color=GOLD, fontsize=26, fontfamily=MONO, alpha=a, bbox=dict(fc=BG, ec="none", alpha=0.85), arrowprops=dict(arrowstyle="-", color=GOLD))
    if t > 0.82:
        fig.text(0.91, 0.78, "0 of 1,350 lost money", color=PAPER, fontsize=34, fontfamily=HAND, ha="right", alpha=ease((t - 0.82) / 0.08))
    title(fig, "Reality check: every real 40-year stretch", "1,350 unshuffled windows of actual history")
    fig._ctx = dict(wx=start_years[w], wy=rf[w], bx=start_years[b], by=rf[b])


def _panic_person():
    pk = np.where(P["panicked"])[0]
    st, pa = P["steady"][pk], P["panic"][pk]
    first = np.argmax(np.abs(st - pa) > 1, axis=1)
    ratio = pa[:, -1] / st[:, -1]
    ok = (first > 15 * 12) & (first < 28 * 12)
    target = np.median(ratio)
    cand = np.where(ok)[0]
    return int(pk[cand[np.abs(ratio[cand] - target).argmin()]])


def sc_panic_example(fig, t, s):
    i = _panic_person()
    st, pa = P["steady"][i], P["panic"][i]
    diff = np.where(np.abs(st - pa) > 1)[0]
    sell = int(diff[0]) if len(diff) else MONTHS // 2
    ax = chart_ax(fig)
    up = max(2, int(ease(t / 0.75) * MONTHS))
    ax.set_xlim(0, 40); ax.set_ylim(0, max(st.max(), pa.max()) * 1.15)
    ax.yaxis.set_major_formatter(lambda v, _: money(v))
    ax.plot(YRS[:up], st[:up], color=MID, lw=3, label="never sells")
    ax.plot(YRS[:up], pa[:up], color=RED, lw=4, label="panics at -30%")
    if up > sell:
        ax.annotate("SELLS", (YRS[sell], pa[sell]), xytext=(-20, 90), textcoords="offset points", color=RED,
                    fontsize=40, fontfamily=HAND, ha="center", arrowprops=dict(arrowstyle="->", color=RED, lw=2))
    back = np.where((np.arange(MONTHS) > sell) & (np.diff(np.concatenate([[0], pa])) > 150))[0]
    flat = np.where((np.arange(MONTHS) > sell + 1) & (np.abs(np.diff(np.concatenate([[0], pa])) - 100) < 1e-3))[0]
    if len(flat):
        rb = flat[-1] + 1 if flat[-1] + 1 < MONTHS else None
        if rb is not None and up > rb + 2 and rb < MONTHS - 3:
            ax.annotate("BUYS BACK", (YRS[rb], pa[rb]), xytext=(0, -110), textcoords="offset points", color=GOLD,
                        fontsize=36, fontfamily=HAND, ha="center", arrowprops=dict(arrowstyle="->", color=GOLD, lw=2))
    leg = ax.legend(loc="upper left", frameon=False, fontsize=24)
    for tx in leg.get_texts(): tx.set_color(PAPER); tx.set_fontfamily(MONO)
    title(fig, "One human rule: sell after a 30% drop", "buy back only when the market is back to its old high")
    flat2 = np.where((np.arange(MONTHS) > sell + 1) & (np.abs(np.diff(np.concatenate([[0], pa])) - 100) < 1e-3))[0]
    fig._ctx = dict(YRS=YRS, st=st, pa=pa, up=up, sell=sell, rb=(int(flat2[-1]) + 1 if len(flat2) else None))


def sc_panic_hist(fig, t, s):
    pk = P["panicked"]
    ax, m1 = hist_ax(fig, P["steady"][pk, -1], BINS, t / 0.25, color=MID, alpha=0.7)
    _, m2 = hist_ax(fig, P["panic"][pk, -1], BINS, (t - 0.3) / 0.25, color=RED, alpha=0.75, ax=ax)
    m = max(m1, m2); ax.set_ylim(0, m * 1.35); ax.set_yticks([])
    ax.xaxis.set_major_formatter(lambda v, _: money(v))
    a = ease((t - 0.55) / 0.1)
    if a > 0:
        ax.axvline(R["panic"]["steady_median_same_people"], color=MID, lw=3, alpha=a)
        ax.axvline(R["panic"]["median_among_panickers"], color=RED, lw=3, alpha=a)
        ax.text(R["panic"]["steady_median_same_people"], m * 1.25, f" held on: {money(R['panic']['steady_median_same_people'])}", color=PAPER, fontsize=30, fontfamily=MONO, alpha=a)
        ax.text(R["panic"]["median_among_panickers"], m * 1.12, f"panicked: {money(R['panic']['median_among_panickers'])} ", color=RED, fontsize=30, fontfamily=MONO, alpha=a, ha="right")
    if t > 0.75:
        loss = 1 - R["panic"]["median_among_panickers"] / R["panic"]["steady_median_same_people"]
        fig.text(0.91, 0.66, f"-{loss:.0%}", color=RED, fontsize=90, fontfamily=SERIF, ha="right", alpha=ease((t - 0.75) / 0.08))
    title(fig, f"{R['panic']['share_panicked']:.0%} hit a 30% drop at least once", "same people, same markets · median results")


def sc_late(fig, t, s):
    ax = chart_ax(fig, (0.09, 0.24, 0.84, 0.54))
    groups = [("start at 25\n$100/mo", R["contributed"], R["steady"]["median"]),
              ("start at 35\n$100/mo", R["late"]["contributed"], R["late"]["median"]),
              ("start at 35\n$200/mo", R["double"]["contributed"], R["double"]["median"])]
    x = np.arange(3)
    for i, (lab, c, m) in enumerate(groups):
        a = ease((t - i * 0.25) / 0.15)
        ax.bar(x[i] - 0.18, c * a, 0.34, color=PAPER, alpha=0.9)
        ax.bar(x[i] + 0.18, m * a, 0.34, color=GOLD if i != 1 else RED)
        if a > 0.95:
            ax.text(x[i] - 0.18, c + 6000, money(c), color=PAPER, fontsize=26, fontfamily=MONO, ha="center")
            ax.text(x[i] + 0.18, m + 6000, money(m), color=GOLD if i != 1 else RED, fontsize=30, fontfamily=MONO, ha="center")
    ax.set_xticks(x); ax.set_xticklabels([g[0] for g in groups], fontsize=24, color=PAPER, fontfamily=MONO)
    ax.set_ylim(0, 320_000); ax.yaxis.set_major_formatter(lambda v, _: money(v))
    fig.patches.append(plt.Rectangle((0.6, 0.855), 0.012, 0.022, color=PAPER, transform=fig.transFigure, figure=fig))
    fig.text(0.618, 0.866, "put in", color=PAPER, fontsize=24, fontfamily=MONO, va="center")
    fig.patches.append(plt.Rectangle((0.72, 0.855), 0.012, 0.022, color=GOLD, transform=fig.transFigure, figure=fig))
    fig.text(0.738, 0.866, "median at 65", color=GOLD, fontsize=24, fontfamily=MONO, va="center")
    title(fig, "Starting 10 years late")
    fig._ctx = dict(med=[g[2] for g in groups])


def sc_close(fig, t, s):
    rows = [("TIME", "you control it", GOLD), ("NOT SELLING", "you control it", GOLD), ("LUCK", "you don't", RED)]
    fig.text(0.09, 0.82, "What decided who got rich", color=PAPER, fontsize=56, fontfamily=SERIF, alpha=ease(t / 0.1))
    for i, (a_, b_, c) in enumerate(rows):
        a = ease((t - 0.12 - i * 0.12) / 0.1)
        fig.text(0.12, 0.62 - i * 0.14, a_, color=c, fontsize=64, fontfamily=SERIF, alpha=a, va="center")
        fig.text(0.55, 0.62 - i * 0.14, b_, color=MID, fontsize=36, fontfamily=MONO, alpha=a, va="center")
    a = ease((t - 0.6) / 0.1)
    fig.text(0.12, 0.2, "simulation, not financial advice  ·  method + sources in the description", color=MID,
             fontsize=24, fontfamily=MONO, alpha=a)


VIS = {"fan": sc_fan, "deal": sc_deal, "history": sc_history, "blocks": sc_blocks, "run": sc_run,
       "hist": sc_hist, "extremes": sc_extremes, "windows": sc_windows, "panic_example": sc_panic_example,
       "panic_hist": sc_panic_hist, "late": sc_late, "close": sc_close}


def render_scene(scene):
    dur = duration(scene)
    n = int(dur * FPS)
    out = os.path.join(SCENES_DIR, scene["id"] + ".mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    fig = new_fig()
    for f in range(n):
        fig.clf(); fig.set_facecolor(BG)
        t = f / max(n - 1, 1)
        fig._main_ax = None; fig._ctx = {}
        VIS[scene["visual"]](fig, t, scene)
        if os.environ.get("ACTORES", "1") == "1":
            ACT[scene["visual"]](fig, fig._main_ax, t, t * dur, fig._ctx)
        watermark(fig); caption(fig, scene, t)
        fig.canvas.draw()
        ff.stdin.write(fig.canvas.buffer_rgba().tobytes())
    plt.close(fig); ff.stdin.close(); ff.wait()
    return scene["id"], round(dur, 1)


def concat():
    lst = os.path.join(SCENES_DIR, "list.txt")
    with open(lst, "w") as fh:
        for s in S: fh.write(f"file '{s['id']}.mp4'\n")
    silent = os.path.join(HERE, "out", "video_silent.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
    wavs = [os.path.join(HERE, "audio", s["id"] + ".wav") for s in S]
    if all(os.path.exists(w) for w in wavs):
        # pad each clip by 0.5 s to match duration()
        alst = os.path.join(HERE, "audio", "list.txt")
        with open(alst, "w") as fh:
            for w in wavs: fh.write(f"file '{os.path.basename(w)}'\n")
        voice = os.path.join(HERE, "audio", "voice.wav")
        padded = []
        for w in wavs:
            pw = w.replace(".wav", ".pad.wav"); padded.append(pw)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-af", "apad=pad_dur=0.5", pw], check=True)
        with open(alst, "w") as fh:
            for pw in padded: fh.write(f"file '{os.path.basename(pw)}'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", alst,
                        "-c:a", "pcm_s16le", voice], check=True)
        final = os.path.join(HERE, "out", "video_final.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", voice, "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "192k", "-shortest", final], check=True)
        return final
    return silent


if __name__ == "__main__":
    only = sys.argv[1:]
    todo = [s for s in S if not only or s["id"] in only]
    with Pool(4) as pool:
        for sid, d in pool.imap_unordered(render_scene, todo):
            print("rendered", sid, d, "s", flush=True)
    if not only:
        print("output:", concat())
