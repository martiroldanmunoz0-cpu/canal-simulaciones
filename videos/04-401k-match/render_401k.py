"""Vídeo 04 · 401k Match. Escenas, decorados y personajes nuevos para este guion.

    python3 render_401k.py palabras        -> palabras.json (Whisper, marcas de tiempo por palabra)
    python3 render_401k.py stills [ids]    -> out/*.png
    python3 render_401k.py                 -> out/401k_match.mp4   (REHACER=id1,id2 para volver a montar escenas)
"""
import json, math, os, subprocess, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mp
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "herramientas")); sys.path.insert(0, os.path.join(ROOT, "videos", "01-invest-100-a-month", "v2"))
from personajes import Personaje, escenario
from interacciones import globo, simbolo, mareo, mirar, apreton, entra, camara, contagio
from sonido import Mezcla
import render_v3 as B
from render_v3 import (W, H, FPS, BG, PAPER, RED, DIM, MID, GOLD, BLUE, PURPLE, GREY, SERIF, MONO, HAND, clamp, ease, ease_io, back, lerp,
                       figura, texto_pop, particulas, lapiz_circulo, _capa, _grad, _ciudad, MARGIN, post, chart)
GREEN = "#7BC47F"; TEAL = "#4fb3a9"; NAVY = "#0f1a2b"; ORANGE = "#e0a458"
S = {s["id"]: s for s in json.load(open(os.path.join(HERE, "script.json")))["scenes"]}
R = json.load(open(os.path.join(HERE, "out", "results.json")))
P = json.load(open(os.path.join(HERE, "out", "paths.json")))


def palabras():
    from faster_whisper import WhisperModel
    m = WhisperModel("small.en", device="cpu", compute_type="int8"); out = {}
    for sid in S:
        segs, _ = m.transcribe(__import__("librosa").load(os.path.join(HERE, "audio", sid + ".wav"), sr=16000)[0], beam_size=1, word_timestamps=True, language="en")
        out[sid] = [{"w": w.word.strip(), "a": round(float(w.start), 2), "b": round(float(w.end), 2)} for g in segs for w in g.words]
        print(sid, " ".join(x["w"] for x in out[sid]), flush=True)
    json.dump(out, open(os.path.join(HERE, "palabras.json"), "w"), indent=0)


class Escena(B.Escena):
    def __init__(self, sid):
        ws, m = json.load(open(os.path.join(HERE, "palabras.json")))[sid], []
        for x in ws:
            x = dict(x)
            if m and (x["w"][:1] in ",-%" and len(x["w"]) >= 1 or x["w"][:1] == "." and x["w"][1:2].isdigit()):
                m[-1] = {**m[-1], "w": m[-1]["w"] + x["w"], "b": x["b"]}
            else: m.append(x)
        self.sid = sid; self.w = m; self.dur = m[-1]["b"] + 0.7; self.sfx = []; self.fx = []

    def t(self, palabra, n=0, fin=False):
        """Como B.Escena.t pero admite frases de varias palabras ("one thousand")."""
        ps = palabra.lower().split(); lim = lambda w: w.lower().strip(".,!?\"'")
        k = 0
        for i in range(len(self.w) - len(ps) + 1):
            if all(lim(self.w[i + j]["w"]).startswith(q) if j == len(ps) - 1 else lim(self.w[i + j]["w"]) == q for j, q in enumerate(ps)):
                if k == n: return self.w[i + len(ps) - 1]["b"] if fin else self.w[i]["a"]
                k += 1
        raise KeyError(f"{self.sid}: '{palabra}' #{n}")

    def T(self, *alts, n=0, defecto=None):
        for a in alts:
            try: return self.t(a, n)
            except KeyError: pass
        if defecto is not None: return defecto
        raise KeyError(f"{self.sid}: {alts}")


# ---------------------------------------------------------------- reparto de ESTE vídeo
WORKER = Personaje("judia", ORANGE, "feliz", ["corbata"], semilla=411, tam=1.0)        # tú, primer empleo
BOSS = Personaje("caja", "#5b6fa8", "chulo", ["bigote", "pajarita"], semilla=412, tam=1.25)  # la empresa
COIN = Personaje("moneda", GOLD, "feliz", semilla=413, tam=.7)                           # el "match"
PICKER = Personaje("triangulo", PURPLE, "chulo", ["monoculo", "chistera"], semilla=414, tam=1.0)  # el gurú de bolsa
LAWYER = Personaje("papel", PAPER, "neutral", ["gafas"], semilla=415, tam=1.1)           # el plan (letra pequeña)
LATE = Personaje("judia", "#c98bb9", "dormido", ["zzz"], semilla=416, tam=1.0)           # el que empieza a los 32


def suelo(ax, y=200, color="#2a3a33"):
    ax.add_patch(mp.Rectangle((0, 0), W, y, fc=color, zorder=-8))


def oficina(ax, t, seed=0):
    _grad(ax, [(0, "#18302a"), (1, "#24403a")])
    for i in range(6):  # ventanas
        x = 120 + i * 300
        ax.add_patch(mp.FancyBboxPatch((x, 560), 200, 300, boxstyle="round,pad=0,rounding_size=8", fc="#2f5a55", ec="#3c6b63", lw=4, zorder=-9))
        ax.add_patch(mp.Rectangle((x + 98, 560), 4, 300, fc="#3c6b63", zorder=-8.9))
    suelo(ax, 200)


def monedas(st, x, y, n, t, color=GOLD, r=22, z=50, alpha=1.0, seed=0):
    """Montón de monedas (n monedas apiladas en columnas de 8)."""
    for i in range(int(n)):
        c, f = divmod(i, 8)
        st.add_patch(mp.Ellipse((x + c * (2 * r + 6), y + f * r * .55), 2 * r, r * .9, fc=color, ec=BG, lw=2, zorder=z + f * .01, alpha=alpha))


def moneda(st, x, y, txt, r=34, color=GOLD, z=70, alpha=1.0, size=None):
    st.add_patch(mp.Circle((x, y), r, fc=color, ec=BG, lw=3, zorder=z, alpha=alpha))
    st.add_patch(mp.Circle((x, y), r * .78, fc="none", ec=BG, lw=1.5, zorder=z, alpha=.4 * alpha))
    st.text(x, y, txt, fontsize=size or r * .62, color=BG, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=z + .1, alpha=alpha)


def tarjeta(st, x, y, w, h, lineas, t, t0, size=30, fc=PAPER, tinta=BG, z=80, titulo=None, t1=None):
    if t < t0 or (t1 is not None and t > t1 + .25): return
    a = clamp((t - t0) / .25) * (clamp((t1 + .25 - t) / .25) if t1 else 1); k = back((t - t0) / .35)
    st.add_patch(mp.FancyBboxPatch((x - w * k / 2, y - h * k / 2), w * k, h * k, boxstyle="round,pad=0,rounding_size=18", fc=fc, ec=tinta, lw=4, zorder=z, alpha=a))
    yy = y + h * k / 2 - 50 * k
    if titulo:
        st.text(x, yy, titulo, fontsize=size * 1.1 * k, color=RED, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=z + 1, alpha=a); yy -= size * 2 * k
    for ln in lineas:
        st.text(x, yy, ln, fontsize=size * k, color=tinta, fontfamily=MONO, ha="center", va="center", zorder=z + 1, alpha=a); yy -= size * 1.75 * k


def barra(st, x, y0, w, h, color, label, valor, t, t0, dur=.8, z=40, size=34, label_size=26, alpha=1.0):
    if t < t0: return y0
    k = ease_io((t - t0) / dur); hh = h * k
    st.add_patch(mp.FancyBboxPatch((x - w / 2, y0), w, max(hh, 1), boxstyle="round,pad=0,rounding_size=12", fc=color, ec=PAPER, lw=3, zorder=z, alpha=alpha))
    st.text(x, y0 - 40, label, fontsize=label_size, color=PAPER, fontfamily=MONO, ha="center", va="center", zorder=z + 1, fontweight="bold")
    if valor: st.text(x, y0 + hh + 40, valor, fontsize=size, color=color, fontfamily=MONO, ha="center", va="center", zorder=z + 1, fontweight="bold", alpha=clamp(k * 2 - 1))
    return y0 + hh


def check(st, x, y, t, t0, s=1.0, color=GREEN):
    if t < t0: return
    k = ease((t - t0) / .3)
    pts = np.array([(-30, 0), (-8, -24), (36, 30)]) * s
    n = 2 if k > .5 else 1
    xs = [pts[0, 0], pts[1, 0]] + ([lerp(pts[1, 0], pts[2, 0], (k - .5) * 2)] if k > .5 else [])
    ys = [pts[0, 1], lerp(pts[0, 1], pts[1, 1], min(1, k * 2))] + ([lerp(pts[1, 1], pts[2, 1], (k - .5) * 2)] if k > .5 else [])
    if k <= .5: xs[1] = lerp(pts[0, 0], pts[1, 0], k * 2)
    st.plot(np.array(xs) + x, np.array(ys) + y, color=color, lw=10, solid_capstyle="round", zorder=95)


# ================================================================ 1. el gancho
def m01(fig, t, E, fx):
    T_job, T_3, T_resp, T_free, T_pay, T_test, T_small = (E.T("job"), E.T("three", "3%", "3"), E.T("responsible"), E.T("free"), E.T("paycheck"),
                                                         E.T("tested"), E.T("small"))
    ax = _capa(fig); oficina(ax, t)
    st = escenario(fig)
    xw, acc = entra(t, 0, -150, 640, dur=1.2)
    m = WORKER.dibujar(st, xw, 200, t=t, accion="celebrar" if T_resp < t < T_free else acc, escala=1.5, mira=1,
                       brazos=(-30, 40) if t > T_3 else None)
    if t > T_job - .2:  # la carta de bienvenida
        tarjeta(st, 1250, 640, 640, 380, ["401(k): ENROLLED", "Contribution:"], t, T_job - .2, size=30, titulo="WELCOME!", t1=T_test - .3)
        if T_3 < t < T_test:
            texto_pop(fig, 1250 / W, 560 / H, "3%", t, T_3, size=110, color=RED, font=MONO, salida=T_test - .3)
    if T_free < t < T_test:  # la empresa deja caer monedas; la mitad se cuela por un agujero
        BOSS.dibujar(st, 1500, 200, t=t, accion="señalar", escala=1.1, mira=-1)
        st.add_patch(mp.Ellipse((1060, 205), 230, 40, fc="#050a08", zorder=30))
        for i in range(14):
            ph = ((t - T_free) * 1.3 + i / 14) % 1
            x = 1350 - ph * 300; y = 520 - 330 * ph ** 1.6
            caen = i % 2 == 1
            if caen and ph > .85: y = 200 - (ph - .85) * 900; x = 1060
            elif not caen: x = 1350 - ph * 520; y = max(230, y)
            if caen and ph > .85: alpha = clamp(1 - (ph - .85) * 6)
            else: alpha = 1
            moneda(st, x, y, "$", r=20, alpha=alpha)
        texto_pop(fig, .5, .9, "FREE MONEY, LEFT ON THE TABLE", t, T_free, size=66, color=GOLD, salida=T_test - .3, rot=-2)
    if t > T_test:  # 1.314 líneas: cada carrera de la historia
        rng = np.random.default_rng(4)
        k = clamp((t - T_test) / 2.2); n = int(1314 * k)
        xs = np.linspace(0, 1, 43)
        for i in range(0, n, 12):
            g = P[str(1871 + i // 12)]["gap"] if str(1871 + i // 12) in P else None
            if g is None: continue
            st.plot(260 + xs * 1400, 230 + np.array(g) / 450_000 * 620, color=GOLD if g[-1] > 100_000 else RED, lw=1.6, alpha=.35, zorder=20)
        texto_pop(fig, .5, .9, f"{n:,} CAREERS", t, T_test, size=86, color=PAPER, font=MONO)
        if t > T_small: texto_pop(fig, .5, .14, "THE ANSWER IS NOT SMALL", t, T_small, size=70, color=RED, rot=-2)
    MARGIN.dibujar(st, 1780, 820 + 10 * math.sin(t * 3), t=t, accion="señalar" if t > T_3 else "respirar", mira=-1)


def m01_sfx(E):
    E.sfx += [("pop", E.T("job"), .6), ("thud", E.T("three", "3%", "3"), .9), ("ding", E.T("responsible"), .5), ("coin", E.T("free"), .7),
              ("sad_trombone", E.T("paycheck") - .2, .45), ("whoosh", E.T("tested"), .7), ("thunder", E.T("small"), .5)]
    for i in range(6): E.sfx.append(("coin", E.T("free") + .5 + i * .38, .35))
    E.fx += [(E.T("three", "3%", "3"), "punch", .04), (E.T("small"), "shake", 10)]


# ================================================================ 2. cómo funciona un match
def m02(fig, t, E, fx):
    T_works, T_fifty, T_six, T_sal, T_3000, T_1500, T_put3, T_750, T_gone, T_roll = (
        E.T("works"), E.T("fifty", "50"), E.T("six", "6%", "6"), E.T("salary"), E.T("three thousand", "$3,000", "3,000", "three"),
        E.T("fifteen", "$1,500", "1,500"), E.T("three", "3%", "3", n=0 if "three" not in [x["w"].lower() for x in E.w] else 1),
        E.T("seven", "$750", "750"), E.T("gone"), E.T("roll"))
    ax = _capa(fig); oficina(ax, t)
    st = escenario(fig)
    xb, xw = 1560, 360
    # apretón de manos: el trato
    aa, ab = apreton(xw, xb, 380, t, T_works + .2, dur=1.2)
    WORKER.dibujar(st, xw, 200, t=t, accion="celebrar" if T_1500 < t < T_put3 else "respirar", escala=1.4, mira=1, alcanza=aa)
    mb = BOSS.dibujar(st, xb, 200, t=t, accion="respirar", escala=1.2, mira=-1, alcanza=ab)
    tarjeta(st, 960, 870, 900, 200, ["50¢ for every $1 you save", "up to 6% of your pay"], t, T_fifty - .3, size=32, titulo="THE MATCH", t1=T_put3 - .3)
    if T_sal - .2 < t < T_put3:
        st.text(960, 690, "Salary: $50,000", fontsize=34, color=PAPER, fontfamily=MONO, ha="center", zorder=50, fontweight="bold", alpha=clamp((t - T_sal + .2) / .3))
    y0 = 230
    if t < T_put3 - .2:
        barra(st, 820, y0, 180, 300, ORANGE, "YOU 6%", "$3,000", t, T_3000 - .2)
        barra(st, 1100, y0, 180, 150, GOLD, "BOSS", "+$1,500", t, T_1500 - .2)
        if t > T_1500: particulas(st, 1100, 400, t, T_1500 + .3, n=30, color=GOLD, seed=2, simbolo="$")
    else:
        barra(st, 820, y0, 180, 150, ORANGE, "YOU 3%", "$1,500", t, T_put3 - .2, dur=.4)
        barra(st, 1100, y0, 180, 75, GOLD, "BOSS", None, t, T_750 - .2, dur=.4)
        if t > T_750: st.text(1100, y0 + 37, "+$750", fontsize=28, color=BG, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=45)
        if t > T_750 + .6:  # el fantasma de los otros 750
            k = clamp((t - T_750 - .6) / .4); fade = clamp(1 - (t - T_gone - .2) / 1.0) if t > T_gone else 1
            st.add_patch(mp.FancyBboxPatch((1010, y0 + 75), 180, 75, boxstyle="round,pad=0,rounding_size=12", fc="none", ec=GOLD, lw=4, ls="--", zorder=41, alpha=min(1, k * fade * .75 + .25)))
            st.text(1100, y0 + 112, "$750", fontsize=32, color=GOLD, fontfamily=MONO, ha="center", va="center", zorder=42, alpha=min(1, k * fade * .8 + .2), fontweight="bold")
        if t > T_gone: texto_pop(fig, .5, .9, "$750 A YEAR: GONE", t, T_gone, size=96, color=RED, rot=-2)
    if t < T_works + .2: texto_pop(fig, .5, .9, "HOW A MATCH WORKS", t, 0, size=90, color=PAPER, salida=T_fifty - .4)


def m02_sfx(E):
    E.sfx += [("pop", E.T("fifty", "50"), .6), ("ding", E.T("six", "6%", "6"), .5), ("coin", E.T("fifteen", "$1,500", "1,500"), .8), ("cash", E.T("fifteen", "$1,500", "1,500") + .3, .6),
              ("swoosh_up", E.T("seven", "$750", "750") - .3, .5), ("sad_trombone", E.T("gone"), .55), ("thud", E.T("roll"), .5)]
    E.fx += [(E.T("gone"), "shake", 12)]


# ================================================================ 3. el 3 % por defecto
def m03(fig, t, E, fx):
    T_land, T_auto, T_van, T_32, T_never = E.T("land"), E.T("automatically"), E.T("vanguard"), E.T("thirty-two", "32%", "32"), E.T("never")
    ax = _capa(fig); _grad(ax, [(0, "#1d2a2e"), (1, "#2c3f40")]); suelo(ax, 160, "#232f31")
    st = escenario(fig)
    # cinta transportadora que deja a todo el mundo en el cubo del 3 %
    st.add_patch(mp.FancyBboxPatch((80, 330), 1150, 40, boxstyle="round,pad=0,rounding_size=20", fc="#3b4447", ec=PAPER, lw=3, zorder=20))
    for i in range(12):
        st.add_patch(mp.Circle((120 + i * 96 + (t * 80) % 96, 350), 12, fc="#5b6468", zorder=21))
    st.add_patch(mp.Polygon([(1230, 330), (1520, 330), (1490, 160), (1260, 160)], fc=RED, ec=PAPER, lw=4, zorder=30))
    st.text(1375, 250, "3%", fontsize=64, color=PAPER, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=31)
    cols = [ORANGE, TEAL, "#c98bb9", GREEN, BLUE]
    for i in range(6):
        ph = ((t - .3) * .32 + i / 6) % 1 if t > .3 else i / 6
        x = 140 + ph * 1250; y = 370
        if x > 1250: y = 370 - (x - 1250) * 1.3; x = min(x, 1380)
        if y < 200: continue
        Personaje("judia", cols[i % 5], "dormido" if t > T_never else "sorpresa" if x > 1200 else "neutral", ["zzz"] if t > T_never else [],
                  semilla=430 + i, tam=.6).dibujar(st, x, y, t=t, accion="respirar")
    st.text(650, 410 + 0 * t, "AUTO-ENROLLMENT", fontsize=26, color=MID, fontfamily=MONO, ha="center", zorder=22, alpha=clamp((t - T_auto) / .3))
    if t > T_van - .2:  # el dato de Vanguard: gráfico de barras (32 % en 3 %)
        k = ease((t - T_van + .2) / .5)
        st.add_patch(mp.FancyBboxPatch((1180, 470), 640, 480, boxstyle="round,pad=0,rounding_size=20", fc=PAPER, ec=BG, lw=4, zorder=60, alpha=clamp(k)))
        st.text(1500, 910, "Auto-enrollment plans,", fontsize=24, color=BG, fontfamily=MONO, ha="center", zorder=61, alpha=clamp(k))
        st.text(1500, 875, "default rate", fontsize=24, color=BG, fontfamily=MONO, ha="center", zorder=61, alpha=clamp(k))
        kk = clamp((t - T_32 + .2) / 1.0)
        for q in range(100):
            r_, c_ = divmod(q, 10); x = 1330 + c_ * 34; y = 820 - r_ * 34
            col = RED if q < 32 and q < int(32 * kk) + 1 and kk > 0 else "#c9c0b0"
            st.add_patch(mp.FancyBboxPatch((x, y), 26, 26, boxstyle="round,pad=0,rounding_size=4", fc=col, ec="none", zorder=62, alpha=clamp(k)))
        if kk > .5: st.text(1500, 515, "32% start at 3%", fontsize=30, color=RED, fontfamily=MONO, ha="center", fontweight="bold", zorder=62)
        st.text(1500, 480, "Vanguard, How America Saves", fontsize=17, color=MID, fontfamily=MONO, ha="center", zorder=62, alpha=clamp(k))
        if t > T_32: lapiz_circulo(st, 1500, 530, 200, 50, t, T_32 + .6, margin=MARGIN)
    texto_pop(fig, .33, .93, "32% OF PLANS START YOU AT 3%", t, T_32, size=54, color=GOLD, rot=-2, salida=T_never - .2)
    texto_pop(fig, .33, .93, "...AND MOST NEVER CHANGE IT", t, T_never, size=58, color=RED, rot=-2)


def m03_sfx(E):
    E.sfx += [("whoosh", E.T("automatically"), .5), ("pop", E.T("vanguard"), .6), ("thud", E.T("thirty-two", "32%", "32"), .9),
              ("scribble", E.T("thirty-two", "32%", "32") + .3, .6), ("boing", E.T("never"), .5)]
    for i in range(5): E.sfx.append(("tick", E.T("automatically") + .6 + i * .5, .25))
    E.fx += [(E.T("thirty-two", "32%", "32"), "punch", .04)]


# ================================================================ 4. un 50 % instantáneo
def m04(fig, t, E, fx):
    T_one, T_fifty, T_ret, T_lands, T_picker = E.T("one"), E.T("fifty", "50¢", "50"), E.T("return"), E.T("lands"), E.T("picker", "stock")
    ax = _capa(fig); _grad(ax, [(0, "#14261f"), (1, "#1f3a2e")]); suelo(ax, 200)
    st = escenario(fig)
    # tarro de cristal
    jx = 960
    st.add_patch(mp.FancyBboxPatch((jx - 150, 200), 300, 360, boxstyle="round,pad=0,rounding_size=40", fc="#cfe8e0", ec=PAPER, lw=5, zorder=30, alpha=.25))
    st.add_patch(mp.Rectangle((jx - 120, 560), 240, 40, fc="#8a7a5c", ec=PAPER, lw=3, zorder=31))
    st.text(jx, 150, "YOUR 401(k)", fontsize=28, color=PAPER, fontfamily=MONO, ha="center", zorder=31, fontweight="bold")
    WORKER.dibujar(st, 460, 200, t=t, accion="celebrar" if t > T_ret else "respirar", escala=1.4, mira=1,
                   alcanza={"d": (jx - 60, 620)} if T_one - .3 < t < T_one + .5 else None)
    BOSS.dibujar(st, 1460, 200, t=t, accion="respirar", escala=1.2, mira=-1, alcanza={"d": (jx + 60, 620)} if T_fifty - .3 < t < T_fifty + .5 else None)
    if t > T_one:  # $1 cae en el tarro
        k = ease(clamp((t - T_one) / .5)); moneda(st, jx - 50, lerp(640, 260, k), "$1", r=50)
    if t > T_fifty:
        k = ease(clamp((t - T_fifty) / .5)); moneda(st, jx + 50, lerp(640, 250 + 0 * k, k), "50¢", r=40, size=24)
    if t > T_ret:
        st.add_patch(mp.FancyBboxPatch((jx - 210, 740), 420, 140, boxstyle="round,pad=0,rounding_size=20", fc=GREEN, ec=PAPER, lw=5, zorder=70))
        st.text(jx, 810, "+50%", fontsize=80 * back((t - T_ret) / .35), color=BG, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=71)
        texto_pop(fig, .5, .9, "BEFORE THE MARKET MOVES", t, T_lands, size=72, color=PAPER, salida=T_picker - .2)
    if t > T_picker - .3:  # el gurú no puede prometerlo
        x, acc = entra(t, T_picker - .3, 2100, 1730)
        mp_ = PICKER.dibujar(st, x, 200, t=t, accion=acc if acc == "andar" else "temblar", escala=1.1, mira=-1)
        globo(st, "can't promise\nthat...", mp_["arriba"], t, T_picker + .3, size=24, lado=-1)
        simbolo(st, mp_["arriba"], "?", t, T_picker + .2)
    MARGIN.dibujar(st, 180, 760 + 10 * math.sin(t * 3), t=t, accion="señalar" if t > T_ret else "respirar", mira=1)


def m04_sfx(E):
    E.sfx += [("coin", E.T("one") + .4, .8), ("coin", E.T("fifty", "50¢", "50") + .4, .8), ("cash", E.T("return"), .7), ("ding", E.T("return") + .2, .6),
              ("boing", E.T("picker", "stock"), .5)]
    E.fx += [(E.T("return"), "punch", .05), (E.T("return"), "flash", .3)]


# ================================================================ 5. la prueba: 1.314 carreras reales
def m05(fig, t, E, fx):
    T_worth, T_shil, T_1871, T_today, T_ran, T_1314, T_fees = (E.T("worth"), E.T("shiller"), E.T("1871", "eighteen"), E.T("today's", "today"),
                                                              E.T("ran"), E.T("1,314", "one thousand", "1314"), E.T("fees"))
    ax = _capa(fig); _grad(ax, [(0, "#101c18"), (1, "#1c2f27")])
    st = escenario(fig)
    if t < T_shil:
        moneda(st, 960, 560, "$750", r=150 * back(t / .4), size=60)
        simbolo(st, (960, 720), "?", t, .3, size=110)
        texto_pop(fig, .5, .88, "WHAT IS $750 A YEAR WORTH?", t, 0, size=76, color=PAPER)
    else:
        # cinta del tiempo 1871 → 2023
        x0, x1, y = 160, 1760, 300
        k = ease_io((t - T_shil) / 1.2)
        st.plot([x0, lerp(x0, x1, k)], [y, y], color=PAPER, lw=5, zorder=30)
        for yr in range(1880, 2030, 20):
            xx = x0 + (yr - 1871) / (2023 - 1871) * (x1 - x0)
            if xx < lerp(x0, x1, k): st.text(xx, y - 45, str(yr), fontsize=20, color=MID, fontfamily=MONO, ha="center", zorder=31)
        st.text(x0, y + 40, "1871", fontsize=26, color=GOLD, fontfamily=MONO, ha="center", fontweight="bold", zorder=31, alpha=clamp((t - T_1871) / .3))
        st.text(x1, y + 40, "2023", fontsize=26, color=GOLD, fontfamily=MONO, ha="center", fontweight="bold", zorder=31, alpha=clamp(k * 2 - 1))
        tarjeta(st, 960, 830, 980, 150, ["S&P 500 · dividends reinvested", "inflation removed · today's dollars"], t, T_shil + .2, size=28, t1=T_ran - .3)
        if t > T_ran - .2:  # cada carrera: un tramo de 43 años
            n = int(1314 * clamp((t - T_ran) / max(.5, T_1314 - T_ran + .4)))
            for i in range(0, n, 6):
                xa = x0 + (i / 12) / (2023 - 1871) * (x1 - x0); xb = xa + 43 / (2023 - 1871) * (x1 - x0)
                yy = 360 + (i % 360) * 1.1
                st.plot([xa, xb], [yy, yy], color=[GOLD, ORANGE, TEAL, BLUE][i % 4], lw=1.2, alpha=.55, zorder=20)
            st.text(960, 830, f"{n:,}", fontsize=96, color=GOLD, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=50)
            st.text(960, 750, "careers · age 22 → 65", fontsize=30, color=PAPER, fontfamily=MONO, ha="center", va="center", zorder=50)
        if t > T_fees:
            for i, s_ in enumerate(["no fees", "no taxes", "all S&P 500"]):
                tarjeta(st, 520 + i * 440, 160, 360, 80, [s_], t, T_fees + i * .25, size=26, fc="#2a3a33", tinta=PAPER, z=90)
    MARGIN.dibujar(st, 1800, 820 + 10 * math.sin(t * 3), t=t, accion="señalar", mira=-1)


def m05_sfx(E):
    E.sfx += [("boing", .3, .5), ("whoosh", E.T("shiller"), .6), ("pop", E.T("today's", "today"), .5), ("swoosh_up", E.T("ran"), .5),
              ("ding", E.T("1,314", "one thousand", "1314") + .4, .8)]
    for i in range(10): E.sfx.append(("tick", E.T("ran") + i * .2, .25))
    for i in range(3): E.sfx.append(("pop", E.T("fees") + i * .25, .5))


# ================================================================ 6. el resultado: $32K → $169K
def m06(fig, t, E, fx):
    T_32, T_typ, T_169, T_91, T_worst, T_best = (E.T("thirty-two", "$32,000", "32,000", "32"), E.T("typical"), E.T("169", "$169,000", "hundred sixty"),
                                                 E.T("ninety", "91%", "91"), E.T("worst"), E.T("best"))
    ax = _capa(fig); _grad(ax, [(0, "#0f1d18"), (1, "#1a2e26")])
    st = escenario(fig)
    a2 = chart(fig, (.09, .14, .56, .62))
    xs = np.arange(43) + 22
    k = ease_io((t - T_32 + .2) / 3.0) if t > T_32 - .2 else 0
    n = max(2, int(43 * k))
    yrs = sorted(P)
    for y in yrs:
        g = np.array(P[y]["gap"])
        if t > T_91 and g[-1] <= 100_000: col, a = RED, .8
        else: col, a = GOLD, .22
        a2.plot(xs[:n], g[:n] / 1000, color=col, lw=1.4, alpha=a)
    cum = 750 * (np.arange(43) + 1) / 1000
    a2.plot(xs[:n], cum[:n], color=PAPER, lw=4, ls="--")
    med = np.median(np.array([P[y]["gap"] for y in yrs]), axis=0)
    if t > T_169 - .3: a2.plot(xs, med / 1000, color=GREEN, lw=6)
    for yr, c in (("1889", RED), ("1919", BLUE)):
        if (yr == "1889" and t > T_worst) or (yr == "1919" and t > T_best):
            a2.plot(xs, np.array(P[yr]["gap"]) / 1000, color=c, lw=5)
    a2.set_xlim(22, 65); a2.set_ylim(0, 450); a2.set_xlabel("age", color=MID, fontsize=20, fontfamily=MONO)
    a2.yaxis.set_major_formatter(lambda v, _: f"${v:.0f}K")
    st.text(170, 880, "The missed match ($750/yr), invested · each line = one real career", fontsize=21, color=MID, fontfamily=MONO, zorder=50)
    # panel derecho: las cifras
    def fila(y, txt, val, col, t0):
        if t < t0: return
        k = back((t - t0) / .35)
        st.text(1340, y + 30, txt, fontsize=24, color=PAPER, fontfamily=MONO, va="center", zorder=60)
        st.text(1340, y - 25, val, fontsize=50 * k, color=col, fontfamily=MONO, va="center", fontweight="bold", zorder=60)
    fila(830, "You missed (total)", "$32,250", PAPER, T_32)
    fila(700, "Typical career grows to", f"${R['gap']['median']/1000:,.0f},000", GREEN, T_169)
    fila(570, "Careers over $100K", f"{R['share_gap_over_100k']*100:.0f}%", GOLD, T_91)
    fila(440, "Worst start (1889)", f"${R['gap']['min']/1000:,.0f},000", RED, T_worst)
    fila(310, "Best start (1919)", f"${R['gap']['max']/1000:,.0f},000", BLUE, T_best)
    texto_pop(fig, .5, .91, "$32K MISSED → $169K", t, T_169, size=96, color=GREEN, font=MONO, salida=T_91 - .2)
    texto_pop(fig, .5, .91, "91% OF CAREERS: OVER $100K", t, T_91, size=80, color=GOLD, salida=T_worst - .2)
    if t > T_169: lapiz_circulo(st, 1520, 680, 220, 55, t, T_169 + .4, margin=MARGIN)


def m06_sfx(E):
    T169 = E.T("169", "$169,000", "hundred sixty")
    E.sfx += [("whoosh", E.T("thirty-two", "$32,000", "32,000", "32"), .5), ("cash", T169, .9), ("thud", T169, .8), ("scribble", T169 + .4, .6),
              ("ding", E.T("ninety", "91%", "91"), .7), ("thud", E.T("worst"), .6), ("swoosh_up", E.T("best"), .6)]
    E.fx += [(T169, "shake", 14), (T169, "flash", .35)]


# ================================================================ 7. el cuadro completo: $507K vs $1.01M
def m07(fig, t, E, fx):
    T_full, T_507, T_six, T_101, T_twice, T_yes, T_third = (E.T("full"), E.T("507", "five hundred", "$507,000"), E.T("six", "6%"),
                                                            E.T("1.01", "one point", "$1.01"), E.T("twice"), E.T("yes"), E.T("third"))
    ax = _capa(fig); _grad(ax, [(0, "#16241e"), (1, "#24382f")]); suelo(ax, 200)
    st = escenario(fig)
    sc = 600 / 1_014_003
    y0 = 200
    # torre de la izquierda: 3 % + medio match
    barra(st, 620, y0, 300, R["default3"]["median"] * sc, ORANGE, "", f"${R['default3']['median']/1000:,.0f}K", t, T_507 - .3, size=46)
    if t > T_507 - .3: st.text(620, 150, "3% + half match", fontsize=26, color=PAPER, fontfamily=MONO, ha="center", zorder=50, fontweight="bold")
    # torre de la derecha: 6 % + match completo, con el tercio "regalado" resaltado
    if t > T_101 - .3:
        k = ease_io((t - T_101 + .3) / .9); full = R["full6"]["median"] * sc * k; base = R["default3"]["median"] * sc
        st.add_patch(mp.FancyBboxPatch((1150, y0), 300, max(1, min(full, base)), boxstyle="round,pad=0,rounding_size=12", fc=ORANGE, ec=PAPER, lw=3, zorder=40))
        if full > base:
            gap = full - base
            st.add_patch(mp.Rectangle((1150, y0 + base), 300, gap * 2 / 3, fc="#c07a3a", ec=PAPER, lw=3, zorder=40))
            st.add_patch(mp.Rectangle((1150, y0 + base + gap * 2 / 3), 300, gap / 3, fc=GOLD if t > T_third else "#c07a3a", ec=PAPER, lw=3, zorder=40))
            if t > T_third:
                st.text(1480, y0 + base + gap * 5 / 6, "← FREE from\n    your employer", fontsize=28, color=GOLD, fontfamily=MONO, va="center", fontweight="bold", zorder=50)
                st.text(1480, y0 + base + gap / 3, "← your own\n    extra 3%", fontsize=24, color=PAPER, fontfamily=MONO, va="center", zorder=50)
        st.text(1300, y0 + full + 45, f"${R['full6']['median']/1e6:.2f}M", fontsize=46, color=GOLD, fontfamily=MONO, ha="center", fontweight="bold", zorder=50, alpha=clamp(k * 2 - 1))
        st.text(1300, 150, "6% + full match", fontsize=26, color=PAPER, fontfamily=MONO, ha="center", zorder=50, fontweight="bold")
    m = WORKER.dibujar(st, 300, y0, t=t, accion="celebrar" if T_twice < t < T_yes else "respirar", escala=1.2, mira=1)
    if t > T_twice: simbolo(st, m["arriba"], "!", t, T_twice)
    texto_pop(fig, .5, .9, "TYPICAL CAREER, AGE 22 TO 65", t, 0, size=72, color=PAPER, salida=T_twice - .2)
    texto_pop(fig, .5, .9, "2X AS MUCH", t, T_twice, size=110, color=GOLD, font=MONO, salida=T_third - .2)
    texto_pop(fig, .5, .9, "1/3 OF THE GAP = FREE MONEY", t, T_third, size=84, color=GOLD, rot=-2)


def m07_sfx(E):
    E.sfx += [("swoosh_up", E.T("507", "five hundred", "$507,000") - .2, .6), ("swoosh_up", E.T("1.01", "one point", "$1.01") - .2, .8),
              ("cash", E.T("1.01", "one point", "$1.01") + .5, .7), ("ding", E.T("twice"), .8), ("pop", E.T("third"), .7)]
    E.fx += [(E.T("twice"), "punch", .05)]


# ================================================================ 8. empezar 10 años tarde
def m08(fig, t, E, fx):
    T_time, T_same, T_32, T_521, T_ten, T_first = (E.T("timing"), E.T("same"), E.T("thirty-two", "32"), E.T("521", "five hundred", "$521,000"),
                                                   E.T("ten", "10"), E.T("first"))
    ax = _capa(fig); _grad(ax, [(0, "#121f2a"), (1, "#1e3240")]); suelo(ax, 200, "#1b2a33")
    st = escenario(fig)
    # carrera: dos calles, edad 22 → 65
    x0, x1 = 160, 1500
    for i, yl in enumerate((560, 260)):
        st.plot([x0, x1], [yl, yl], color=PAPER, lw=3, alpha=.4, zorder=10)
        for age in range(22, 66, 5):
            xx = x0 + (age - 22) / 43 * (x1 - x0); st.plot([xx, xx], [yl - 10, yl + 10], color=PAPER, lw=2, alpha=.4, zorder=10)
            if i == 1: st.text(xx, 200, str(age), fontsize=18, color=MID, fontfamily=MONO, ha="center", zorder=10)
    k = clamp((t - T_same) / max(2, T_ten - T_same))
    age = 22 + 43 * k
    xa = x0 + (age - 22) / 43 * (x1 - x0)
    WORKER.dibujar(st, xa, 560, t=t, accion="andar" if 0 < k < 1 else "respirar", escala=.9, mira=1)
    st.text(x0, 640, "starts at 22", fontsize=24, color=ORANGE, fontfamily=MONO, ha="left", zorder=20, fontweight="bold")
    started = age >= 32
    LATE.emocion = "panico" if started else "dormido"
    LATE.acc = ["sudor"] if started else ["zzz"]
    xl = x0 + (max(age, 32) - 22) / 43 * (x1 - x0) if t > T_32 or started else x0 + 10 / 43 * (x1 - x0)
    LATE.dibujar(st, xl, 260, t=t, accion="huir" if started and k < 1 else "respirar", escala=.9, mira=1)
    st.text(x0, 340, "starts at 32", fontsize=24, color="#c98bb9", fontfamily=MONO, ha="left", zorder=20, fontweight="bold")
    st.text(x1 + 40, 760, f"age {age:.0f}", fontsize=34, color=PAPER, fontfamily=MONO, va="center", zorder=30)
    if k >= 1:
        kk = back((t - T_same - max(2, T_ten - T_same)) / .4)
        st.text(x1 + 40, 580, f"${R['full6']['median']/1e6:.2f}M", fontsize=48 * kk, color=ORANGE, fontfamily=MONO, va="center", fontweight="bold", zorder=30)
    if t > T_521:
        st.text(x1 + 40, 280, f"${R['late32']['median']/1000:,.0f}K", fontsize=48 * back((t - T_521) / .4), color="#c98bb9", fontfamily=MONO, va="center", fontweight="bold", zorder=30)
    st.text(x1 + 40, 150, "median career", fontsize=20, color=MID, fontfamily=MONO, zorder=30)
    texto_pop(fig, .5, .9, "SAME 6%, SAME MATCH", t, T_same, size=80, color=PAPER, salida=T_ten - .2)
    if t > T_ten:
        texto_pop(fig, .5, .9, "10 YEARS LATE ≈ HALF", t, T_ten, size=100, color=RED, rot=-2)
        lapiz_circulo(st, x1 + 150, 285, 150, 60, t, T_ten + .3, margin=MARGIN)
    if t > T_first: texto_pop(fig, .5, .78, "the first dollars grow the longest", t, T_first, size=44, color=GOLD, font=MONO)


def m08_sfx(E):
    E.sfx += [("whoosh", E.T("same"), .5), ("boing", E.T("thirty-two", "32"), .6), ("thud", E.T("ten", "10"), .9), ("scribble", E.T("ten", "10") + .3, .6),
              ("ding", E.T("first"), .5)]
    for i in range(12): E.sfx.append(("tick", E.T("same") + .3 + i * .35, .2))
    E.fx += [(E.T("ten", "10"), "shake", 12)]


# ================================================================ 9. vesting: el acantilado
def m09(fig, t, E, fx):
    T_vest, T_wait, T_law, T_cliff3, T_two, T_lose, T_4375, T_own = (E.T("vesting"), E.T("waiting"), E.T("law"), E.T("cliff"), E.T("two", "2"),
                                                                     E.T("lose"), E.T("4,375", "four thousand", "$4,375"), E.T("own"))
    ax = _capa(fig); _grad(ax, [(0, "#2a1d1a"), (1, "#3b2a24")])
    st = escenario(fig)
    if t < T_cliff3 - .3:
        # el plan (papel) con la palabra VESTING subrayada
        mL = LAWYER.dibujar(st, 760, 220, t=t, accion="respirar", escala=2.0)
        tarjeta(st, 1300, 620, 700, 360, ["Vesting schedule", "", "Max by law:", "3-year cliff", "or 6-year graded"], t, T_law - .2, size=30, titulo="FINE PRINT")
        texto_pop(fig, .5, .9, "VESTING", t, T_vest, size=130, color=GOLD, font=MONO)
        if t > T_vest: lapiz_circulo(st, 960, 975, 300, 70, t, T_vest + .2, margin=MARGIN)
        if t > T_wait: simbolo(st, mL["arriba"], "?", t, T_wait, size=60)
    else:
        # meseta + acantilado a los 3 años
        st.add_patch(mp.Polygon([(0, 0), (0, 420), (1240, 420), (1290, 0)], fc="#5a4636", ec=PAPER, lw=3, zorder=10))
        st.add_patch(mp.Polygon([(1520, 0), (1520, 420), (W, 420), (W, 0)], fc="#5a4636", ec=PAPER, lw=3, zorder=10))
        for yr in range(4):
            x = 160 + yr * 360; st.plot([x, x], [420, 450], color=PAPER, lw=3, zorder=11)
            st.text(x, 470, f"year {yr}", fontsize=22, color=PAPER, fontfamily=MONO, ha="center", zorder=11)
        st.text(1380, 470, "VESTED", fontsize=24, color=GREEN, fontfamily=MONO, ha="center", fontweight="bold", zorder=11)
        k = clamp((t - T_cliff3) / max(.8, T_two - T_cliff3 + .6))
        months = 35 * ease_io(k)
        xw = 160 + months / 12 * 360
        # el montón del match que va acumulando
        n_coins = int(months / 35 * 24)
        falling = t > T_lose
        if not falling: monedas(st, xw - 160, 430, n_coins, t, r=16)
        else:  # las monedas caen por el acantilado
            fk = clamp((t - T_lose) / 1.6)
            for i in range(n_coins):
                c, f = divmod(i, 8); x = xw - 160 + c * 38 + fk * 700; y = 430 + f * 9 - 900 * fk ** 2 * (1 + (i % 5) * .1)
                if x > 1240 or fk < .1: moneda(st, min(x, 1400 + (i % 7) * 15), y, "$", r=16, alpha=clamp(1 - fk * .8))
                else: moneda(st, x, 430 + f * 9, "$", r=16)
        # la bolsa con lo propio, a salvo
        st.add_patch(mp.FancyBboxPatch((xw - 260, 430), 90, 110, boxstyle="round,pad=0,rounding_size=30", fc=ORANGE, ec=PAPER, lw=3, zorder=55))
        st.text(xw - 215, 485, "YOURS", fontsize=16, color=BG, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=56)
        WORKER.emocion = "panico" if falling else "feliz"
        mw = WORKER.dibujar(st, xw, 430, t=t, accion="temblar" if falling else "andar" if k < 1 else "respirar", escala=1.0, mira=1)
        if t > T_two: globo(st, "2 years,\n11 months:\nnew job!", mw["arriba"], t, T_two, T_lose - .1, size=22, lado=-1)
        if falling: simbolo(st, mw["arriba"], "!", t, T_lose)
        WORKER.emocion = "feliz"
        texto_pop(fig, .5, .9, "3-YEAR CLIFF", t, T_cliff3, size=90, color=PAPER, salida=T_4375 - .2)
        texto_pop(fig, .5, .9, "-$4,375 OF MATCH", t, T_4375, size=100, color=RED, font=MONO, rot=-2)
        if t > T_own: texto_pop(fig, .5, .76, "your own money is always yours", t, T_own, size=46, color=ORANGE, font=MONO)


def m09_sfx(E):
    E.sfx += [("pop", E.T("vesting"), .7), ("scribble", E.T("vesting") + .2, .5), ("tick", E.T("waiting"), .5), ("pop", E.T("law"), .5),
              ("thud", E.T("cliff"), .6), ("boing", E.T("two", "2"), .5), ("whoosh", E.T("lose"), .7), ("sad_trombone", E.T("lose") + .4, .5),
              ("thud", E.T("4,375", "four thousand", "$4,375"), .9), ("ding", E.T("own"), .5)]
    for i in range(10): E.sfx.append(("coin", E.T("lose") + .2 + i * .12, .25))
    E.fx += [(E.T("4,375", "four thousand", "$4,375"), "shake", 14)]


# ================================================================ 10. la gente se lo deja
def m10(fig, t, E, fx):
    T_miss, T_2015, T_one4, T_1336, T_newer, T_older, T_opt = (E.T("miss"), E.T("2015", "twenty"), E.T("four", "4"), E.T("1,336", "thousand", "$1,336"),
                                                               E.T("newer"), E.T("older"), E.T("opt"))
    ax = _capa(fig); _grad(ax, [(0, "#162420"), (1, "#22362f")]); suelo(ax, 180)
    st = escenario(fig)
    if t < T_newer - .2:
        # 20 trabajadores; 1 de cada 4 se deja el match
        cols = [ORANGE, TEAL, BLUE, GREEN, "#c98bb9"]
        for i in range(20):
            r_, c_ = divmod(i, 10); x = 210 + c_ * 165; y = 560 - r_ * 330
            mal = i % 4 == 2
            on = contagio(t, T_one4 + .2, [2, 6, 10, 14, 18].index(i) if mal else 0, .2) and mal
            p = Personaje("judia", RED if on else cols[i % 5], "triste" if on else "feliz", ["lagrimas"] if on else [], semilla=440 + i, tam=.75)
            m = p.dibujar(st, x, y, t=t, accion="respirar")
            if on and t > T_1336: simbolo(st, m["arriba"], "$", t, T_1336 + .1 * i, size=40, color=RED)
        st.text(960, 1000, "Financial Engines, 2015 · 4.4 million workers", fontsize=24, color=MID, fontfamily=MONO, ha="center", zorder=50,
                alpha=clamp((t - T_2015) / .3))
        texto_pop(fig, .5, .86, "1 IN 4 MISS THE FULL MATCH", t, T_one4, size=76, color=RED, salida=T_1336 - .2)
        texto_pop(fig, .5, .86, "-$1,336 A YEAR, ON AVERAGE", t, T_1336, size=76, color=RED, font=MONO)
    else:
        # escalera mecánica: planes nuevos suben un punto al año
        for i in range(8):
            x = 360 + i * 120; y = 220 + i * 70
            st.add_patch(mp.Rectangle((x, 180), 120, y - 180, fc="#3a4a44" if i % 2 else "#33423d", ec=PAPER, lw=2, zorder=20))
            st.text(x + 60, y - 30, f"{3 + i}%" if i < 7 else "10%+", fontsize=24, color=GOLD, fontfamily=MONO, ha="center", zorder=21, fontweight="bold")
        k = clamp((t - T_newer) / 2.5); step = int(k * 7.99)
        WORKER.dibujar(st, 420 + step * 120, 220 + step * 70, t=t, accion="saltar" if k < 1 else "celebrar", escala=.9, mira=1)
        st.text(800, 860, "NEW PLANS (SECURE 2.0)", fontsize=34, color=PAPER, fontfamily=MONO, ha="center", fontweight="bold", zorder=50)
        if t > T_older:
            st.text(1520, 860, "OLDER PLANS", fontsize=34, color=PAPER, fontfamily=MONO, ha="center", fontweight="bold", zorder=50)
            st.add_patch(mp.Rectangle((1380, 180), 280, 40, fc="#33423d", ec=PAPER, lw=2, zorder=20))
            st.text(1520, 240, "3%… forever?", fontsize=26, color=MID, fontfamily=MONO, ha="center", zorder=21)
            Personaje("judia", TEAL, "dormido", ["zzz"], semilla=460, tam=.8).dibujar(st, 1520, 290, t=t, accion="respirar")
        if t > T_opt:
            st.add_patch(mp.FancyBboxPatch((1700, 180), 150, 280, boxstyle="round,pad=0,rounding_size=8", fc="#6b4a2f", ec=PAPER, lw=3, zorder=20))
            st.text(1775, 490, "OPT OUT", fontsize=24, color=RED, fontfamily=MONO, ha="center", fontweight="bold", zorder=21)
        texto_pop(fig, .5, .9, "+1 POINT EVERY YEAR", t, T_newer + .3, size=80, color=GOLD, salida=T_older - .2)
        texto_pop(fig, .5, .9, "OLDER PLANS DON'T HAVE TO", t, T_older, size=72, color=RED, rot=-2)


def m10_sfx(E):
    E.sfx += [("pop", E.T("2015", "twenty"), .5)]
    for i in range(5): E.sfx.append(("thud", E.T("four", "4") + .2 + i * .2, .45))
    E.sfx += [("sad_trombone", E.T("1,336", "thousand", "$1,336"), .45), ("swoosh_up", E.T("newer"), .6), ("boing", E.T("older"), .5), ("thud", E.T("opt"), .5)]
    for i in range(7): E.sfx.append(("tick", E.T("newer") + i * 2.5 / 7, .35))


# ================================================================ 11. la lista
def m11(fig, t, E, fx):
    T_check, T_form, T_set, T_vest, T_diff, T_src, T_sub = (E.T("checklist"), E.T("formula"), E.T("set"), E.T("vesting"), E.T("different"),
                                                            E.T("sources"), E.T("subscribe"))
    ax = _capa(fig); _grad(ax, [(0, "#14261f"), (1, "#20392e")])
    st = escenario(fig)
    st.add_patch(mp.FancyBboxPatch((420, 200), 1080, 720, boxstyle="round,pad=0,rounding_size=24", fc=PAPER, ec=BG, lw=5, zorder=20))
    st.text(960, 850, "401(k) CHECKLIST", fontsize=46, color=RED, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=21)
    items = [("Find your match formula", T_form), ("Contribute enough to get ALL of it", T_set), ("Check vesting before you switch jobs", T_vest)]
    for i, (txt, t0) in enumerate(items):
        y = 700 - i * 160
        st.add_patch(mp.FancyBboxPatch((500, y - 40), 80, 80, boxstyle="round,pad=0,rounding_size=10", fc="none", ec=BG, lw=4, zorder=22))
        st.text(620, y, txt, fontsize=26, color=BG, fontfamily=MONO, va="center", zorder=22, alpha=1 if t > t0 - .2 else .3)
        check(st, 540, y, t, t0 + .4, s=1.2)
    if t > T_diff: st.text(960, 250, "your plan may differ · run your own numbers · not financial advice", fontsize=15, color=GREY, fontfamily=MONO, ha="center", zorder=22)
    xm = 300 if t < T_form else 470
    MARGIN.dibujar(st, xm, 300 + 10 * math.sin(t * 3), t=t, accion="señalar", mira=1)
    m = WORKER.dibujar(st, 1680, 120, t=t, accion="celebrar" if t > T_sub else "respirar", escala=1.2, mira=-1)
    if t > T_sub: COIN.dibujar(st, 1800, 120, t=t, accion="saltar", escala=1.3, mira=-1)
    texto_pop(fig, .5, .93, "SUBSCRIBE · MONEY, ANSWERED WITH DATA", t, T_sub, size=56, color=GOLD)


def m11_sfx(E):
    E.sfx += [("pop", E.T("checklist"), .6)]
    for k in ("formula", "set", "vesting"): E.sfx += [("scribble", E.T(k) + .4, .6), ("ding", E.T(k) + .6, .5)]
    E.sfx += [("pop", E.T("subscribe"), .7), ("coin", E.T("subscribe") + .3, .6)]


ESCENAS = [("m01_hook", m01, m01_sfx), ("m02_match", m02, m02_sfx), ("m03_default", m03, m03_sfx), ("m04_instant", m04, m04_sfx),
           ("m05_test", m05, m05_sfx), ("m06_result", m06, m06_sfx), ("m07_full", m07, m07_sfx), ("m08_late", m08, m08_sfx),
           ("m09_vesting", m09, m09_sfx), ("m10_people", m10, m10_sfx), ("m11_close", m11, m11_sfx)]


def render_escena(item):
    sid, fn, sfx = item
    E = Escena(sid); sfx(E)
    out = os.path.join(HERE, "out", sid + ".mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    fig = figura()
    for f in range(int(E.dur * FPS)):
        t = f / FPS; fig.clf(); fig.set_facecolor(BG); fn(fig, t, E, None); fig.canvas.draw()
        ff.stdin.write(post(Image.frombuffer("RGBA", (W, H), fig.canvas.buffer_rgba()).convert("RGB"), t, E).tobytes())
    plt.close(fig); ff.stdin.close(); ff.wait()
    print("escena", sid, flush=True)
    return sid


def render():
    from multiprocessing import Pool
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    rehacer = [e for e in ESCENAS if not os.path.exists(os.path.join(HERE, "out", e[0] + ".mp4")) or e[0] in os.environ.get("REHACER", "").split(",")]
    with Pool(4) as pool: pool.map(render_escena, rehacer)
    total, items = 0.0, []
    for sid, fn, sfx in ESCENAS:
        E = Escena(sid); sfx(E); items.append((sid, total, E)); total += int(E.dur * FPS) / FPS
    mx = Mezcla(total + .2)
    for sid, t0, E in items:
        mx.voz(os.path.join(HERE, "audio", sid + ".wav"), t0)
        for name, ts, vol in E.sfx:
            if ts is not None: mx.efecto(name, t0 + ts, vol, seed=int(ts * 10))
        if t0 > 0: mx.efecto("whoosh", max(0, t0 - .15), .5)
    mx.musica("pulso", vol=.14); wav = os.path.join(HERE, "out", "mezcla.wav"); mx.guardar(wav)
    lst = os.path.join(HERE, "out", "lista.txt"); open(lst, "w").write("".join(f"file '{s}.mp4'\n" for s, _, _ in ESCENAS))
    final = os.path.join(HERE, "out", "401k_match.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", final], check=True)
    print("listo:", final, round(total, 1), "s")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "palabras": palabras()
    elif a and a[0] == "stills":
        os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
        for sid, fn, sfx in ESCENAS:
            if a[1:] and sid not in a[1:]: continue
            E = Escena(sid); sfx(E)
            for frac in (.25, .55, .85):
                t = E.dur * frac; fig = figura(); fn(fig, t, E, None); fig.canvas.draw()
                post(Image.frombuffer("RGBA", (W, H), fig.canvas.buffer_rgba()).convert("RGB"), t, E).resize((640, 360)).save(
                    os.path.join(HERE, "out", f"{sid}_{int(frac*100)}.png"))
                plt.close(fig)
            print("ok", sid, flush=True)
    else: render()
