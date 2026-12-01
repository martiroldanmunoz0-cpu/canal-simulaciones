"""Shorts del vídeo 04 (401k match), en VERTICAL 1080x1920. Escenas nuevas, pensadas para el móvil.
Cada Short es una sola toma de voz (audio/<id>.wav) con varios "golpes" visuales dentro.

    python3 render_shorts.py palabras          -> palabras.json (Whisper)
    python3 render_shorts.py stills [ids]      -> out/*.png
    python3 render_shorts.py [ids]             -> out/<id>.mp4
"""
import json, math, os, subprocess, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mp
import matplotlib.colors as mc
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE); ROOT = os.path.dirname(os.path.dirname(VID))
sys.path.insert(0, os.path.join(ROOT, "herramientas")); sys.path.insert(0, os.path.join(ROOT, "videos", "01-invest-100-a-month", "v2"))
from personajes import Personaje, escenario
from interacciones import globo, simbolo, contagio, entra
from sonido import Mezcla
from render_v3 import (FPS, BG, PAPER, RED, DIM, MID, GOLD, BLUE, PURPLE, GREY, SERIF, MONO, clamp, ease, ease_io, back, lerp,
                       texto_pop, particulas, lapiz_circulo)

W, H = 1080, 1920
GREEN = "#7BC47F"; ORANGE = "#e0a458"; PINK = "#c98bb9"; TEAL = "#4fb3a9"
CAP_FONT = ImageFont.truetype(os.path.join(ROOT, "marca", "fonts", "IBMPlexMono-Medium.ttf"), 62)
SCRIPT = json.load(open(os.path.join(HERE, "script.json")))
R = json.load(open(os.path.join(VID, "out", "results.json")))
P = json.load(open(os.path.join(VID, "out", "paths.json")))
MARGIN = Personaje("lapiz", RED, "feliz", piernas=False, tam=.9)
WORKER = Personaje("judia", ORANGE, "feliz", ["corbata"], semilla=411, tam=1.0)
BOSS = Personaje("caja", "#5b6fa8", "chulo", ["bigote", "pajarita"], semilla=412, tam=1.25)
PICKER = Personaje("triangulo", PURPLE, "chulo", ["monoculo", "chistera"], semilla=414, tam=1.0)
LATE = Personaje("judia", PINK, "dormido", ["zzz"], semilla=416, tam=1.0)


def palabras():
    from faster_whisper import WhisperModel
    m = WhisperModel("small.en", device="cpu", compute_type="int8"); out = {}
    for s in SCRIPT["scenes"]:
        segs, _ = m.transcribe(__import__("librosa").load(os.path.join(HERE, "audio", s["id"] + ".wav"), sr=16000)[0], beam_size=1, word_timestamps=True, language="en")
        out[s["id"]] = [{"w": w.word.strip(), "a": round(float(w.start), 2), "b": round(float(w.end), 2)} for g in segs for w in g.words]
        print(s["id"], " ".join(x["w"] for x in out[s["id"]]), flush=True)
    json.dump(out, open(os.path.join(HERE, "palabras.json"), "w"), indent=0)


class Escena:
    def __init__(self, sid):
        ws, m = json.load(open(os.path.join(HERE, "palabras.json")))[sid], []
        for x in ws:
            if m and (x["w"][:1] in ",-%" or x["w"][:1] == "." and x["w"][1:2].isdigit()):
                m[-1] = {**m[-1], "w": m[-1]["w"] + x["w"], "b": x["b"]}
            else: m.append(dict(x))
        self.sid = sid; self.w = m; self.dur = m[-1]["b"] + 0.55; self.sfx = []; self.fx = []

    def T(self, *alts, n=0, defecto=None):
        """Momento en que se dice una palabra o frase (admite varias palabras: "one month")."""
        lim = lambda w: w.lower().strip(".,!?\"'$")
        for a in alts:
            ps = a.lower().split(); k = 0
            for i in range(len(self.w) - len(ps) + 1):
                if all(lim(self.w[i + j]["w"]).startswith(q) if j == len(ps) - 1 else lim(self.w[i + j]["w"]) == q for j, q in enumerate(ps)):
                    if k == n: return self.w[i]["a"]
                    k += 1
        if defecto is not None: return defecto
        raise KeyError(f"{self.sid}: {alts}")


def figura():
    return plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=BG)


def capa(fig, stops):
    ax = fig.add_axes((0, 0, 1, 1), zorder=-10); ax.axis("off"); ax.set_xlim(0, W); ax.set_ylim(0, H)
    ys = np.linspace(0, 1, 64)
    cols = np.array([mc.to_rgb(c) for _, c in stops]); pos = [p for p, _ in stops]
    img = np.stack([np.interp(ys, pos, cols[:, k]) for k in range(3)], -1)[:, None, :].repeat(2, 1)
    ax.imshow(img, extent=(0, W, 0, H), origin="lower", aspect="auto", zorder=-10)
    return ax


def post(img, t, E):
    shake = sum(s * clamp(1 - (t - t0) / .45) for t0, k, s in E.fx if k == "shake" and t0 <= t < t0 + .45)
    punch = sum(s * math.sin(math.pi * clamp((t - t0) / .4)) for t0, k, s in E.fx if k == "punch" and t0 <= t < t0 + .4)
    flash = max([s * clamp(1 - (t - t0) / .25) for t0, k, s in E.fx if k == "flash" and t0 <= t < t0 + .25] + [0])
    z = 1 + punch + .07 * (1 - ease(t / .3))
    if z > 1.001:
        w2, h2 = int(W / z), int(H / z); img = img.crop(((W - w2) // 2, (H - h2) // 2, (W + w2) // 2, (H + h2) // 2)).resize((W, H), Image.BILINEAR)
    if shake > .5:
        img = Image.fromarray(np.roll(np.roll(np.asarray(img), int(shake * math.cos(t * 77)), 0), int(shake * math.sin(t * 91)), 1))
    if flash > 0: img = Image.blend(img, Image.new("RGB", (W, H), (255, 246, 220)), flash)
    d = ImageDraw.Draw(img); ws = E.w
    i = max([k for k, x in enumerate(ws) if x["a"] <= t] + [0]); g0 = (i // 3) * 3; grupo = ws[g0:g0 + 3]
    if grupo and t <= grupo[-1]["b"] + .35:
        esp = d.textlength(" ", font=CAP_FONT); anchos = [d.textlength(x["w"], font=CAP_FONT) for x in grupo]
        total = sum(anchos) + esp * (len(grupo) - 1); x = (W - total) / 2; y = 1340
        d.rounded_rectangle((x - 28, y - 16, x + total + 28, y + 86), 22, fill=(9, 20, 14))
        for xw, a in zip(grupo, anchos):
            d.text((x, y), xw["w"], font=CAP_FONT, fill=(233, 196, 106) if xw["a"] <= t <= xw["b"] + .05 else (243, 235, 221)); x += a + esp
    return img


def canal(fig, st, t, t0):
    """Cierre: 'full story on the channel' con Margin señalando."""
    if t < t0: return
    k = back((t - t0) / .4)
    st.add_patch(mp.FancyBboxPatch((600 - 380 * k, 1660), 760 * k, 120 * k, boxstyle="round,pad=0,rounding_size=30", fc=RED, ec=PAPER, lw=5, zorder=88))
    st.text(600, 1660 + 60 * k, "FULL STORY ON THE CHANNEL", fontsize=30 * k, color=PAPER,
            fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=89)
    MARGIN.dibujar(st, 110, 1640 + 10 * math.sin(t * 5), t=t, accion="señalar", mira=1)


def moneda(st, x, y, txt, r=34, color=GOLD, z=70, alpha=1.0, size=None):
    st.add_patch(mp.Circle((x, y), r, fc=color, ec=BG, lw=3, zorder=z, alpha=alpha))
    st.add_patch(mp.Circle((x, y), r * .78, fc="none", ec=BG, lw=1.5, zorder=z, alpha=.4 * alpha))
    st.text(x, y, txt, fontsize=size or r * .62, color=BG, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=z + .1, alpha=alpha)


def grande(st, x, y, s, t, t0, size=120, color=GOLD, t1=None, font=MONO):
    if t < t0 or (t1 is not None and t > t1): return
    st.text(x, y, s, fontsize=size * back((t - t0) / .35), color=color, fontfamily=font, ha="center", va="center", fontweight="bold", zorder=80)


def barra(st, x, y0, w, h, color, label, valor, t, t0, dur=.6, z=40, size=40):
    if t < t0: return
    k = ease_io((t - t0) / dur); hh = h * k
    st.add_patch(mp.FancyBboxPatch((x - w / 2, y0), w, max(hh, 1), boxstyle="round,pad=0,rounding_size=14", fc=color, ec=PAPER, lw=3, zorder=z))
    st.text(x, y0 - 45, label, fontsize=30, color=PAPER, fontfamily=MONO, ha="center", va="center", zorder=z + 1, fontweight="bold")
    if valor: st.text(x, y0 + hh + 45, valor, fontsize=size, color=color, fontfamily=MONO, ha="center", va="center", zorder=z + 1, fontweight="bold", alpha=clamp(k * 2 - 1))


# ================================================================ SHORT 1 · el 3 % que te cuesta $169K
def s1(fig, t, E):
    T3, T50, Thalf, T750, T1871, T169, Tch = (E.T("three", "3"), E.T("fifty cents", "50 cents"), E.T("half"), E.T("seven", "750"), E.T("1871", "eighteen"),
                                             E.T("one hundred sixty", "hundred", "169"), E.T("full story", "full stor"))
    capa(fig, [(0, "#14261f"), (1, "#24403a")])
    st = escenario(fig, W, H)
    st.add_patch(mp.Rectangle((0, 0), W, 700, fc="#203a31", zorder=-5))
    if t < T50:  # la carta
        k = back(t / .4)
        st.add_patch(mp.FancyBboxPatch((540 - 380 * k, 900), 760 * k, 560 * k, boxstyle="round,pad=0,rounding_size=24", fc=PAPER, ec=BG, lw=5, zorder=30))
        st.text(540, 900 + 470 * k, "401(k) ENROLLED", fontsize=40 * k, color=RED, fontfamily=MONO, ha="center", fontweight="bold", zorder=31)
        st.text(540, 900 + 380 * k, "your contribution:", fontsize=30 * k, color=BG, fontfamily=MONO, ha="center", zorder=31)
        grande(st, 540, 1080, "3%", t, T3, size=200, color=RED)
        WORKER.dibujar(st, 540, 640, t=t, accion="saltar" if t > T3 else "respirar", escala=1.6)
        texto_pop(fig, .5, .9, "CHECK THIS", t, T3 + .4, size=90, color=GOLD, rot=-3)
    elif t < T750 - .2:  # el trato: 6 % → match completo; 3 % → la mitad
        mitad = t > Thalf
        barra(st, 360, 760, 220, 300 if not mitad else 150, ORANGE, "YOU", "6%" if not mitad else "3%", t, T50 if not mitad else Thalf, size=56)
        barra(st, 720, 760, 220, 150 if not mitad else 75, GOLD, "BOSS", "+3%" if not mitad else "+1.5%", t, T50 + .3 if not mitad else Thalf, size=48)
        if mitad:
            st.add_patch(mp.FancyBboxPatch((610, 835), 220, 75, boxstyle="round,pad=0,rounding_size=14", fc="none", ec=GOLD, lw=4, ls="--", zorder=41))
        tag = "50¢ PER $1, UP TO 6%" if not mitad else "AT 3%: HALF THE MATCH"
        texto_pop(fig, .5, .9, tag, t, T50 if not mitad else Thalf, size=62, color=GOLD if not mitad else RED, font=MONO)
        BOSS.dibujar(st, 900, 300, t=t, accion="respirar", escala=1.2, mira=-1)
        WORKER.dibujar(st, 200, 300, t=t, accion="respirar", escala=1.2, mira=1)
    elif t < T1871:  # $750 al año que se caen por el agujero
        st.add_patch(mp.Ellipse((540, 420), 380, 70, fc="#050a08", zorder=20))
        for i in range(6):
            ph = ((t - T750) * .9 + i / 6) % 1
            moneda(st, 540 + 60 * math.sin(i * 2.3), 1300 - ph * 880, "$", r=40, alpha=clamp((1 - ph) * 5))
        grande(st, 540, 1550, "-$750", t, T750, size=150, color=RED)
        st.text(540, 1330, "every year", fontsize=44, color=PAPER, fontfamily=MONO, ha="center", zorder=80, alpha=clamp((t - T750 - .3) / .3))
        WORKER.emocion = "triste"; WORKER.dibujar(st, 220, 300, t=t, accion="respirar", escala=1.2, mira=1); WORKER.emocion = "feliz"
    else:  # cada carrera desde 1871 → la mediana
        k = clamp((t - T1871) / 2.0); n = max(2, int(43 * k)); xs = 120 + np.arange(43) / 42 * 840
        for y in list(P)[::2]:
            g = np.array(P[y]["gap"]); st.plot(xs[:n], 720 + g[:n] / 430_000 * 760, color=GOLD, lw=1.5, alpha=.3, zorder=20)
        med = np.median([P[y]["gap"] for y in P], axis=0)
        if t > T169: st.plot(xs, 720 + med / 430_000 * 760, color=GREEN, lw=8, zorder=21)
        st.plot([120, 960], [720, 720], color=PAPER, lw=3, zorder=19)
        st.text(120, 680, "age 22", fontsize=26, color=MID, fontfamily=MONO, zorder=19); st.text(960, 680, "65", fontsize=26, color=MID, fontfamily=MONO, ha="right", zorder=19)
        if t < T169: texto_pop(fig, .5, .9, "EVERY CAREER SINCE 1871", t, T1871, size=58, color=PAPER, font=MONO)
        else:
            texto_pop(fig, .5, .9 if t < Tch else .76, f"${R['gap']['median']/1000:,.0f},000", t, T169, size=130, color=GREEN, font=MONO)
            st.text(540, 330, "the missed $750/yr, invested\n(typical career, today's dollars)", fontsize=30, color=PAPER, fontfamily=MONO, ha="center", zorder=60)
    canal(fig, st, t, Tch)


def s1_sfx(E):
    E.sfx += [("pop", .1, .5), ("thud", E.T("three", "3"), .9), ("pop", E.T("fifty cents", "50 cents"), .6), ("sad_trombone", E.T("half"), .45),
              ("whoosh", E.T("1871", "eighteen"), .6), ("cash", E.T("one hundred sixty", "hundred", "169"), .9), ("pop", E.T("full story", "full stor"), .6)]
    for i in range(5): E.sfx.append(("coin", E.T("seven", "750") + .2 + i * .3, .4))
    E.fx += [(E.T("three", "3"), "punch", .05), (E.T("one hundred sixty", "hundred", "169"), "shake", 12), (E.T("one hundred sixty", "hundred", "169"), "flash", .3)]


# ================================================================ SHORT 2 · +50 % el mismo día
def s2(fig, t, E):
    Tq, Tmatch, Tdol, T150, Tdd, T100, Tpick, Tone, Tch = (E.T("what"), E.T("match"), E.T("every dollar", "every"), E.T("1.50", "dollar fifty"),
                                                           E.T("dollar for", "for"), E.T("one hundred", "100"), E.T("stock", "picker"), E.T("one in", "1 in"), E.T("full story", "full stor"))
    capa(fig, [(0, "#14261f"), (1, "#1f3a2e")])
    st = escenario(fig, W, H)
    if t < Tmatch:
        grande(st, 540, 1100, "+50%", t, Tq, size=220, color=GREEN)
        st.text(540, 880, "on day one?", fontsize=56, color=PAPER, fontfamily=MONO, ha="center", zorder=60, alpha=clamp((t - Tq - .4) / .3))
        Personaje("judia", TEAL, "sorpresa", [], semilla=420).dibujar(st, 540, 300, t=t, accion="temblar", escala=1.5)
    elif t < Tone - .2:
        jx = 540
        st.add_patch(mp.FancyBboxPatch((jx - 200, 700), 400, 480, boxstyle="round,pad=0,rounding_size=50", fc="#cfe8e0", ec=PAPER, lw=6, zorder=30, alpha=.25))
        st.add_patch(mp.Rectangle((jx - 160, 1180), 320, 50, fc="#8a7a5c", ec=PAPER, lw=3, zorder=31))
        st.text(jx, 650, "YOUR 401(k)", fontsize=36, color=PAPER, fontfamily=MONO, ha="center", fontweight="bold", zorder=31)
        if t > Tdol: moneda(st, jx - 70, lerp(1300, 790, ease(clamp((t - Tdol) / .5))), "$1", r=70)
        if t > T150: moneda(st, jx + 80, lerp(1300, 770, ease(clamp((t - T150) / .5))), "50¢", r=52, size=30)
        WORKER.dibujar(st, 180, 300, t=t, accion="celebrar" if t > T150 else "respirar", escala=1.3, mira=1)
        BOSS.dibujar(st, 880, 300, t=t, accion="respirar", escala=1.1, mira=-1)
        if t < Tdd: texto_pop(fig, .5, .9, "$1 → $1.50, INSTANTLY", t, T150, size=66, color=GREEN, font=MONO)
        elif t < Tpick: texto_pop(fig, .5, .9, "DOLLAR FOR DOLLAR: +100%", t, T100, size=60, color=GOLD, font=MONO)
        else:
            texto_pop(fig, .5, .9, "NO STOCK PICKER\nCAN PROMISE THAT", t, Tpick, size=60, color=PAPER, font=MONO)
            x, acc = entra(t, Tpick, 1250, 880)
            m = PICKER.dibujar(st, x, 300, t=t, accion=acc if acc == "andar" else "temblar", escala=1.2, mira=-1)
            simbolo(st, m["arriba"], "?", t, Tpick + .5)
    else:  # 1 de cada 4 no cobra el match completo
        for i in range(4):
            mal = i == 2; on = mal and t > Tone + .6
            p = Personaje("judia", RED if on else [ORANGE, TEAL, BLUE, GREEN][i], "triste" if on else "feliz", ["lagrimas"] if on else [], semilla=450 + i, tam=1.0)
            m = p.dibujar(st, 170 + i * 250, 800, t=t, accion="respirar", escala=1.1)
            if on: simbolo(st, m["arriba"], "$", t, Tone + .7, color=RED)
        texto_pop(fig, .5, .9 if t < Tch else .76, "1 IN 4 MISS IT", t, Tone, size=100, color=RED)
        st.text(540, 600, "Financial Engines study, 2015", fontsize=28, color=MID, fontfamily=MONO, ha="center", zorder=60)
    canal(fig, st, t, Tch)


def s2_sfx(E):
    E.sfx += [("ding", E.T("what"), .6), ("coin", E.T("every dollar", "every") + .4, .8), ("coin", E.T("1.50", "dollar fifty") + .4, .8),
              ("cash", E.T("1.50", "dollar fifty") + .6, .6), ("ding", E.T("one hundred", "100"), .7), ("boing", E.T("stock", "picker"), .5),
              ("thud", E.T("one in", "1 in") + .6, .8), ("pop", E.T("full story", "full stor"), .6)]
    E.fx += [(E.T("what"), "punch", .05), (E.T("one hundred", "100"), "flash", .3), (E.T("one in", "1 in") + .6, "shake", 10)]


# ================================================================ SHORT 3 · vesting
def s3(fig, t, E):
    Tq, Tvest, Tlaw, Tleave, T4375, Town, Tch = (E.T("thinking"), E.T("vesting"), E.T("law"), E.T("leave"), E.T("four thousand", "4,375"),
                                                 E.T("own"), E.T("full story", "full stor"))
    capa(fig, [(0, "#2a1d1a"), (1, "#3b2a24")])
    st = escenario(fig, W, H)
    if t < Tlaw - .2:
        Personaje("papel", PAPER, "neutral", ["gafas"], semilla=415, tam=1.1).dibujar(st, 540, 500, t=t, accion="respirar", escala=2.2)
        if t > Tvest:
            grande(st, 540, 1520, "VESTING", t, Tvest, size=150, color=GOLD)
            lapiz_circulo(st, 540, 1520, 360, 110, t, Tvest + .3, margin=MARGIN)
        else: texto_pop(fig, .5, .82, "QUITTING?", t, Tq, size=110, color=RED, rot=-3)
    else:
        # meseta vertical: año 0 → acantilado al año 3
        st.add_patch(mp.Polygon([(0, 0), (0, 700), (800, 700), (840, 0)], fc="#5a4636", ec=PAPER, lw=3, zorder=10))
        for yr in range(3):
            x = 80 + yr * 240; st.plot([x, x], [700, 730], color=PAPER, lw=3, zorder=11)
            st.text(x, 750, f"yr {yr}", fontsize=26, color=PAPER, fontfamily=MONO, ha="center", zorder=11)
        st.text(870, 750, "yr 3", fontsize=26, color=GREEN, fontfamily=MONO, ha="center", fontweight="bold", zorder=11)
        k = clamp((t - Tlaw) / max(.8, Tleave - Tlaw + .5)); months = 35 * ease_io(k); xw = 80 + months / 12 * 240
        falling = t > Tleave + .6
        n = int(months / 35 * 24)
        for i in range(n):
            c, f = divmod(i, 8); x0 = xw - 120 - c * 40; y0 = 715 + f * 14
            if falling:
                fk = clamp((t - Tleave - .6 - i * .03) / 1.2); x0 = lerp(x0, 900 + (i % 5) * 20, fk); y0 = y0 + 300 * fk - 1200 * fk ** 2
            moneda(st, x0, y0, "$", r=18, alpha=clamp(1.5 - (0 if not falling else (t - Tleave - .6) / 1.2)))
        st.add_patch(mp.FancyBboxPatch((xw - 330, 705), 110, 130, boxstyle="round,pad=0,rounding_size=34", fc=ORANGE, ec=PAPER, lw=3, zorder=55))
        st.text(xw - 275, 770, "YOURS", fontsize=20, color=BG, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=56)
        WORKER.emocion = "panico" if falling else "feliz"
        m = WORKER.dibujar(st, xw, 705, t=t, accion="temblar" if falling else "andar" if k < 1 else "respirar", escala=1.2, mira=1)
        WORKER.emocion = "feliz"
        st.text(540, 1000, f"{int(months) // 12} yr {int(months) % 12} mo", fontsize=60, color=PAPER, fontfamily=MONO, ha="center", fontweight="bold", zorder=60)
        if t < T4375: texto_pop(fig, .5, .9, "3-YEAR CLIFF", t, Tlaw, size=100, color=PAPER)
        else: texto_pop(fig, .5, .9 if t < Tch else .76, "-$4,375", t, T4375, size=150, color=RED, font=MONO)
        if t > Town and t < Tch: st.text(540, 1200, "your own money: always yours", fontsize=36, color=ORANGE, fontfamily=MONO, ha="center", zorder=60, fontweight="bold")
        if falling: simbolo(st, m["arriba"], "!", t, Tleave + .6)
    canal(fig, st, t, Tch)


def s3_sfx(E):
    E.sfx += [("boing", E.T("thinking"), .5), ("thud", E.T("vesting"), .9), ("scribble", E.T("vesting") + .3, .6), ("whoosh", E.T("law"), .5),
              ("sad_trombone", E.T("leave") + .6, .5), ("thud", E.T("four thousand", "4,375"), .9), ("ding", E.T("own"), .5), ("pop", E.T("full story", "full stor"), .6)]
    for i in range(8): E.sfx.append(("coin", E.T("leave") + .7 + i * .12, .25))
    for i in range(8): E.sfx.append(("tick", E.T("law") + i * .3, .2))
    E.fx += [(E.T("vesting"), "punch", .05), (E.T("four thousand", "4,375"), "shake", 14)]


# ================================================================ SHORT 4 · 10 años tarde = la mitad
def s4(fig, t, E):
    Ttwo, T22, T32, Tran, Ts22, Ts32, Tten, Tfirst, Tch = (E.T("two people", "two"), E.T("twenty-two", "22"), E.T("thirty-two", "32"), E.T("ran"),
                                                           E.T("twenty-two", "22", n=1), E.T("thirty-two", "32", n=1), E.T("ten years", "10 years"), E.T("first"),
                                                           E.T("full story", "full stor"))
    capa(fig, [(0, "#121f2a"), (1, "#1e3240")])
    st = escenario(fig, W, H)
    # dos pistas verticales: edad 22 abajo → 65 arriba
    y0, y1 = 730, 1250
    for x, col, lab in ((330, ORANGE, "starts 22"), (750, PINK, "starts 32")):
        st.plot([x, x], [y0, y1], color=PAPER, lw=4, alpha=.4, zorder=10)
        for age in (22, 32, 45, 65):
            yy = y0 + (age - 22) / 43 * (y1 - y0); st.plot([x - 15, x + 15], [yy, yy], color=PAPER, lw=2, alpha=.5, zorder=10)
            st.text(x - 30, yy, str(age), fontsize=22, color=MID, fontfamily=MONO, ha="right", va="center", zorder=10)
        st.text(x, y0 - 80, lab, fontsize=32, color=col, fontfamily=MONO, ha="center", fontweight="bold", zorder=10)
    k = clamp((t - Tran) / max(1.5, Ts22 - Tran)); age = 22 + 43 * ease_io(k)
    ya = y0 + (age - 22) / 43 * (y1 - y0)
    WORKER.dibujar(st, 330, ya - 20, t=t, accion="saltar" if 0 < k < 1 else "respirar", escala=.9)
    late_on = age >= 32
    LATE.emocion = "panico" if late_on else "dormido"; LATE.acc = ["sudor"] if late_on else ["zzz"]
    yl = y0 + (max(age, 32) - 22) / 43 * (y1 - y0) if late_on else y0 + 10 / 43 * (y1 - y0)
    LATE.dibujar(st, 750, yl - 20, t=t, accion="saltar" if late_on and k < 1 else "respirar", escala=.9)
    if t > Ts22: grande(st, 330, 1480, f"${R['full6']['median']/1e6:.2f}M", t, Ts22, size=72, color=ORANGE)
    if t > Ts32: grande(st, 750, 1480, f"${R['late32']['median']/1000:,.0f}K", t, Ts32, size=72, color=PINK)
    if t < T22: texto_pop(fig, .5, .9, "SAME SALARY.\nSAME MATCH.", t, Ttwo, size=70, color=PAPER, font=MONO)
    elif t < Ts22: texto_pop(fig, .5, .9, "10 YEARS APART", t, T32, size=80, color=GOLD)
    if t > Tten:
        st.add_patch(mp.FancyBboxPatch((90, 300), 900, 170, boxstyle="round,pad=0,rounding_size=30", fc=RED, ec=PAPER, lw=5, zorder=70, alpha=clamp((t - Tten) / .2)))
        st.text(540, 385, "10 YEARS LATE = HALF", fontsize=44 * back((t - Tten) / .35), color=PAPER, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=71)
    st.text(540, 240, "typical career · today's dollars", fontsize=24, color=MID, fontfamily=MONO, ha="center", zorder=60, alpha=clamp((t - Ts22) / .3))
    canal(fig, st, t, Tch)


def s4_sfx(E):
    E.sfx += [("pop", E.T("two people", "two"), .6), ("ding", E.T("twenty-two", "22"), .4), ("boing", E.T("thirty-two", "32"), .5),
              ("swoosh_up", E.T("ran"), .5), ("cash", E.T("twenty-two", "22", n=1) + .2, .8), ("sad_trombone", E.T("thirty-two", "32", n=1) + .3, .45),
              ("thud", E.T("ten years", "10 years"), .9), ("pop", E.T("full story", "full stor"), .6)]
    E.fx += [(E.T("ten years", "10 years"), "shake", 14)]


ESC = {"s1_trap": (s1, s1_sfx), "s2_instant": (s2, s2_sfx), "s3_vesting": (s3, s3_sfx), "s4_late": (s4, s4_sfx)}


def escena(sid):
    E = Escena(sid); ESC[sid][1](E); return E


def render_escena(sid):
    E = escena(sid); fn = ESC[sid][0]
    out = os.path.join(HERE, "out", sid + "_v.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    fig = figura()
    for f in range(int(E.dur * FPS)):
        t = f / FPS; fig.clf(); fig.set_facecolor(BG); fn(fig, t, E); fig.canvas.draw()
        ff.stdin.write(post(Image.frombuffer("RGBA", (W, H), fig.canvas.buffer_rgba()).convert("RGB"), t, E).tobytes())
    plt.close(fig); ff.stdin.close(); ff.wait()
    total = int(E.dur * FPS) / FPS
    mx = Mezcla(total + .2)
    mx.voz(os.path.join(HERE, "audio", sid + ".wav"), 0)
    for name, ts, vol in E.sfx: mx.efecto(name, ts, vol, seed=int(ts * 10))
    mx.musica("pulso", vol=.16); wav = os.path.join(HERE, "out", sid + ".wav"); mx.guardar(wav)
    final = os.path.join(HERE, "out", sid + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", final], check=True)
    print("listo:", final, round(total, 1), "s", flush=True)
    return sid


def render(cuales):
    from multiprocessing import Pool
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    with Pool(4) as pool: pool.map(render_escena, [s for s in ESC if not cuales or s in cuales])


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "palabras": palabras()
    elif a and a[0] == "stills":
        os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
        for sid in ESC:
            if a[1:] and sid not in a[1:]: continue
            E = escena(sid)
            for frac in (.15, .35, .55, .75, .95):
                t = E.dur * frac; fig = figura(); ESC[sid][0](fig, t, E); fig.canvas.draw()
                post(Image.frombuffer("RGBA", (W, H), fig.canvas.buffer_rgba()).convert("RGB"), t, E).resize((360, 640)).save(
                    os.path.join(HERE, "out", f"{sid}_{int(frac*100)}.png"))
                plt.close(fig)
            print("ok", sid, flush=True)
    else: render(a)
