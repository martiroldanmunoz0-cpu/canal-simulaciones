"""Vídeo 02 · Black Monday. Escenas, decorados y personajes diseñados para este guion.

    python3 render_bm.py palabras     -> palabras.json (tiempos de cada palabra con Whisper)
    python3 render_bm.py stills [ids] -> out/*.png
    python3 render_bm.py              -> out/black_monday.mp4
"""
import json, math, os, subprocess, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mp
from matplotlib import font_manager
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "herramientas")); sys.path.insert(0, os.path.join(ROOT, "videos", "01-invest-100-a-month", "v2"))
from personajes import Personaje, escenario, en_pixeles
from sonido import Mezcla
import render_v3 as B   # solo el motor común: cámara/post, textos, bocadillos, partículas, decorados genéricos
from render_v3 import (W, H, FPS, BG, PAPER, RED, DIM, MID, GOLD, BLUE, PURPLE, GREY, SERIF, MONO, HAND, clamp, ease, ease_io, back, lerp,
                       figura, chart, texto_pop, bocadillo, particulas, lapiz_circulo, _capa, _grad, _ciudad, MARGIN, post)
GREEN = "#7FA38F"; NEON = "#ff4fa3"; CYAN = "#4fd1ff"

S = json.load(open(os.path.join(HERE, "script.json")))["scenes"]
DJ = pd.read_csv(os.path.join(HERE, "data", "DJA.csv"), index_col=0, parse_dates=True)["Close"]
RET = DJ.pct_change().dropna()


# ---------------------------------------------------------------- palabras (Whisper) y escena
def palabras():
    from faster_whisper import WhisperModel
    m = WhisperModel("small.en", device="cpu", compute_type="int8"); out = {}
    for s in S:
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(HERE, "audio", s["id"] + ".wav"), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
        segs, _ = m.transcribe(np.frombuffer(raw, np.float32), beam_size=1, word_timestamps=True)
        out[s["id"]] = [{"w": w.word.strip(), "a": round(float(w.start), 2), "b": round(float(w.end), 2)} for g in segs for w in g.words]
    json.dump(out, open(os.path.join(HERE, "palabras.json"), "w"), indent=0)


class Escena(B.Escena):
    def __init__(self, sid):
        WORDS = json.load(open(os.path.join(HERE, "palabras.json")))
        ws, m = WORDS[sid], []
        for x in ws:
            if sid == "b10_today" and x["w"].lower().strip(".,") == "break": x = {**x, "w": x["w"].replace("break", "brake")}
            if m and x["w"][:1] == "&": m[-1] = {**m[-1], "w": m[-1]["w"] + x["w"], "b": x["b"]}; continue
            if m and (x["w"][:1] in ",-" and len(x["w"]) > 1 or x["w"][:1] == "." and x["w"][1:2].isdigit()):
                m[-1] = {**m[-1], "w": m[-1]["w"] + x["w"], "b": x["b"]}
            else: m.append(dict(x))
        self.sid = sid; self.w = m; self.dur = m[-1]["b"] + 0.7; self.sfx = []; self.fx = []

    def tt(self, *alts, n=0):
        for a in alts:
            try: return self.t(a, n)
            except KeyError: pass
        return None

    def T(self, *alts, n=0, defecto=0.0):
        v = self.tt(*alts, n=n)
        return defecto if v is None else v


def lerp_col(a, b, k):
    import matplotlib.colors as mc
    ca, cb = np.array(mc.to_rgb(a)), np.array(mc.to_rgb(b)); return tuple(ca + (cb - ca) * clamp(k))


def velo(ax, a=.4):
    ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#0b1611", alpha=a, zorder=-8.4))


# ---------------------------------------------------------------- reparto de este vídeo
ROBOT = lambda s=0, mal=False: Personaje("caja", "#9aa8a0" if not mal else "#b05050", "enfadado" if mal else "neutral", semilla=200 + s, tam=.8)
TRADER = lambda s, c: Personaje(["judia", "alto", "bola", "caja"][s % 4], c, "feliz", ["corbata"] if s % 2 else ["gafas"], semilla=210 + s, tam=.72)
PENSION = Personaje("caja", BLUE, "neutral", ["gafas", "corbata"], semilla=230, tam=.95)
FED = Personaje("papel", PAPER, "chulo", ["gafas"], semilla=231, tam=1.2)
COMPRADOR = Personaje("judia", GOLD, "chulo", ["chistera"], semilla=232, tam=.9)


def dj_rango(a, b):
    s = DJ[a:b]; return s.index, s.values


# ================================================================ 1. gancho: la regla que protegía
def b01(fig, t, E, fx):
    T_226, T_rule, T_prot, T_bm = E.T("22.6", "twenty"), E.T("rule"), E.T("protect"), E.T("black")
    ax = _capa(fig); _grad(ax, [(0, "#1a0b0e"), (1, "#0b0f1a")]); _ciudad(ax, 0, "#141a26", t, escala=1.2, seed=31, z=-9.2, luces="#d9b45a"); velo(ax, .3)
    st = escenario(fig)
    # cinta de cotizaciones roja que pasa
    for i in range(14):
        x = (i * 180 - t * 240) % (W + 200) - 100
        st.text(x, 980, ["DOW -22.6%", "IBM -23%", "SELL", "GM -19%", "SELL", "-508 PTS"][i % 6], color=RED, fontsize=30, fontfamily=MONO, zorder=50, fontweight="bold")
    st.add_patch(mp.Rectangle((0, 950), W, 70, fc="#000", alpha=.45, zorder=49))
    texto_pop(fig, .5, .55, "-22.6%", t, T_226, size=230, color=RED, salida=T_rule - .2)
    texto_pop(fig, .5, .35, "IN ONE DAY", t, T_226 + .5, size=60, color=PAPER, font=MONO, salida=T_rule - .2)
    if t > T_rule - .2:
        mal = t > T_prot + .6
        k = ease((t - T_rule + .2) / .4)
        ROBOT(0, mal).dibujar(st, 960, 260, escala=2.0 * k, t=t, accion="temblar" if mal else "respirar")
        if not mal and t > T_prot - .2:  # escudo "PROTECT"
            st.add_patch(mp.Wedge((1260, 460), 120, 200, 340, fc=BLUE, alpha=.9, zorder=70))
            st.text(1260, 400, "PROTECT", color=PAPER, fontsize=30, fontfamily=MONO, ha="center", zorder=71, fontweight="bold")
        if mal: st.add_patch(mp.Circle((960, 700), 260, fc=RED, alpha=.08 + .05 * math.sin(t * 8), zorder=40))
    texto_pop(fig, .5, .86, "BLACK MONDAY", t, T_bm, size=140, color=PAPER, rot=-3)


def b01_sfx(E):
    E.sfx += [("thud", E.T("22.6", "twenty"), 1), ("thunder", E.T("22.6", "twenty") + .1, .7), ("boing", E.T("rule"), .6),
              ("ding", E.T("protect"), .5), ("thunder", E.T("protect") + .6, .8), ("thud", E.T("black"), 1)]
    E.fx += [(E.T("22.6", "twenty"), "shake", 18), (E.T("22.6", "twenty"), "flash", .35), (E.T("black"), "shake", 12)]


# ================================================================ 2. la fiesta de 1987
def b02(fig, t, E, fx):
    T_party, T_1900, T_2700, T_44, T_gen = E.T("party"), E.T("1900", "nineteen", "began"), E.T("2700", "twenty-seven", "above"), E.T("44", "forty"), E.T("genius")
    ax = _capa(fig); ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#1a1030", zorder=-10))
    for i in range(10):  # focos de colores girando
        ang = t * (.8 + .1 * i) + i
        ax.add_patch(mp.Wedge((W / 2, H + 40), 1400, math.degrees(ang) % 360 - 6, math.degrees(ang) % 360 + 6, fc=[NEON, CYAN, GOLD][i % 3], alpha=.07, zorder=-9.5))
    ax.add_patch(mp.Rectangle((0, 0), W, 170, fc="#2a1a40", zorder=-9.3))
    for i in range(16):  # pista de baile
        ax.add_patch(mp.Rectangle((i * 120, 0), 120, 170, fc=[NEON, CYAN, GOLD, PURPLE][(i + int(t * 4)) % 4], alpha=.25, zorder=-9.2))
    ax.add_patch(mp.Circle((1720, 960), 60, fc="#c0c6c8", zorder=-9)); ax.add_patch(mp.Circle((1700, 980), 14, fc="#ffffff", zorder=-8.9))
    velo(ax, .2)
    a2 = chart(fig, (.1, .3, .8, .45))
    i0, v = dj_rango("1986-12-31", "1987-08-31"); up = max(2, int(len(v) * ease_io((t - T_1900) / max(.5, T_2700 - T_1900 + .5))))
    a2.plot(i0[:up], v[:up], color=GOLD, lw=5); a2.set_xlim(i0[0], i0[-1]); a2.set_ylim(1800, 2800)
    a2.yaxis.set_major_formatter(lambda x, _: f"{x:,.0f}"); a2.tick_params(axis="x", labelsize=15)
    st = escenario(fig)
    if up > 2:
        x, y = en_pixeles(a2, fig, i0[up - 1], v[up - 1]); Personaje("judia", GOLD, "feliz", ["gafas"], semilla=240, tam=.7).dibujar(st, x, y + 3, t=t, accion="celebrar")
    for k in range(5):
        TRADER(k, [NEON, CYAN, GOLD, GREEN, PURPLE][k]).dibujar(st, 200 + k * 380, 120, t=t + k * .2, accion="celebrar" if t > T_party else "respirar")
    particulas(st, W / 2, 700, t, T_44, n=80, color=GOLD, vel=900, seed=7, dur=1.6, simbolo="$")
    texto_pop(fig, .5, .88, "1987", t, T_party, size=110, color=NEON, salida=T_1900 - .1, font=SERIF)
    texto_pop(fig, .5, .88, "+44% IN 8 MONTHS", t, T_44, size=96, color=GOLD, salida=T_gen - .1, rot=-3)
    texto_pop(fig, .5, .88, "everyone felt like a genius", t, T_gen, size=62, color=PAPER, font=HAND)


def b02_sfx(E):
    E.sfx += [("swoosh_up", E.T("party"), .8), ("pop", E.T("1900", "nineteen", "began"), .5), ("cash", E.T("44", "forty"), .9), ("ding", E.T("genius"), .6)]
    E.fx += [(E.T("44", "forty"), "punch", .06)]


# ================================================================ 3. el suelo se agrieta (miércoles, jueves, viernes)
def b03(fig, t, E, fx):
    T_crack, T_wed, T_thu, T_fri, T_10, T_wk = E.T("crack"), E.T("wednesday"), E.T("thursday"), E.T("friday"), E.T("10", "ten"), E.T("weekend")
    ax = _capa(fig); ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#241c1a", zorder=-10))
    ax.add_patch(mp.Rectangle((0, 0), W, 320, fc="#4a3a30", zorder=-9.5))
    for x in range(0, W, 160): ax.add_patch(mp.Rectangle((x, 0), 156, 320, fc="#54443a", zorder=-9.4))  # baldosas
    st = escenario(fig)
    grietas = sum(1 for T0 in (T_wed, T_thu, T_fri) if t > T0)
    rng = np.random.default_rng(4)
    for g in range(grietas):  # grietas que crecen en el suelo
        x0 = 400 + g * 500; pts = [(x0, 320)]
        for k in range(8): pts.append((pts[-1][0] + rng.uniform(-60, 60), pts[-1][1] - 40))
        kk = ease((t - (T_wed, T_thu, T_fri)[g]) / .4); n = max(2, int(len(pts) * kk))
        xs, ys = zip(*pts[:n]); st.plot(xs, ys, color="#120c0a", lw=7 + 3 * g, zorder=55)
    # calendario con hojas
    dias = [("WED 14", "-3.8%", T_wed), ("THU 15", "-2.4%", T_thu), ("FRI 16", "-4.6%", T_fri)]
    for i, (d, p, T0) in enumerate(dias):
        if t < T0 - .1: continue
        k = back((t - T0 + .1) / .3); x = 520 + i * 440
        st.add_patch(mp.FancyBboxPatch((x - 160 * k, 520), 320 * k, 330 * k, boxstyle="round,pad=0,rounding_size=16", fc=PAPER, ec=BG, lw=4, zorder=60))
        st.add_patch(mp.Rectangle((x - 160 * k, 780), 320 * k, 70 * k, fc=RED, zorder=61))
        st.text(x, 815, d, color=PAPER, fontsize=38 * k, fontfamily=MONO, ha="center", va="center", zorder=62, fontweight="bold")
        st.text(x, 650, p, color=RED, fontsize=74 * k, fontfamily=SERIF, ha="center", va="center", zorder=62)
    trader = Personaje("judia", GOLD, "sorpresa" if grietas else "feliz", ["sudor"] if grietas >= 2 else ["gafas"], semilla=241, tam=.8)
    trader.dibujar(st, 220, 330, t=t, accion="temblar" if grietas >= 2 else "respirar")
    texto_pop(fig, .5, .38, "-10% IN 3 DAYS", t, T_10, size=110, color=RED, salida=T_wk - .1, rot=-3)
    if t > T_wk - .1:  # cartel CLOSED
        k = back((t - T_wk + .1) / .35)
        st.add_patch(mp.FancyBboxPatch((960 - 330 * k, 330), 660 * k, 150 * k, boxstyle="round,pad=0,rounding_size=12", fc="#8a2b2b", ec=PAPER, lw=5, zorder=70))
        st.text(960, 405, "CLOSED FOR THE WEEKEND", color=PAPER, fontsize=42 * k, fontfamily=MONO, ha="center", va="center", zorder=71, fontweight="bold")


def b03_sfx(E):
    for k in ("wednesday", "thursday", "friday"): E.sfx += [("thud", E.T(k), .9), ("scribble", E.T(k) + .1, .5)]; E.fx += [(E.T(k), "shake", 8)]
    E.sfx += [("sad_trombone", E.T("10", "ten"), .5), ("thud", E.T("weekend"), .7)]


# ================================================================ 4. la máquina: seguro de cartera y bucle de ventas
def b04(fig, t, E, fx):
    T_pen, T_pi, T_comp, T_fell, T_smart, T_every, T_brady = (E.T("pension"), E.T("portfolio"), E.T("computer"), E.T("fell"), E.T("smart"), E.T("everyone"), E.T("brady"))
    ax = _capa(fig); ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#141a22", zorder=-10))
    for i in range(7):  # ordenadores de los 80 con cintas y luces
        x = 60 + i * 270
        ax.add_patch(mp.Rectangle((x, 140), 220, 640, fc="#2b3440", ec="#3c4756", lw=3, zorder=-9.6))
        for r in (0, 1):
            cx, cy = x + 60 + r * 100, 640
            ax.add_patch(mp.Circle((cx, cy), 38, fc="#1a2028", zorder=-9.5)); ax.plot([cx, cx + 34 * math.cos(t * 4 + r)], [cy, cy + 34 * math.sin(t * 4 + r)], color="#7a8a9a", lw=3, zorder=-9.4)
        for j in range(12):
            on = (int(t * 8) + i * 3 + j) % 4 == 0
            ax.add_patch(mp.Circle((x + 30 + (j % 6) * 32, 420 + (j // 6) * 40), 8, fc=[RED, GOLD, GREEN][j % 3] if on else "#333b45", zorder=-9.4))
    velo(ax, .35)
    st = escenario(fig)
    if t < T_every - .2:
        if t > T_pen - .2: PENSION.dibujar(st, 360, 230, t=t, accion="saludar" if t < T_comp else "respirar", alpha=ease((t - T_pen + .2) / .3))
        if t > T_comp - .2:
            ROBOT(1).dibujar(st, 960, 230, escala=1.4, t=t, accion="señalar")
            bocadillo(st, 960, 520, "MARKET DOWN? SELL FUTURES.", t, T_fell, T_every - .3, size=26, color=PAPER)
        texto_pop(fig, .5, .88, "PORTFOLIO INSURANCE", t, T_pi, size=92, color=BLUE, salida=T_smart - .1)
        texto_pop(fig, .5, .88, "sounds smart.", t, T_smart, size=70, color=PAPER, font=HAND)
    else:  # el bucle: todos con la misma regla
        cx, cy, r = 960, 560, 260; vel = 1 + 3 * clamp((t - T_every) / 6)
        etiquetas = ["PRICES FALL", "COMPUTERS SELL", "PRICES FALL MORE"]
        for i, lab in enumerate(etiquetas):
            a = -math.pi / 2 + i * 2 * math.pi / 3
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            st.add_patch(mp.FancyBboxPatch((x - 190, y - 40), 380, 80, boxstyle="round,pad=0,rounding_size=14", fc=RED if i != 1 else "#3c4756", ec=PAPER, lw=3, zorder=62))
            st.text(x, y, lab, color=PAPER, fontsize=26, fontfamily=MONO, ha="center", va="center", zorder=63, fontweight="bold")
        ph = t * vel
        for k in range(18):  # flechas girando cada vez más rápido
            a = ph + k * 2 * math.pi / 18
            st.add_patch(mp.Circle((cx + (r - 70) * math.cos(a), cy + (r - 70) * math.sin(a)), 9, fc=GOLD, alpha=.8, zorder=61))
        for i in range(5): ROBOT(10 + i, mal=t > T_every + 3).dibujar(st, 180 + i * 390, 160, escala=.75, t=t, accion="temblar")
        if t > T_brady - .1:
            k = back((t - T_brady + .1) / .3)
            st.text(1520, 900, "BRADY COMMISSION", fontsize=44 * k, color=RED, fontfamily=SERIF, ha="center", va="center", rotation=-8, zorder=80,
                    bbox=dict(boxstyle="round,pad=.3", fc="none", ec=RED, lw=5 * k))
            st.text(1520, 830, "official report, 1988", fontsize=24 * k, color=PAPER, fontfamily=MONO, ha="center", zorder=80)


def b04_sfx(E):
    E.sfx += [("pop", E.T("pension"), .5), ("ding", E.T("portfolio"), .6), ("tick", E.T("computer"), .6), ("ding", E.T("smart"), .4),
              ("whoosh", E.T("everyone"), .7), ("thud", E.T("brady"), .9)]
    for k in range(20): E.sfx.append(("tick", E.T("everyone") + .3 + k * max(.08, .4 - k * .02), .4))
    E.fx += [(E.T("brady"), "shake", 10)]


# ================================================================ 5. el lunes: el parqué en caos
def b05(fig, t, E, fx):
    T_orders, T_ran, T_508, T_2246, T_1738, T_226, T_third = (E.T("orders"), E.T("ran"), E.T("508", "five"), E.T("2246", "twenty-two", "from"),
                                                             E.T("1738", "seventeen"), E.T("22.6", "twenty-two", n=0), E.T("third"))
    ax = _capa(fig); ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#1d1414", zorder=-10))
    for i in range(6):  # pantallas del parqué
        x = 80 + i * 300
        ax.add_patch(mp.Rectangle((x, 700), 260, 180, fc="#0a0a0a", ec="#444", lw=4, zorder=-9.5))
        for j in range(4): ax.text(x + 20, 840 - j * 38, f"{['DOW', 'IBM', 'GE', 'XON'][j]}  -{(i * 7 + j * 3 + int(t * 5)) % 19 + 3}%", color=RED, fontsize=20, fontfamily=MONO, zorder=-9.4)
    velo(ax, .25)
    st = escenario(fig)
    rng = np.random.default_rng(int(t * 20) % 1000)
    if t > T_orders:  # lluvia de órdenes de venta
        for k in range(26):
            x = (k * 97 + t * 300 * (1 + k % 3)) % W; y = H - ((t - T_orders) * 500 + k * 61) % (H + 100)
            st.add_patch(mp.Rectangle((x, y), 60, 40, fc=PAPER, ec=BG, lw=1, zorder=58, angle=(k * 37 + t * 200) % 360))
            st.text(x + 10, y + 12, "SELL", fontsize=12, color=RED, fontfamily=MONO, zorder=59)
    for i in range(6):  # traders corriendo
        TRADER(i, [GOLD, BLUE, GREEN, PURPLE, NEON, CYAN][i]).dibujar(st, (200 + i * 300 + (t * 220 * (1 if i % 2 else -1))) % W, 150, t=t, accion="huir", mira=1 if i % 2 else -1)
    # contador del Dow
    k = ease_io((t - T_2246) / max(.4, (T_1738 - T_2246 + .4)))
    val = lerp(2246.74, 1738.74, k) if t > T_2246 else 2246.74
    if t > T_ran - .5:
        st.add_patch(mp.FancyBboxPatch((560, 400), 800, 230, boxstyle="round,pad=0,rounding_size=20", fc="#0a0a0a", ec=RED, lw=6, zorder=65))
        st.text(960, 560, "DOW JONES", color=PAPER, fontsize=30, fontfamily=MONO, ha="center", va="center", zorder=66)
        st.text(960, 470, f"{val:,.2f}", color=RED, fontsize=96, fontfamily=MONO, ha="center", va="center", zorder=66, fontweight="bold")
    texto_pop(fig, .5, .84, "-508 POINTS", t, T_508, size=110, color=RED, salida=T_226 - .1 if T_226 > T_508 else T_508 + 3)
    texto_pop(fig, .5, .84, "-22.6% IN ONE DAY", t, max(T_226, T_1738 + .8), size=110, color=RED, salida=T_third - .1, rot=-3)
    texto_pop(fig, .5, .84, "1/3 OF THE MARKET, GONE", t, T_third, size=86, color=PAPER)


def b05_sfx(E):
    E.sfx += [("whoosh", E.T("orders"), .8), ("thunder", E.T("ran"), .7), ("thud", E.T("508", "five"), 1), ("thud", E.T("1738", "seventeen"), 1),
              ("sad_trombone", E.T("third"), .5)]
    for k in range(16): E.sfx.append(("tick", E.T("2246", "twenty-two", "from") + k * .12, .5))
    E.fx += [(E.T("508", "five"), "shake", 18), (E.T("508", "five"), "flash", .3), (E.T("1738", "seventeen"), "shake", 14)]


# ================================================================ 6. el archivo: todos los días desde 1885
def b06(fig, t, E, fx):
    T_every, T_1885, T_1929, T_128, T_twice, T_close = E.T("every"), E.T("1885"), E.T("1929"), E.T("12.8", "twelve"), E.T("twice"), E.T("close")
    ax = _capa(fig); ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#211c14", zorder=-10))
    for x in range(0, W, 120):  # estanterías de archivo
        ax.add_patch(mp.Rectangle((x + 8, 0), 104, H, fc="#2c2519", zorder=-9.8))
        for y in range(40, H, 150): ax.add_patch(mp.Rectangle((x + 16, y), 88, 120, fc=["#5a4a30", "#4a3e2a", "#6a5838"][(x // 120 + y // 150) % 3], zorder=-9.7))
    velo(ax, .55)
    a2 = chart(fig, (.08, .22, .84, .55))
    r = RET * 100; xs = r.index; up = max(2, int(len(r) * ease((t - T_every) / max(.6, T_1929 - T_every))))
    a2.vlines(xs[:up], 0, r.values[:up], color=MID, lw=1); a2.set_ylim(-25, 15); a2.set_xlim(pd.Timestamp("1885-01-01"), pd.Timestamp("2020-01-01"))
    a2.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%"); a2.axhline(0, color=PAPER, lw=1)
    st = escenario(fig)
    if t > T_1929:
        d = pd.Timestamp("1929-10-28"); x, y = en_pixeles(a2, fig, d, -12.82)
        a2.bar([d], [-12.82], width=300, color=GOLD); Personaje("nube", GREY, "enfadado", semilla=250, tam=.45, brazos=False).dibujar(st, x, y - 90, t=t, accion="temblar")
        texto_pop(fig, .27, .9, "1929: -12.8%", t, T_128, size=70, color=GOLD)
    if t > T_twice - .3:
        d = pd.Timestamp("1987-10-19"); x, y = en_pixeles(a2, fig, d, -22.61)
        a2.bar([d], [-22.61], width=300, color=RED); Personaje("nube", "#3a2a2a", "enfadado", semilla=251, tam=.65, brazos=False).dibujar(st, x + 150, y + 10, t=t, accion="temblar")
        texto_pop(fig, .73, .9, "1987: -22.6%", t, T_twice - .3, size=70, color=RED)
        lapiz_circulo(st, x, y + 10, 120, 70, t, T_twice + .2, margin=MARGIN)
    texto_pop(fig, .5, .55, "NOTHING COMES CLOSE", t, T_close, size=100, color=PAPER, rot=-3)
    texto_pop(fig, .5, .93, "every trading day since 1885", t, T_1885, size=44, color=PAPER, font=MONO, salida=T_1929 - .1)


def b06_sfx(E):
    E.sfx += [("swoosh_up", E.T("every"), .7), ("thunder", E.T("1929"), .5), ("pop", E.T("12.8", "twelve"), .6), ("thud", E.T("twice"), 1),
              ("scribble", E.T("twice") + .3, .7), ("ding", E.T("close"), .6)]
    E.fx += [(E.T("twice"), "shake", 14)]


# ================================================================ 7. la Fed: una sola frase al amanecer
QUOTE = "ready to serve as a source of liquidity to support the economic and financial system"


def b07(fig, t, E, fx):
    T_tue, T_green, T_sent, T_ready, T_trans, T_six, T_ten = (E.T("tuesday"), E.T("greenspan"), E.T("sentence"), E.T("ready"), E.T("translation"),
                                                              E.T("6", "six"), E.T("10", "ten"))
    sol = ease(t / 6)
    ax = _capa(fig); _grad(ax, [(0, lerp_col("#1b2333", "#c98d5e", sol)), (.5, lerp_col("#141b28", "#5a5a70", sol)), (1, "#0d1220")])
    # edificio de la Reserva Federal (columnas)
    ax.add_patch(mp.Polygon([(560, 640), (1360, 640), (960, 820)], fc="#d8d2c4", zorder=-9.3))
    ax.add_patch(mp.Rectangle((580, 260), 760, 380, fc="#cfc8b8", zorder=-9.4)); ax.add_patch(mp.Rectangle((540, 220), 840, 50, fc="#bdb5a3", zorder=-9.2))
    for i in range(8): ax.add_patch(mp.Rectangle((620 + i * 92, 280), 40, 340, fc="#e8e2d4", zorder=-9.1))
    ax.text(960, 680, "FEDERAL RESERVE", fontsize=34, color="#6a6458", fontfamily=SERIF, ha="center", va="center", zorder=-9)
    velo(ax, .2)
    st = escenario(fig)
    if t > T_sent - .2:  # la frase se escribe sola en un papel
        k = ease((t - T_sent + .2) / .4)
        FED.dibujar(st, 300, 220, escala=1.2 * k, t=t, accion="saludar")
        n = int(len(QUOTE) * clamp((t - T_ready + .1) / max(.5, T_trans - T_ready - .2)))
        if n:
            st.add_patch(mp.FancyBboxPatch((520, 860), 1300, 150, boxstyle="round,pad=0,rounding_size=16", fc=PAPER, ec=BG, lw=3, zorder=70))
            txt = "“" + QUOTE[:n] + ("”" if n == len(QUOTE) else "|")
            cut = QUOTE.rfind(" ", 0, 46) + 1
            st.text(1170, 935, txt[:cut] + ("\n" + txt[cut + 1:] if len(txt) > cut + 1 else ""), fontsize=28, color=BG, fontfamily=SERIF, ha="center", va="center", zorder=71)
    if t > T_trans - .2: st.add_patch(mp.Rectangle((0, 0), W, H, fc="#0b0f1a", alpha=.6 * ease((t - T_trans + .2) / .3), zorder=40))
    texto_pop(fig, .5, .9, "TUESDAY, OCT 20", t, T_tue, size=80, color=PAPER, salida=T_sent - .3)
    texto_pop(fig, .2, .45, "2 months on the job", t, T_green, size=36, color=GOLD, font=MONO, salida=T_trans - .1)
    texto_pop(fig, .5, .55, "THE MONEY WON'T RUN OUT", t, T_trans, size=88, color=GOLD, salida=T_six - .1, rot=-3)
    if t > T_six - .1:
        texto_pop(fig, .26, .62, "TUE +5.9%", t, T_six, size=84, color=GREEN)
        texto_pop(fig, .74, .46, "WED +10.2%", t, T_ten, size=84, color=GREEN)
        particulas(escenario(fig), W * .67, H * .55, t, T_ten, n=50, color=GREEN, vel=700, seed=9, simbolo="▲")


def b07_sfx(E):
    E.sfx += [("pop", E.T("tuesday"), .5), ("ding", E.T("greenspan"), .4), ("scribble", E.T("ready"), .6), ("thud", E.T("translation"), .7),
              ("swoosh_up", E.T("6", "six"), .8), ("swoosh_up", E.T("10", "ten"), 1), ("cash", E.T("10", "ten") + .2, .7)]
    E.fx += [(E.T("10", "ten"), "punch", .06)]


# ================================================================ 8. el giro: el año acabó en verde
def b08(fig, t, E, fx):
    T_twist, T_green, T_23, T_held = E.T("twist"), E.T("green"), E.T("2.3", "two"), E.T("held")
    ax = _capa(fig); ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#13261b", zorder=-10))
    for i in range(12):  # calendario de pared de 1987 al fondo
        x, y = 140 + (i % 6) * 280, 600 + (i // 6) * 220
        ax.add_patch(mp.Rectangle((x, y), 240, 190, fc="#1d3326", ec="#2a4434", lw=2, zorder=-9.5))
        ax.text(x + 120, y + 160, ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"][i], color="#3d6b52", fontsize=22, fontfamily=MONO, ha="center", zorder=-9.4)
    velo(ax, .35)
    a2 = chart(fig, (.08, .22, .84, .5)); i0, v = dj_rango("1986-12-31", "1987-12-31")
    up = max(2, int(len(v) * ease_io((t - .3) / max(.6, T_green - .3))))
    a2.plot(i0[:up], v[:up], color=GOLD, lw=4); a2.set_xlim(i0[0], i0[-1]); a2.set_ylim(1600, 2850)
    a2.axhline(v[0], color=PAPER, ls="--", lw=2); a2.yaxis.set_major_formatter(lambda x, _: f"{x:,.0f}"); a2.tick_params(axis="x", labelsize=15)
    st = escenario(fig)
    x, y = en_pixeles(a2, fig, i0[up - 1], v[up - 1]); COMPRADOR.dibujar(st, x, y + 3, t=t, accion="celebrar" if t > T_23 else "andar")
    if t > T_green:
        x, y = en_pixeles(a2, fig, pd.Timestamp("1987-10-19"), 1738.74); st.text(x, y - 60, "Black Monday", color=RED, fontsize=34, fontfamily=HAND, ha="center", zorder=70)
    texto_pop(fig, .5, .88, "THE TWIST", t, T_twist, size=100, color=PAPER, salida=T_green - .1)
    texto_pop(fig, .5, .88, "1987 ENDED UP +2.3%", t, T_23, size=100, color=GOLD, rot=-3)


def b08_sfx(E):
    E.sfx += [("boing", E.T("twist"), .7), ("swoosh_up", E.T("green"), .7), ("ding", E.T("2.3", "two"), .9), ("cash", E.T("2.3", "two") + .2, .6)]
    E.fx += [(E.T("2.3", "two"), "punch", .06)]


# ================================================================ 9. la sala de espera: casi dos años
def b09(fig, t, E, fx):
    T_jan, T_aug, T_two = E.T("january"), E.T("august"), E.T("two")
    ax = _capa(fig); ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#2a2a33", zorder=-10))
    ax.add_patch(mp.Rectangle((0, 0), W, 260, fc="#3a3a46", zorder=-9.5))
    for i in range(6): ax.add_patch(mp.FancyBboxPatch((120 + i * 300, 260), 220, 120, boxstyle="round,pad=0,rounding_size=12", fc="#5a4a6a", zorder=-9.4))  # sillas
    cx, cy = 1600, 860; ax.add_patch(mp.Circle((cx, cy), 110, fc=PAPER, ec="#555", lw=8, zorder=-9.3))
    ax.plot([cx, cx + 90 * math.sin(t * 6)], [cy, cy + 90 * math.cos(t * 6)], color=RED, lw=5, zorder=-9.2)
    velo(ax, .3)
    a2 = chart(fig, (.08, .3, .7, .45)); i0, v = dj_rango("1987-10-01", "1989-09-30")
    up = max(2, int(len(v) * ease_io((t - .2) / max(.6, T_two - .2))))
    a2.plot(i0[:up], v[:up], color=GOLD, lw=4); a2.set_xlim(i0[0], i0[-1]); a2.set_ylim(1600, 2850)
    a2.axhline(2722.42, color=GREEN, ls="--", lw=2); a2.axhline(2246.74, color=PAPER, ls=":", lw=2)
    a2.yaxis.set_major_formatter(lambda x, _: f"{x:,.0f}"); a2.tick_params(axis="x", labelsize=15)
    st = escenario(fig)
    x, y = en_pixeles(a2, fig, i0[up - 1], v[up - 1]); Personaje("bola", PURPLE, "triste" if t < T_aug else "feliz", ["zzz"] if t < T_aug else [], semilla=260, tam=.6).dibujar(st, x, y + 3, t=t, accion="andar")
    texto_pop(fig, .45, .88, "JAN 1989: back to Friday's level", t, T_jan, size=52, color=PAPER, salida=T_aug - .1)
    texto_pop(fig, .45, .88, "AUG 1989: new high", t, T_aug, size=60, color=GREEN, salida=T_two - .1)
    texto_pop(fig, .45, .88, "ALMOST 2 YEARS", t, T_two, size=110, color=GOLD, rot=-3)


def b09_sfx(E):
    for k in range(10): E.sfx.append(("tick", .3 + k * .5, .4))
    E.sfx += [("pop", E.T("january"), .6), ("ding", E.T("august"), .7), ("thud", E.T("two"), .9)]


# ================================================================ 10. el freno: circuit breakers
def b10(fig, t, E, fx):
    T_rules, T_cb, T_20, T_stops, T_brake = E.T("rules"), E.T("circuit"), E.T("20", "twenty"), E.T("stops"), E.T("brake")
    ax = _capa(fig); ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#1b2024", zorder=-10))
    for y in range(0, H, 60): ax.plot([0, W], [y, y], color="#22282d", lw=2, zorder=-9.9)
    ax.add_patch(mp.FancyBboxPatch((560, 160), 800, 720, boxstyle="round,pad=0,rounding_size=24", fc="#2e353b", ec="#4a545c", lw=6, zorder=-9.5))
    velo(ax, .1)
    st = escenario(fig)
    niveles = [("LEVEL 1", "-7%", "15-min pause"), ("LEVEL 2", "-13%", "15-min pause"), ("LEVEL 3", "-20%", "closed for the day")]
    for i, (lab, p, desc) in enumerate(niveles):
        y = 720 - i * 200; T0 = T_cb + .4 * i
        if t < T0: continue
        k = back((t - T0) / .3)
        st.add_patch(mp.FancyBboxPatch((620, y - 60), 680 * k, 130, boxstyle="round,pad=0,rounding_size=14", fc="#20262b", ec=GOLD if i < 2 else RED, lw=3, zorder=60))
        st.text(660, y + 20, lab, color=PAPER, fontsize=26 * k, fontfamily=MONO, zorder=61); st.text(660, y - 25, desc, color=MID, fontsize=22 * k, fontfamily=MONO, zorder=61)
        st.text(1060, y, p, color=GOLD if i < 2 else RED, fontsize=54 * k, fontfamily=SERIF, ha="center", va="center", zorder=61)
        abajo = (i == 2 and t > T_stops) or (i < 2 and t > T0 + 1.5)
        sy = y + (25 if not abajo else -25)  # palanca del interruptor
        st.add_patch(mp.Rectangle((1180, y - 50), 70, 110, fc="#111", zorder=61)); st.add_patch(mp.FancyBboxPatch((1190, sy - 25), 50, 50, boxstyle="round,pad=0,rounding_size=8", fc=GREEN if not abajo else RED, zorder=62))
    if t > T_stops: particulas(st, 1215, 320, t, T_stops, n=30, color=GOLD, vel=500, seed=12, simbolo="⚡")
    MARGIN.dibujar(st, 1560, 300, t=t, accion="señalar", mira=-1)
    texto_pop(fig, .5, .93, "CIRCUIT BREAKERS", t, T_cb, size=90, color=GOLD, salida=T_20 - .1)
    texto_pop(fig, .5, .93, "TRADING STOPS", t, T_stops, size=100, color=RED, salida=T_brake - .1, rot=-3)
    texto_pop(fig, .5, .93, "the machine now has a brake", t, T_brake, size=64, color=PAPER, font=HAND)


def b10_sfx(E):
    E.sfx += [("pop", E.T("rules"), .5), ("ding", E.T("circuit"), .6)] + [("tick", E.T("circuit") + .4 * i, .7) for i in range(3)]
    E.sfx += [("thud", E.T("stops"), 1), ("thunder", E.T("stops") + .05, .4), ("ding", E.T("brake"), .6)]
    E.fx += [(E.T("stops"), "shake", 12), (E.T("stops"), "flash", .25)]


# ================================================================ 11. cierre: el que compró al cierre del Lunes Negro
def b11(fig, t, E, fx):
    T_bought, T_16, T_panic, T_hist, T_next = E.T("bought"), E.T("16", "sixteen"), E.T("panic"), E.T("history"), E.T("next")
    ax = _capa(fig); _grad(ax, [(0, "#0d1a26"), (.6, "#1b3a4a"), (1, "#3a6a7a")])
    ax.scatter(np.random.default_rng(2).uniform(0, W, 120), np.random.default_rng(3).uniform(H * .5, H, 120), s=4, c="#fff6dc", alpha=.6, zorder=-9, lw=0)
    velo(ax, .3)
    a2 = chart(fig, (.08, .22, .84, .52)); a2.set_yscale("log"); i0, v = dj_rango("1987-10-19", "2019-12-24")
    up = max(2, int(len(v) * ease_io((t - T_bought) / max(.6, T_16 - T_bought + .3))))
    a2.plot(i0[:up], v[:up], color=GOLD, lw=4); a2.set_xlim(i0[0], i0[-1]); a2.set_ylim(1500, 40000)
    a2.yaxis.set_major_formatter(lambda x, _: f"{x:,.0f}")
    st = escenario(fig)
    x, y = en_pixeles(a2, fig, i0[up - 1], v[up - 1]); COMPRADOR.dibujar(st, x, y + 3, t=t, accion="celebrar" if t > T_16 else "andar")
    texto_pop(fig, .5, .88, "16x BY 2019", t, T_16, size=130, color=GOLD, salida=T_panic - .1)
    texto_pop(fig, .5, .88, "panic was the expensive part", t, T_panic, size=68, color=PAPER, font=HAND, salida=T_next - .2)
    texto_pop(fig, .5, .14, "history, not financial advice · sources in the description", t, T_hist, size=30, color=PAPER, font=MONO)
    if t > T_next - .3:
        k = back((t - T_next + .3) / .35)
        st.add_patch(mp.FancyBboxPatch((960 - 210 * k, 860), 420 * k, 110 * k, boxstyle="round,pad=0,rounding_size=30", fc=RED, ec=PAPER, lw=4, zorder=80))
        st.text(960, 915, "SUBSCRIBE", fontsize=48 * k, color=PAPER, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=81)
        MARGIN.dibujar(st, lerp(1500, 1230, ease((t - T_next) / .6)), 880, t=t, accion="saludar")


def b11_sfx(E):
    E.sfx += [("swoosh_up", E.T("bought"), .8), ("cash", E.T("16", "sixteen"), 1), ("ding", E.T("16", "sixteen") + .2, .7), ("pop", E.T("next"), .6)]
    E.fx += [(E.T("16", "sixteen"), "punch", .07)]


ESCENAS = [("b01_hook", b01, b01_sfx), ("b02_party", b02, b02_sfx), ("b03_cracks", b03, b03_sfx), ("b04_machine", b04, b04_sfx),
           ("b05_monday", b05, b05_sfx), ("b06_record", b06, b06_sfx), ("b07_fed", b07, b07_sfx), ("b08_twist", b08, b08_sfx),
           ("b09_recovery", b09, b09_sfx), ("b10_today", b10, b10_sfx), ("b11_close", b11, b11_sfx)]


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
    return sid, int(E.dur * FPS) / FPS


def render():
    from multiprocessing import Pool
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    rehacer = [e for e in ESCENAS if not os.path.exists(os.path.join(HERE, "out", e[0] + ".mp4")) or e[0] in os.environ.get("REHACER", "").split(",")]
    with Pool(4) as pool: pool.map(render_escena, rehacer)
    durs = {sid: int(Escena(sid).dur * FPS) / FPS for sid, _, _ in ESCENAS}
    total, items = 0.0, []
    for sid, fn, sfx in ESCENAS:
        E = Escena(sid); sfx(E); items.append((sid, total, E)); total += durs[sid]
    mx = Mezcla(total + .2)
    for sid, t0, E in items:
        mx.voz(os.path.join(HERE, "audio", sid + ".wav"), t0)
        for name, ts, vol in E.sfx:
            if ts is not None: mx.efecto(name, t0 + ts, vol, seed=int(ts * 10))
        mx.efecto("whoosh", max(0, t0 - .15), .5)
    mx.musica("pulso", vol=.15); wav = os.path.join(HERE, "out", "mezcla.wav"); mx.guardar(wav)
    lst = os.path.join(HERE, "out", "lista.txt"); open(lst, "w").write("".join(f"file '{s}.mp4'\n" for s, _, _ in ESCENAS))
    final = os.path.join(HERE, "out", "black_monday.mp4")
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
                post(Image.frombuffer("RGBA", (W, H), fig.canvas.buffer_rgba()).convert("RGB"), t, E).resize((640, 360)).save(os.path.join(HERE, "out", f"{sid}_{int(frac*100)}.png"))
                plt.close(fig)
            print("ok", sid, flush=True)
    else: render()
