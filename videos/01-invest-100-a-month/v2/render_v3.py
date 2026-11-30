"""Prueba v2: primeros 55 s del vídeo 01 con cámara, personajes que actúan, sincronía con la voz,
efectos, música y subtítulos palabra a palabra.

    python3 v2/render_v2.py            -> v2/out/prueba_v2.mp4
"""
import json, math, os, subprocess, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mp
from matplotlib import font_manager
from matplotlib.collections import LineCollection
from PIL import Image, ImageDraw, ImageFont

V2 = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(V2); ROOT = os.path.dirname(os.path.dirname(VID))
sys.path.insert(0, os.path.join(ROOT, "herramientas"))
from personajes import Personaje, escenario, en_pixeles
from sonido import Mezcla

FONTS = os.path.join(ROOT, "marca", "fonts")
for f in os.listdir(FONTS): font_manager.fontManager.addfont(os.path.join(FONTS, f))
SERIF, MONO, HAND = "DM Serif Display", "IBM Plex Mono", "Caveat"
BG, PAPER, RED, DIM, MID, GOLD, BLUE, PURPLE, GREY = "#12261C", "#F3EBDD", "#E0493D", "#2f5243", "#7FA38F", "#E9C46A", "#8FC1E3", "#B8A3D9", "#4a5a52"
W, H, FPS = 1920, 1080, 30
CAP_FONT = ImageFont.truetype(os.path.join(FONTS, "IBMPlexMono-Medium.ttf"), 46)

P = dict(np.load(os.path.join(VID, "out", "paths.npz")))
R = json.load(open(os.path.join(VID, "out", "results.json")))
WORDS = json.load(open(os.path.join(V2, "palabras.json")))
for _k, _ws in WORDS.items():  # une "10" + ",000" y "dot" + "-com" que el transcriptor separa
    _m = []
    for _x in _ws:
        _x["w"] = {"harket": "park it", "Schiller's": "Shiller's", "Schiller": "Shiller"}.get(_x["w"], _x["w"])
        if _k == "s03_data" and _x["w"] == "use": _x["w"] = "used"
        if _m and _x["w"][:1] in ",-." and _x["w"][1:2].isdigit() or (_m and _x["w"][:1] in ",-" and len(_x["w"]) > 1):
            _m[-1] = {**_m[-1], "w": _m[-1]["w"] + _x["w"], "b": _x["b"]}
        else: _m.append(dict(_x))
    WORDS[_k] = _m
MONTHS = P["steady"].shape[1]; YRS = np.arange(MONTHS) / 12 + 1 / 12
FINAL = P["steady"][:, -1]
SAMPLE = np.random.default_rng(7).choice(len(FINAL), 420, replace=False)
NEAR = lambda v: int(np.abs(FINAL - v).argmin())

# ---------------------------------------------------------------- utilidades de animación
clamp = lambda x: min(max(x, 0.0), 1.0)
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def back(x):  # sobrepaso, para "pops"
    x = clamp(x); c1 = 1.9; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
lerp = lambda a, b, k: a + (b - a) * k


class Escena:
    def __init__(self, sid):
        self.sid = sid; self.w = WORDS[sid]
        self.dur = self.w[-1]["b"] + 0.7
        self.sfx = []; self.fx = []  # fx: (t, kind, strength)

    def t(self, palabra, n=0, fin=False):
        """Tiempo en que el narrador dice `palabra` (n-ésima aparición)."""
        k = 0
        for x in self.w:
            if x["w"].lower().strip(".,!?\"'").startswith(palabra.lower()):
                if k == n: return x["b"] if fin else x["a"]
                k += 1
        raise KeyError(f"{self.sid}: '{palabra}' #{n}")


def figura():
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=BG)
    return fig


def fondo(fig, t, deriva=1.0):
    """Papel de libreta verde que se desliza despacio (paralaje) + margen rojo."""
    ax = fig.add_axes((0, 0, 1, 1), zorder=-10); ax.axis("off"); ax.set_xlim(0, W); ax.set_ylim(0, H)
    off = (t * 18 * deriva) % 60
    for y in np.arange(-60, H + 60, 60):
        ax.axhline(y + off, color="#1a3327", lw=1.6)
    ax.axvline(150, color=RED, alpha=.18, lw=3)


# ---------------------------------------------------------------- DECORADOS por escena (v3)
def _capa(fig):
    ax = fig.add_axes((0, 0, 1, 1), zorder=-10); ax.axis("off"); ax.set_xlim(0, W); ax.set_ylim(0, H); return ax


def _grad(ax, stops, z=-10):
    ys = np.linspace(0, 1, 64)[:, None]
    cols = np.array([matplotlib.colors.to_rgb(c) for _, c in stops]); pos = [p for p, _ in stops]
    img = np.stack([np.interp(ys[:, 0], pos, cols[:, k]) for k in range(3)], -1)[:, None, :].repeat(2, 1)
    ax.imshow(img, extent=(0, W, 0, H), origin="lower", aspect="auto", interpolation="bilinear", zorder=z)


def _colinas(ax, base, amp, color, fase, escala=1.0, z=-9, seed=0):
    rng = np.random.default_rng(seed); k = rng.uniform(.002, .006, 3); ph = rng.uniform(0, 6, 3)
    xs = np.linspace(-50, W + 50, 160)
    ys = base + amp * escala * sum(np.sin(xs * kk / escala + p + fase) for kk, p in zip(k, ph)) / 3
    ax.fill_between(xs, 0, ys, color=color, zorder=z, lw=0)


def _ciudad(ax, base, color, t, escala=1.0, x0=0, seed=1, z=-8, luces="#f2d27a"):
    rng = np.random.default_rng(seed); x = x0 - 200
    while x < W + 200:
        w = rng.uniform(40, 110) * escala; h = rng.uniform(60, 260) * escala
        ax.add_patch(mp.Rectangle((x, base), w, h, fc=color, ec="none", zorder=z))
        for wy in np.arange(base + 14 * escala, base + h - 14 * escala, 22 * escala):
            for wx in np.arange(x + 8 * escala, x + w - 10 * escala, 18 * escala):
                if rng.random() < .28:
                    on = .5 + .5 * math.sin(t * 2 + wx * .13 + wy * .07) > .15
                    if on: ax.add_patch(mp.Rectangle((wx, wy), 7 * escala, 9 * escala, fc=luces, ec="none", alpha=.7, zorder=z + .1))
        x += w + rng.uniform(4, 22) * escala


def fondo_atardecer(fig, t, zo):
    """Escena 1: viaje de 40 años al atardecer. zo = apertura de cámara (0 cerca, 1 lejos)."""
    ax = _capa(fig)
    _grad(ax, [(0, "#3a1f2b"), (.35, "#5b3340"), (.55, "#24384a"), (1, "#0d1a26")])
    rng = np.random.default_rng(5); sx, sy = rng.uniform(0, W, 90), rng.uniform(H * .55, H, 90)
    ax.scatter(sx, sy, s=rng.uniform(2, 9, 90) * (.6 + .4 * np.sin(t * 3 + sx)), c="#fff6dc", alpha=.8, zorder=-9.5, lw=0)
    ax.add_patch(mp.Circle((W * .78, H * .42 + 40 * zo), 90, fc="#f3b26b", alpha=.55, zorder=-9.4))
    e = lerp(1.6, 1.0, zo)
    _ciudad(ax, 300 - 60 * zo, "#1b1a2c", t, escala=.7 * e, x0=-t * 6, seed=2, z=-9.2, luces="#e9c46a")
    _colinas(ax, 260 - 80 * zo, 120, "#1f2f2a", t * .15, e, z=-9, seed=3)
    _colinas(ax, 150 - 60 * zo, 90, "#162520", t * .3, e, z=-8.8, seed=4)
    ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#0b1611", alpha=.48, zorder=-8.5))  # velo para legibilidad


def fondo_oficina(fig, t, mprog):
    """Escena 2: oficina de noche. Reloj de pared que gira con los meses."""
    ax = _capa(fig)
    ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#2a2433", zorder=-10))
    for x in range(0, W, 240):  # paneles de madera
        ax.add_patch(mp.FancyBboxPatch((x + 20, 60), 200, 300, boxstyle="round,pad=0,rounding_size=8", fc="#3a2e2a", ec="#4a3a33", lw=3, zorder=-9.8))
    ax.add_patch(mp.Rectangle((0, 360), W, 14, fc="#5a463b", zorder=-9.7))
    # ventana con la ciudad
    wx, wy, ww, wh = 140, 470, 560, 420
    ax.add_patch(mp.Rectangle((wx, wy), ww, wh, fc="#0e1b2b", zorder=-9.6))
    clip = mp.Rectangle((wx, wy), ww, wh, transform=ax.transData)
    sub = fig.add_axes((wx / W, wy / H, ww / W, wh / H), zorder=-9.55); sub.axis("off"); sub.set_xlim(0, W); sub.set_ylim(0, H)
    _grad(sub, [(0, "#1d2f45"), (1, "#0a1220")])
    _ciudad(sub, 0, "#121c2c", t, escala=1.3, seed=7, z=-9)
    ax.add_patch(mp.Rectangle((wx - 14, wy - 14), ww + 28, wh + 28, fc="none", ec="#5a463b", lw=14, zorder=-9.4))
    ax.plot([wx + ww / 2] * 2, [wy, wy + wh], color="#5a463b", lw=8, zorder=-9.4); ax.plot([wx, wx + ww], [wy + wh / 2] * 2, color="#5a463b", lw=8, zorder=-9.4)
    # reloj de pared: el minutero da una vuelta por cada 40 meses
    cx, cy, r = 1640, 860, 95
    ax.add_patch(mp.Circle((cx, cy), r + 10, fc="#5a463b", zorder=-9.3)); ax.add_patch(mp.Circle((cx, cy), r, fc=PAPER, zorder=-9.2))
    for k in range(12):
        a = k * math.pi / 6; ax.plot([cx + .82 * r * math.sin(a), cx + .95 * r * math.sin(a)], [cy + .82 * r * math.cos(a), cy + .95 * r * math.cos(a)], color=BG, lw=4, zorder=-9.1)
    am = 2 * math.pi * 12 * mprog; ah = am / 12
    ax.plot([cx, cx + .8 * r * math.sin(am)], [cy, cy + .8 * r * math.cos(am)], color=RED, lw=5, zorder=-9, solid_capstyle="round")
    ax.plot([cx, cx + .5 * r * math.sin(ah)], [cy, cy + .5 * r * math.cos(ah)], color=BG, lw=8, zorder=-9, solid_capstyle="round")
    # cuadro con un dólar y escritorio
    ax.add_patch(mp.Rectangle((760, 660), 150, 180, fc="#1c3a2a", ec="#c9a24a", lw=10, zorder=-9.2))
    ax.text(835, 750, "$", fontsize=90, color="#c9a24a", fontfamily=SERIF, ha="center", va="center", zorder=-9.1)
    ax.add_patch(mp.Rectangle((0, 0), W, 226, fc="#5b3b28", zorder=-8.9)); ax.add_patch(mp.Rectangle((0, 214), W, 18, fc="#7a5236", zorder=-8.8))
    for x in range(-40, W, 300): ax.plot([x, x + 260], [120, 110], color="#6a4630", lw=3, zorder=-8.8)
    ax.add_patch(mp.Ellipse((960, 240), 900, 40, fc="#000", alpha=.18, zorder=-8.7))
    luz = ax.add_patch(mp.Polygon([(1640, H), (1100, 226), (1900, 226)], fc="#f3e2b0", alpha=.05, zorder=-8.6))


ERAS = [(1871, "#3b2f20", "#c9a76b"), (1920, "#2f2a22", "#b9a07a"), (1935, "#262626", "#a8a8a8"), (1960, "#22282a", "#9fb0ad"), (1985, "#14261c", "#7FA38F"), (2023, "#12261C", "#7FA38F")]


def fondo_era(fig, t, yr):
    """Escena 3: el fondo cambia de época mientras se dibuja la línea (sepia -> blanco y negro -> color)."""
    ax = _capa(fig)
    ys = [e[0] for e in ERAS]
    base = [np.interp(yr, ys, [matplotlib.colors.to_rgb(e[1])[k] for e in ERAS]) for k in range(3)]
    tinta = [np.interp(yr, ys, [matplotlib.colors.to_rgb(e[2])[k] for e in ERAS]) for k in range(3)]
    ax.add_patch(mp.Rectangle((0, 0), W, H, fc=base, zorder=-10))
    rng = np.random.default_rng(int(yr) // 10)  # columnas de "periódico" de la época
    vieja = clamp((1960 - yr) / 60)
    if vieja > 0:
        for col in range(5):
            x = 120 + col * 350
            for y in range(140, 980, 26):
                if rng.random() < .85: ax.add_patch(mp.Rectangle((x, y), rng.uniform(180, 300), 7, fc=tinta, alpha=.06 * vieja, zorder=-9.8))
        ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#000", alpha=0, zorder=-9.7))
    dec = f"{int(yr) // 10 * 10}s"
    ax.text(W * .5, H * .45, dec, fontsize=420, color=tinta, alpha=.07, fontfamily=SERIF, ha="center", va="center", zorder=-9.5)
    # grano de película
    gx, gy = rng.uniform(0, W, 160), rng.uniform(0, H, 160)
    ax.scatter(gx + (t * 997) % 37, gy, s=3, c=[tinta], alpha=.12 * vieja + .03, zorder=-9.4, lw=0)


def chart(fig, rect=(0.08, 0.2, 0.84, 0.62)):
    ax = fig.add_axes(rect, facecolor="none")
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    for s in ("left", "bottom"): ax.spines[s].set_color(DIM)
    ax.tick_params(colors=MID, labelsize=19)
    for lab in ax.get_xticklabels() + ax.get_yticklabels(): lab.set_fontfamily(MONO)
    ax.grid(color=DIM, alpha=.3)
    return ax


def money(v):
    return f"${v/1e6:.1f}M" if v >= 1e6 else f"${v/1e3:,.0f}K" if v >= 1e3 else f"${v:,.0f}"


def texto_pop(fig, x, y, s, t, t0, size=80, color=PAPER, font=SERIF, ha="center", dur=.35, rot=0, salida=None):
    if t < t0: return
    k = back((t - t0) / dur); a = 1.0
    if salida is not None and t > salida: a = clamp(1 - (t - salida) / .25)
    if a <= 0: return
    fig.text(x, y, s, color=color, fontsize=max(1, size * k), fontfamily=font, ha=ha, va="center", alpha=a, rotation=rot, zorder=80)


def bocadillo(st, x, y, s, t, t0, t1, size=30, color=PAPER, tinta=BG):
    if not (t0 <= t <= t1): return
    k = back((t - t0) / .25) if t < t0 + .25 else clamp((t1 - t) / .2)
    if k <= 0: return
    w = (len(s) * size * .62 + 40) * k; h = (size * 1.8) * k
    st.add_patch(mp.FancyBboxPatch((x - w / 2, y), w, h, boxstyle="round,pad=6,rounding_size=22", fc=color, ec=tinta, lw=3, zorder=90))
    st.add_patch(mp.Polygon([(x - 14 * k, y + 2), (x + 10 * k, y + 2), (x - 22 * k, y - 26 * k)], fc=color, ec=tinta, lw=3, zorder=89))
    st.add_patch(mp.Rectangle((x - 13 * k, y - 1), 22 * k, 6, fc=color, ec="none", zorder=91))
    st.text(x, y + h / 2, s, fontsize=size * k, color=tinta, fontfamily=MONO, ha="center", va="center", zorder=92, fontweight="bold")


def particulas(st, cx, cy, t, t0, n=40, color=GOLD, vel=600, dur=1.2, seed=0, simbolo=None):
    if not (t0 <= t <= t0 + dur): return
    rng = np.random.default_rng(seed); k = t - t0
    ang = rng.uniform(0, 2 * np.pi, n); sp = rng.uniform(.3, 1, n) * vel
    xs = cx + np.cos(ang) * sp * k; ys = cy + np.sin(ang) * sp * k - 500 * k * k
    a = clamp(1 - k / dur)
    if simbolo:
        for x, y in zip(xs, ys): st.text(x, y, simbolo, color=color, fontsize=26, alpha=a, ha="center", va="center", fontfamily=SERIF, zorder=85)
    else:
        st.scatter(xs, ys, s=rng.uniform(20, 120, n), c=color, alpha=a, zorder=85, linewidths=0)


def lapiz_circulo(st, cx, cy, rx, ry, t, t0, dur=.7, color=RED, margin=None, angulo0=2.4):
    if t < t0: return
    k = ease_io((t - t0) / dur); ang = np.linspace(0, 2 * np.pi * 1.05 * k, 90) + angulo0
    xs, ys = cx + rx * np.cos(ang), cy + ry * np.sin(ang)
    st.plot(xs, ys, color=color, lw=7, solid_capstyle="round", zorder=86)
    if margin and k < 1:
        margin.dibujar(st, xs[-1], ys[-1], t=t, accion="quieto", angulo=25, escala=.85)


# ---------------------------------------------------------------- reparto (nuevo para esta prueba)
MARGIN = Personaje("lapiz", RED, "feliz", piernas=False, tam=.62)
STEADY = Personaje("judia", GREEN := "#7FA38F", "feliz", semilla=1, tam=.8)
PANICKER = Personaje("judia", RED, "panico", ["sudor"], semilla=2, tam=.8)
LUCKY = Personaje("alto", GOLD, "chulo", ["chistera", "monoculo"], semilla=3, tam=.7)
YOUNG = Personaje("judia", GOLD, "feliz", ["gorra"], semilla=7, tam=1.15)
OLD = Personaje("judia", "#d9c27a", "chulo", ["gafas", "bigote"], semilla=7, tam=1.15)
CONTRATO = Personaje("papel", PAPER, "chulo", semilla=11, tam=1.0)
INFLACION = Personaje("bola", "#c96f5e", "enfadado", semilla=12, tam=.95)
SHILLER = Personaje("papel", PAPER, "feliz", ["gafas", "pajarita"], semilla=8, tam=1.0)
NUBE = lambda i: Personaje("nube", GREY, "enfadado", semilla=30 + i, tam=.6, brazos=False)
MONEDA = lambda i: Personaje("moneda", GOLD, "feliz", semilla=20 + i, tam=.42, brazos=False)


# ================================================================ ESCENA 1: el gancho
def s01(fig, t, E, fx):
    T_lose, T_half, T_dec, T_sim, T_lives = E.t("lose"), E.t("half"), E.t("decision"), E.t("simulated"), E.t("lives")
    zo = ease_io((t - T_sim + .1) / 1.1)
    fondo_atardecer(fig, t, zo)
    ax = chart(fig)
    ax.set_xlim(0, lerp(4.5, 40, zo)); ax.set_ylim(0, lerp(9000, 900_000, zo))
    ax.yaxis.set_major_formatter(lambda v, _: money(v)); ax.set_xlabel("years investing", color=MID, fontsize=20, fontfamily=MONO)
    hero = NEAR(np.percentile(FINAL, 70))
    head = int(clamp(t / (T_sim + 2.2)) ** 1.2 * MONTHS * (0.1 + .9 * zo))
    head = max(2, head if zo > 0 else int(clamp(t / T_sim) * 4.4 * 12))
    if zo > 0:
        up = max(2, int(lerp(54, MONTHS, ease((t - T_sim) / 2.4))))
        segs = [np.column_stack([YRS[:up], P["steady"][i, :up]]) for i in SAMPLE]
        ax.add_collection(LineCollection(segs, colors=MID, alpha=.18 * zo, linewidths=1.1))
        head = up
    lo, hi = NEAR(R["steady"]["p10"]), NEAR(R["steady"]["p90"])
    st = escenario(fig)
    if zo <= 0:
        ax.plot(YRS[:head], P["steady"][hero, :head], color=GOLD, lw=5)
        x, y = en_pixeles(ax, fig, YRS[head - 1], P["steady"][hero, head - 1]); STEADY.dibujar(st, x, y + 3, t=t, accion="andar")
        # cada mes cae una moneda sobre el personaje
        for m in range(int(t * 2.2)):
            k = t * 2.2 - m
            if k < .45:
                MONEDA(m).dibujar(st, x, y + 230 - 200 * (k / .45) ** 2, t=t, accion="quieto", angulo=k * 400)
    else:
        for idx, c, P_ in ((hi, GOLD, STEADY), (lo, RED, PANICKER)):
            ax.plot(YRS[:head], P["steady"][idx, :head], color=c, lw=4.5)
            x, y = en_pixeles(ax, fig, YRS[head - 1], P["steady"][idx, head - 1]); P_.dibujar(st, x, y + 3, t=t, accion="andar")
    texto_pop(fig, .74, .78, "$100 / month", t, E.t("$100"), size=64, color=GOLD, salida=T_lose - .2)
    texto_pop(fig, .74, .68, "× 40 years", t, E.t("40"), size=52, salida=T_lose - .2)
    texto_pop(fig, .42, .58, "ALMOST HALF", t, T_half, size=120, color=RED, salida=T_dec - .25, rot=-4)
    texto_pop(fig, .42, .44, "of your retirement", t, T_half + .3, size=44, color=PAPER, font=MONO, salida=T_dec - .25)
    if T_dec - .2 <= t < T_sim - .1:  # cartel con la bifurcación: aguantar o vender
        k = back((t - T_dec + .2) / .35)
        st.add_patch(mp.Rectangle((1400 - 6, 380), 12, 300 * k, fc="#8B5E3C", zorder=70))
        for dy, lab, c, sg in ((0, "HOLD →", GREEN, 1), (-90, "← SELL", RED, -1)):
            st.add_patch(mp.FancyBboxPatch((1400 - 140 + sg * 40, 600 + dy * k), 280, 70 * k, boxstyle="round,pad=0,rounding_size=10", fc=c, ec=BG, lw=3, zorder=71))
            st.text(1400 + sg * 40, 635 + dy * k, lab, fontsize=34 * k, color=BG, ha="center", va="center", fontfamily=MONO, fontweight="bold", zorder=72)
        lapiz_circulo(st, 1400, 600, 240, 150, t, T_dec + .3, margin=MARGIN)
    if zo > 0:
        particulas(st, 960, 540, t, T_sim + .4, n=70, color=GOLD, vel=900, seed=4, simbolo="$")
        texto_pop(fig, .5, .9, "10,000 simulated lives", t, E.t("10,000"), size=58, color=PAPER)
        if t > T_sim + 2.4:
            x, y = en_pixeles(ax, fig, 40, P["steady"][hi, -1]); st.text(x + 60, y, money(R["steady"]["p90"]), color=GOLD, fontsize=46 * back((t - T_sim - 2.4) / .3), fontfamily=MONO, va="center")
            x, y = en_pixeles(ax, fig, 40, P["steady"][lo, -1]); st.text(x + 60, y + 60, money(R["steady"]["p10"]), color=RED, fontsize=46 * back((t - T_sim - 2.6) / .3), fontfamily=MONO, va="center")


def s01_sfx(E):
    E.sfx += [("coin", E.t("$100"), .6), ("pop", E.t("40"), .7), ("thud", E.t("half"), 1), ("boing", E.t("decision") - .1, .6),
              ("scribble", E.t("decision") + .3, .8), ("whoosh", E.t("simulated") - .1, 1), ("ding", E.t("simulated") + .4, .5)]
    E.fx += [(E.t("half"), "shake", 14), (E.t("simulated"), "punch", .06)]


# ================================================================ ESCENA 2: el trato
def s02(fig, t, E, fx):
    T_deal, T_hund, T_age, T_mkt, T_40 = E.t("deal"), E.t("$100"), E.t("25"), E.t("market"), E.t("40")
    fondo_oficina(fig, t, ease_io((t - T_hund) / max(.5, (T_40 + .8 - T_hund))) if t >= T_hund else 0)
    st = escenario(fig)
    T_48, T_today, T_inf, T_out, T_fees, T_tax, T_just = E.t("$48"), E.t("today"), E.t("inflation"), E.t("out"), E.t("fees"), E.t("taxes"), E.t("just")
    # el contrato entra y "firma"
    if t < T_hund + .3:
        k = ease((t - T_deal + .3) / .5)
        CONTRATO.dibujar(st, lerp(-200, 520, k), 330, escala=1.4, t=t, accion="saludar" if t > T_deal + .3 else "andar")
        bocadillo(st, 520, 600, "Here's the deal.", t, T_deal, T_hund + .2, size=30)
    # bote de inversión
    jar_x, jar_y, jw, jh = 960, 230, 300, 360
    a_jar = ease((t - T_hund + .2) / .4)
    if a_jar > 0:
        st.add_patch(mp.FancyBboxPatch((jar_x - jw / 2, jar_y), jw, jh * a_jar, boxstyle="round,pad=0,rounding_size=40", fc="#1f3b2d", ec=PAPER, lw=5, alpha=.95, zorder=60))
        # contador de meses
        mprog = ease_io((t - T_hund) / max(.5, (T_40 + .8 - T_hund)))
        meses = int(1 + 479 * mprog) if t >= T_hund else 0
        fill = jh * .9 * mprog ** 1.6
        st.add_patch(mp.FancyBboxPatch((jar_x - jw / 2 + 12, jar_y + 12), jw - 24, max(1, fill), boxstyle="round,pad=0,rounding_size=30", fc=GOLD, ec="none", alpha=.85, zorder=61))
        if t > T_mkt - .1:
            k = back((t - T_mkt + .1) / .3)
            st.add_patch(mp.FancyBboxPatch((jar_x - 110 * k, jar_y + jh * .55), 220 * k, 64 * k, boxstyle="round,pad=0,rounding_size=8", fc=PAPER, ec=BG, lw=2, zorder=63))
            st.text(jar_x, jar_y + jh * .55 + 32 * k, "US STOCKS", fontsize=26 * k, color=BG, ha="center", va="center", fontfamily=MONO, fontweight="bold", zorder=64)
        if meses:
            fig.text(.5, .93, f"month {meses:>3}", color=PAPER, fontsize=54, fontfamily=MONO, ha="center", va="center")
            fig.text(.5, .875, f"put in: ${meses * 100:,}", color=GOLD, fontsize=36, fontfamily=MONO, ha="center", va="center")
        # monedas saltando del joven al bote
        if T_hund <= t < T_40 + .8:
            rate = 2 + 10 * mprog
            ph = (t * rate) % 1
            x0, y0, x1, y1 = 600, 420, jar_x, jar_y + jh + 30
            MONEDA(int(t * rate)).dibujar(st, lerp(x0, x1, ph), lerp(y0, y1, ph) + 260 * math.sin(math.pi * ph), t=t, accion="quieto", angulo=ph * 360)
    # el inversor: joven -> mayor
    if t > T_hund - .3:
        viejo = t > T_40 + .8
        (OLD if viejo else YOUNG).dibujar(st, 560, 230, t=t, accion="celebrar" if T_48 < t < T_48 + 1.2 else "respirar")
        tag = "AGE 65" if viejo else ("AGE 25" if t > T_age else "")
        if tag:
            st.add_patch(mp.FancyBboxPatch((480, 140), 160, 50, boxstyle="round,pad=0,rounding_size=10", fc=BG, ec=GOLD, lw=2, zorder=70))
            st.text(560, 165, tag, fontsize=24, color=GOLD, ha="center", va="center", fontfamily=MONO, zorder=71)
    # sello $48,000
    if t > T_48:
        k = back((t - T_48) / .25); s = 1 + 1.5 * clamp(1 - (t - T_48) / .15)
        st.text(1450, 560, "$48,000", fontsize=110 * k / s * 1.0, color=GOLD, fontfamily=SERIF, ha="center", va="center", rotation=-8, zorder=80,
                bbox=dict(boxstyle="round,pad=.25", fc="none", ec=GOLD, lw=5 * k))
        st.text(1450, 430, "of their own money", fontsize=30, color=PAPER, fontfamily=MONO, ha="center", va="center", zorder=80, alpha=ease((t - T_48 - .3) / .3))
    # la inflación (globo gruñón) y el lápiz que la pincha
    if T_today - .2 < t < T_out + .5:
        k = ease((t - T_today + .2) / .6)
        INFLACION.dibujar(st, 1760, lerp(-120, 800, k) + 10 * math.sin(t * 4), t=t, accion="temblar" if t > T_inf else "respirar")
        bocadillo(st, 1760, 940, "inflation", t, T_inf - .2, T_out, size=26, color=RED, tinta=PAPER)
        if t > T_out - .6:
            MARGIN.dibujar(st, lerp(1990, 1810, ease((t - T_out + .6) / .5)), 860, t=t, accion="quieto", angulo=-60)
    if t >= T_out + .5: particulas(st, 1760, 830, t, T_out + .5, n=30, color="#c96f5e", vel=500, seed=8)
    # notas adhesivas FEES / TAXES tachadas
    for i, (lab, T0) in enumerate((("FEES", T_fees), ("TAXES", T_tax))):
        if t > T0 - .15:
            k = back((t - T0 + .15) / .3); x = 1300 + i * 260; y = 160
            st.add_patch(mp.Rectangle((x - 110 * k, y), 220 * k, 140 * k, fc="#f7e08a", ec="none", zorder=75, angle=(-4 if i == 0 else 5)))
            st.text(x, y + 70 * k, lab, fontsize=40 * k, color=BG, ha="center", va="center", fontfamily=MONO, fontweight="bold", zorder=76)
            kk = ease((t - T0 - .2) / .3)
            if kk > 0: st.plot([x - 95, x - 95 + 190 * kk], [y + 30, y + 30 + 80 * kk], color=RED, lw=9, zorder=77, solid_capstyle="round")
    texto_pop(fig, .5, .63, "just the market", t, T_just, size=70, color=PAPER, font=HAND)
    texto_pop(fig, .5, .72, "40 YEARS", t, T_40, size=130, color=GOLD, salida=T_48 - .15, rot=3)


def s02_sfx(E):
    E.sfx += [("whoosh", E.t("deal") - .3, .7), ("pop", E.t("$100"), .7), ("ding", E.t("market"), .4), ("swoosh_up", E.t("40"), .7),
              ("thud", E.t("$48"), 1), ("cash", E.t("$48") + .05, .8), ("pop", E.t("out"), 1), ("scribble", E.t("fees") + .2, .8), ("scribble", E.t("taxes") + .2, .8)]
    for k in range(18): E.sfx.append(("tick", E.t("$100") + k * (E.t("40") + .8 - E.t("$100")) / 18, .5))
    E.fx += [(E.t("$48"), "shake", 16), (E.t("out"), "punch", .05)]


# ================================================================ ESCENA 3: 152 años de datos
def _hist():
    import pandas as pd
    df = pd.read_csv(os.path.join(VID, "data", "sp500_shiller.csv"), parse_dates=["Date"])
    df = df[(df["Consumer Price Index"] > 0) & (df["Date"] <= "2023-06-01")].reset_index(drop=True)
    p, d, c = df["SP500"].values, df["Dividend"].values, df["Consumer Price Index"].values
    g = (p[1:] + d[1:] / 12) / p[:-1] * c[:-1] / c[1:]
    return df["Date"].dt.year.values + (df["Date"].dt.month.values - 1) / 12, np.concatenate([[1.0], np.cumprod(g)])
HY, HI = _hist()
CRASHES = [(1929.7, "1929", "depression"), (1973.0, "the 70s", "70s"), (2000.2, "dot-com", "dot"), (2008.7, "2008", "2008")]


def s03(fig, t, E, fx):
    T_made, T_sh, T_1871, T_pr, T_div, T_inf, T_every, T_152 = E.t("made"), E.t("shiller"), E.t("1871"), E.t("prices"), E.t("dividends"), E.t("inflation"), E.t("every"), E.t("152")
    tc = {key: E.t(key) for _, _, key in CRASHES}
    # año del cabezal de dibujo en función del tiempo, anclado a lo que dice la voz
    keys = [(T_every, 1871.2), (tc["depression"], 1931.0), (tc["70s"], 1974.0), (tc["dot"], 2001.0), (tc["2008"], 2009.0), (tc["2008"] + 1.0, 2023.4)]
    yr = np.interp(t, [k[0] for k in keys], [k[1] for k in keys])
    fondo_era(fig, t, yr)
    ax = chart(fig, (0.08, 0.2, 0.84, 0.6))
    from matplotlib.ticker import LogLocator; ax.set_yscale("log"); ax.yaxis.set_major_locator(LogLocator(base=10, subs=(1, 3))); ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}×" if v >= 1 else f"{v:.1f}×")
    final = ease_io((t - tc["2008"] - 1.0) / 1.2)
    win = lerp(34, 153, final)
    x1 = max(1871 + win, min(2024, yr + 6)); x0 = x1 - win
    x0, x1 = lerp(x0, 1871, final), lerp(x1, 2024, final)
    ax.set_xlim(x0, x1)
    vis = HI[(HY >= x0) & (HY <= max(x0 + 1, yr))]
    lo_, hi_ = (vis.min(), vis.max()) if len(vis) else (1, 2)
    ax.set_ylim(lerp(lo_ * .55, HI.min() * .7, final), lerp(hi_ * 3.5, HI.max() * 4, final))
    m = HY <= yr
    if t >= T_every - .1: ax.plot(HY[m], HI[m], color=GOLD, lw=4)
    st = escenario(fig)
    if t >= T_every and yr < 2023:
        x, y = en_pixeles(ax, fig, yr, HI[m][-1] if m.any() else 1); MARGIN.dibujar(st, x, y, t=t, accion="quieto", angulo=20, escala=.8)
    for i, (cy, lab, key) in enumerate(CRASHES):
        if t >= tc[key] - .15:
            k = np.abs(HY - cy).argmin(); x, y = en_pixeles(ax, fig, HY[k], HI[k])
            if not (x0 + 1 <= cy <= x1 - 1): continue
            a = ease((t - tc[key] + .15) / .3); yc = min(y + 120, 760)
            NUBE(i).dibujar(st, x, yc, t=t, accion="temblar", alpha=a)
            st.text(x, yc + 120, lab, color=RED, fontsize=40, fontfamily=HAND, ha="center", alpha=a, zorder=80)
            if t - tc[key] < .25: st.plot([x - 10, x + 15, x - 5, x + 20], [y + 100, y + 40, y + 30, y - 40], color=GOLD, lw=6, zorder=82)
    # introducción: el "papel" de Shiller y sus tres columnas
    a_in = clamp(1 - (t - T_every - .6) / .4)
    if a_in > 0:
        k = ease((t - T_made + .2) / .5)
        SHILLER.dibujar(st, lerp(2100, 1500, k), 280, escala=1.5, t=t, accion="saludar" if t > T_sh else "andar", alpha=a_in, mira=-1)
        texto_pop(fig, .3, .72, "made-up?", t, T_made, size=74, color=RED, font=HAND, salida=T_sh - .1, rot=6)
        if t > T_made + .4 and t < T_sh: st.plot([300, 860], [740, 800], color=RED, lw=10, zorder=81)
        texto_pop(fig, .34, .7, "Robert Shiller · Yale", t, T_sh, size=52, color=PAPER, salida=T_every + .6)
        texto_pop(fig, .34, .61, "monthly since 1871", t, T_1871, size=40, color=GOLD, font=MONO, salida=T_every + .6)
        for j, (lab, T0) in enumerate((("prices", T_pr), ("dividends", T_div), ("inflation", T_inf))):
            texto_pop(fig, .16 + j * .17, .48, lab, t, T0, size=36, color=[GOLD, MID, RED][j], font=MONO, salida=T_every + .6)
    texto_pop(fig, .3, .9, "152 years of real data", t, T_152, size=56, color=PAPER)


def s03_sfx(E):
    E.sfx += [("boing", E.t("made"), .5), ("scribble", E.t("made") + .4, .6), ("pop", E.t("shiller"), .7), ("pop", E.t("prices"), .5),
              ("pop", E.t("dividends"), .5), ("pop", E.t("inflation"), .5), ("swoosh_up", E.t("every"), .6)]
    for _, _, key in CRASHES:
        E.sfx.append(("thunder", E.t(key) - .05, .9)); E.fx += [(E.t(key), "shake", 12), (E.t(key), "flash", .35)]
    E.fx.append((E.t("2008") + 1.0, "punch", .05))


ESCENAS = [("s01_hook", s01, s01_sfx), ("s02_deal", s02, s02_sfx), ("s03_data", s03, s03_sfx)]


# ---------------------------------------------------------------- post: cámara global, sacudidas, destellos, subtítulos
def post(img, t, E):
    shake = sum(s * clamp(1 - (t - t0) / .45) for t0, k, s in E.fx if k == "shake" and t0 <= t < t0 + .45)
    punch = sum(s * math.sin(math.pi * clamp((t - t0) / .4)) for t0, k, s in E.fx if k == "punch" and t0 <= t < t0 + .4)
    flash = max([s * clamp(1 - (t - t0) / .25) for t0, k, s in E.fx if k == "flash" and t0 <= t < t0 + .25] + [0])
    entrada = .08 * (1 - ease(t / .35))  # zoom de entrada de cada escena (transición)
    z = 1 + punch + entrada
    if z > 1.001:
        w2, h2 = int(W / z), int(H / z); img = img.crop(((W - w2) // 2, (H - h2) // 2, (W + w2) // 2, (H + h2) // 2)).resize((W, H), Image.BILINEAR)
    if shake > .5:
        dx, dy = int(shake * math.sin(t * 91)), int(shake * math.cos(t * 77))
        img = Image.fromarray(np.roll(np.roll(np.asarray(img), dy, 0), dx, 1))
    if flash > 0:
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 246, 220)), flash)
    # subtítulos palabra a palabra
    d = ImageDraw.Draw(img); ws = E.w
    i = max(0, max([k for k, x in enumerate(ws) if x["a"] <= t] + [0]))
    g0 = (i // 6) * 6; grupo = ws[g0:g0 + 6]
    if grupo and t <= grupo[-1]["b"] + .4:
        palabras = [x["w"] for x in grupo]; esp = d.textlength(" ", font=CAP_FONT)
        anchos = [d.textlength(p, font=CAP_FONT) for p in palabras]; total = sum(anchos) + esp * (len(palabras) - 1)
        x = (W - total) / 2; y = H - 118
        d.rounded_rectangle((x - 26, y - 14, x + total + 26, y + 66), 18, fill=(9, 20, 14))
        for p, a, xw in zip(palabras, anchos, grupo):
            activa = xw["a"] <= t <= xw["b"] + .05
            d.text((x, y), p, font=CAP_FONT, fill=(233, 196, 106) if activa else (243, 235, 221))
            x += a + esp
    return img


def render():
    os.makedirs(os.path.join(V2, "out"), exist_ok=True)
    partes = []; total = 0.0; mx_items = []
    for sid, fn, sfx in ESCENAS:
        E = Escena(sid); sfx(E)
        out = os.path.join(V2, "out", "v3_" + sid + ".mp4"); partes.append(out)
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        fig = figura()
        for f in range(int(E.dur * FPS)):
            t = f / FPS; fig.clf(); fig.set_facecolor(BG)
            fn(fig, t, E, None)
            fig.canvas.draw()
            img = Image.frombuffer("RGBA", (W, H), fig.canvas.buffer_rgba()).convert("RGB")
            ff.stdin.write(post(img, t, E).tobytes())
        plt.close(fig); ff.stdin.close(); ff.wait()
        mx_items.append((sid, total, E)); total += E.dur
        print("escena", sid, round(E.dur, 1), "s", flush=True)
    mx = Mezcla(total + .2)
    for sid, t0, E in mx_items:
        mx.voz(os.path.join(VID, "audio", sid + ".wav"), t0)
        for name, ts, vol in E.sfx: mx.efecto(name, t0 + ts, vol, seed=int(ts * 10))
        mx.efecto("whoosh", max(0, t0 - .15), .5)
    mx.musica("pulso", vol=.16); wav = os.path.join(V2, "out", "mezcla_v3.wav"); mx.guardar(wav)
    lst = os.path.join(V2, "out", "lista_v3.txt")
    open(lst, "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in partes))
    final = os.path.join(V2, "out", "prueba_v3.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", final], check=True)
    print("listo:", final)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for sid, fn, sfx in ESCENAS:
            E = Escena(sid); sfx(E)
            for frac in (.15, .4, .65, .9):
                t = E.dur * frac; fig = figura(); fn(fig, t, E, None); fig.canvas.draw()
                img = post(Image.frombuffer("RGBA", (W, H), fig.canvas.buffer_rgba()).convert("RGB"), t, E)
                img.resize((640, 360)).save(os.path.join(V2, "out", f"v3_{sid}_{int(frac*100)}.png")); plt.close(fig)
        print("stills ok")
    else:
        render()
