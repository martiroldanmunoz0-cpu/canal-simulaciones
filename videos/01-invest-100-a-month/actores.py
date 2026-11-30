"""Personajes de ESTE vídeo (01). Diseñados para este guion; otros vídeos crean los suyos.

ACT[visual](fig, ax, t, seg, ctx) dibuja los personajes encima de la escena.
t = progreso 0..1 de la escena, seg = segundos desde el inicio de la escena.
"""
import math, os, sys
import numpy as np
import matplotlib.patches as mp
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "herramientas"))
from personajes import Personaje, escenario, en_pixeles

GREEN, RED, GOLD, PAPER, PURPLE, BLUE, GREY = "#7FA38F", "#E0493D", "#E9C46A", "#F3EBDD", "#B8A3D9", "#8FC1E3", "#4a5a52"
ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3

# --- reparto del vídeo 01
MARGIN   = Personaje("lapiz", RED, "feliz", piernas=False, tam=0.62)
STEADY   = Personaje("judia", GREEN, "feliz", semilla=1, tam=0.75)
PANICKER = Personaje("judia", RED, "panico", ["sudor"], semilla=2, tam=0.75)
LUCKY    = Personaje("alto", GOLD, "chulo", ["chistera", "monoculo"], semilla=3, tam=0.7)
UNLUCKY  = Personaje("bola", RED, "triste", ["lagrimas"], semilla=4, tam=0.7)
LATE     = Personaje("bola", PURPLE, "dormido", ["zzz"], semilla=5, tam=0.75)
DOUBLER  = Personaje("caja", BLUE, "enfadado", ["sudor", "corbata"], semilla=6, tam=0.7)
YOUNG    = Personaje("judia", GOLD, "feliz", ["gorra"], semilla=7, tam=0.75)
SHILLER  = Personaje("papel", PAPER, "chulo", ["gafas"], semilla=8, tam=0.75)
CRASH    = Personaje("nube", GREY, "enfadado", semilla=9, tam=0.55, brazos=False)
SNOWBALL = Personaje("bola", PAPER, "feliz", semilla=10, tam=0.8)
COIN     = lambda i: Personaje("moneda", GOLD, "feliz", semilla=20 + i, tam=0.45, brazos=False)


def entra(t, t0, dur=0.08):
    return ease((t - t0) / dur)


def cash_pile(st, x, y, s=1.0, a=1.0):
    for k, (w, c) in enumerate(((150, "#5E8C61"), (126, "#6FA172"), (96, "#5E8C61"))):
        st.add_patch(mp.FancyBboxPatch((x - w * s / 2, y + k * 28 * s), w * s, 26 * s, boxstyle="round,pad=0,rounding_size=4",
                                       fc=c, ec="none", alpha=a, zorder=55))


def a_fan(fig, ax, t, seg, c):
    st = escenario(fig)
    yrs, paths, up, lo, hi = c["YRS"], c["paths"], c["up"], c["lo"], c["hi"]
    i = max(1, up - 1)
    x, y = en_pixeles(ax, fig, yrs[i], paths[hi, i]); STEADY.dibujar(st, x, y + 4, t=seg, accion="andar")
    x, y = en_pixeles(ax, fig, yrs[i], paths[lo, i]); PANICKER.dibujar(st, x, y + 4, t=seg, accion="andar")


def a_deal(fig, ax, t, seg, c):
    st = escenario(fig)
    YOUNG.dibujar(st, 1620, 610, escala=1.4, t=seg, accion="saludar" if t < 0.3 else "respirar")
    for i in range(6):
        k = (seg * 0.9 + i / 6) % 1.0
        if t > 0.08:
            x = 1450 + 60 * math.sin(i * 2.1)
            y = 980 - k * 330
            COIN(i).dibujar(st, x, y, t=seg, accion="quieto", angulo=k * 360, alpha=entra(t, 0.08) * (1 - k ** 3))


def a_history(fig, ax, t, seg, c):
    st = escenario(fig)
    SHILLER.dibujar(st, 1690, 160, escala=1.1, t=seg, accion="señalar", mira=-1)
    for yr, ix in c["crashes"]:
        if c["now"] > yr + 1:
            x, y = en_pixeles(ax, fig, yr, c["idx"][ix])
            CRASH.dibujar(st, x - 10, y - 150, t=seg, accion="temblar", alpha=min(1, (c["now"] - yr - 1) / 4))


def a_blocks(fig, ax, t, seg, c):
    st = escenario(fig)
    for k, p in enumerate((STEADY, LATE if False else Personaje("caja", BLUE, "sorpresa", semilla=30, tam=0.6),
                           Personaje("triangulo", GOLD, "feliz", ["pajarita"], semilla=31, tam=0.55))):
        a = entra(t, k * 0.22, 0.1)
        if a > 0:
            p.dibujar(st, 1850, 600 - k * 165, escala=0.8, t=seg, accion="saltar" if t < k * 0.22 + 0.3 else "respirar", alpha=a)


def a_run(fig, ax, t, seg, c):
    st = escenario(fig)
    yrs, paths, up = c["YRS"], c["paths"], c["up"]
    riders = c["riders"]
    cols = [GREEN, RED, GOLD, PURPLE, BLUE, PAPER]
    formas = ["judia", "bola", "caja", "triangulo", "alto", "judia"]
    for j, idx in enumerate(riders):
        x, y = en_pixeles(ax, fig, yrs[up - 1], min(paths[idx, up - 1], 990_000))
        p = Personaje(formas[j % 6], cols[j % 6], "feliz" if paths[idx, up - 1] > c["med"] else "sorpresa", semilla=40 + j, tam=0.38, brazos=False)
        p.dibujar(st, x, y + 3, t=seg, accion="andar")


def a_hist(fig, ax, t, seg, c):
    st = escenario(fig)
    if t > 0.62:
        x, y = en_pixeles(ax, fig, c["p10"], 0)
        UNLUCKY.dibujar(st, x - 70, 200, t=seg, accion="respirar", alpha=entra(t, 0.62))
    if t > 0.75:
        x, y = en_pixeles(ax, fig, c["p90"], 0)
        LUCKY.dibujar(st, x + 80, 200, t=seg, accion="celebrar", alpha=entra(t, 0.75))
    if t > 0.45:
        x, y = en_pixeles(ax, fig, c["med"], 0)
        MARGIN.dibujar(st, x + 40, 520, t=seg, accion="señalar", mira=-1, angulo=-25, alpha=entra(t, 0.45))


def a_extremes(fig, ax, t, seg, c):
    st = escenario(fig)
    yrs, paths, up = c["YRS"], c["paths"], c["up"]
    i = max(1, up - 1)
    x, y = en_pixeles(ax, fig, yrs[i], paths[c["imax"], i]); LUCKY.dibujar(st, x, y + 4, t=seg, accion="celebrar" if t > 0.6 else "andar")
    x, y = en_pixeles(ax, fig, yrs[i], paths[c["imin"], i]); UNLUCKY.dibujar(st, x, y + 4, t=seg, accion="respirar" if t > 0.6 else "andar")


def a_windows(fig, ax, t, seg, c):
    st = escenario(fig)
    if t > 0.5:
        x, y = en_pixeles(ax, fig, c["wx"], c["wy"]); Personaje("bola", RED, "triste", semilla=50, tam=0.5).dibujar(st, x, y + 4, t=seg, accion="respirar", alpha=entra(t, 0.5))
    if t > 0.62:
        x, y = en_pixeles(ax, fig, c["bx"], c["by"]); Personaje("alto", GOLD, "chulo", ["chistera"], semilla=51, tam=0.5).dibujar(st, x, y + 4, t=seg, accion="celebrar", alpha=entra(t, 0.62))
    if t > 0.82:
        MARGIN.dibujar(st, 1760, 700, t=seg, accion="señalar", mira=-1, angulo=-20, alpha=entra(t, 0.82))


def a_panic_example(fig, ax, t, seg, c):
    st = escenario(fig)
    yrs, st_p, pa, up, sell, rb = c["YRS"], c["st"], c["pa"], c["up"], c["sell"], c["rb"]
    i = max(1, up - 1)
    x, y = en_pixeles(ax, fig, yrs[i], st_p[i]); STEADY.dibujar(st, x, y + 4, t=seg, accion="andar")
    px, py = en_pixeles(ax, fig, yrs[sell], pa[sell])
    pile_x, pile_y = px + 120, 175
    if i > sell: cash_pile(st, pile_x, pile_y, 0.9, entra(i, sell, 6))
    if i <= sell:
        x, y = en_pixeles(ax, fig, yrs[i], pa[i]); PANICKER.dibujar(st, x, y + 4, t=seg, accion="andar")
    elif rb is None or i < rb:
        k = min(1, (i - sell) / 8)
        x = px + (pile_x - 50 - px) * k; y = py + (pile_y + 80 - py) * k
        PANICKER.dibujar(st, x, y, t=seg, accion="huir" if k < 1 else "temblar")
    else:
        x, y = en_pixeles(ax, fig, yrs[i], pa[i]); Personaje("judia", RED, "neutral", semilla=2, tam=0.75).dibujar(st, x, y + 4, t=seg, accion="andar")


def a_panic_hist(fig, ax, t, seg, c):
    st = escenario(fig)
    if t > 0.75:
        k = ease((t - 0.75) / 0.18)
        cx, cy, r = 1600, 735, 150
        ang = np.linspace(0, 2 * math.pi * k, 80)
        st.plot(cx + r * 1.15 * np.cos(ang + 2.5), cy + r * 0.62 * np.sin(ang + 2.5), color=RED, lw=6, zorder=58, solid_capstyle="round")
        a = ang[-1] + 2.5
        MARGIN.dibujar(st, cx + r * 1.15 * math.cos(a), cy + r * 0.62 * math.sin(a), t=seg, accion="quieto", angulo=25, escala=0.9)
    if t > 0.3:
        PANICKER.dibujar(st, 520, 640, t=seg, accion="temblar", alpha=entra(t, 0.3))
        cash_pile(st, 520, 560, 0.7, entra(t, 0.3))


def a_late(fig, ax, t, seg, c):
    st = escenario(fig)
    for i, (p, acc) in enumerate(((YOUNG, "celebrar"), (LATE, "respirar"), (DOUBLER, "temblar"))):
        a = entra(t, i * 0.25 + 0.12)
        if a <= 0: continue
        x, y = en_pixeles(ax, fig, i + 0.18, c["med"][i] * a)
        p.dibujar(st, x, y + 80, t=seg, accion=acc, alpha=a)


def a_close(fig, ax, t, seg, c):
    st = escenario(fig)
    cast = ((SNOWBALL, "respirar"), (STEADY, "saltar"), (Personaje("moneda", GOLD, "sorpresa", semilla=60, tam=0.7, brazos=False), "quieto"))
    for i, (p, acc) in enumerate(cast):
        a = entra(t, 0.12 + i * 0.12, 0.1)
        if a > 0:
            p.dibujar(st, 1780, 640 - i * 152, escala=0.85, t=seg, accion=acc, alpha=a, angulo=(seg * 90 if i == 2 else 0))
    if t > 0.6:
        MARGIN.dibujar(st, 1830, 90, escala=0.8, t=seg, accion="saludar", alpha=entra(t, 0.6))


ACT = {"fan": a_fan, "deal": a_deal, "history": a_history, "blocks": a_blocks, "run": a_run, "hist": a_hist,
       "extremes": a_extremes, "windows": a_windows, "panic_example": a_panic_example, "panic_hist": a_panic_hist,
       "late": a_late, "close": a_close}
