"""Shorts del vídeo 02 (Black Monday), en VERTICAL 1080x1920 y con escenas diseñadas para el formato móvil.

    python3 render_shorts.py palabras          -> palabras.json (Whisper)
    python3 render_shorts.py stills [ids]      -> out/*.png
    python3 render_shorts.py                   -> out/short1.mp4, out/short2.mp4
"""
import json, math, os, subprocess, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mp
import matplotlib.colors as mc
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE); ROOT = os.path.dirname(os.path.dirname(VID))
sys.path.insert(0, os.path.join(ROOT, "herramientas")); sys.path.insert(0, os.path.join(ROOT, "videos", "01-invest-100-a-month", "v2"))
from personajes import Personaje, escenario
from sonido import Mezcla
from render_v3 import (FPS, BG, PAPER, RED, DIM, MID, GOLD, BLUE, PURPLE, GREY, SERIF, MONO, HAND, clamp, ease, ease_io, back, lerp,
                       texto_pop, bocadillo, particulas, lapiz_circulo, chart)

W, H = 1080, 1920
GREEN = "#7FA38F"; NEON = "#ff4fa3"; CYAN = "#4fd1ff"
CAP_FONT = ImageFont.truetype(os.path.join(ROOT, "marca", "fonts", "IBMPlexMono-Medium.ttf"), 62)
SCRIPT = json.load(open(os.path.join(HERE, "script.json")))
DJ = pd.read_csv(os.path.join(VID, "data", "DJA.csv"), index_col=0, parse_dates=True)["Close"]
MARGIN = Personaje("lapiz", RED, "feliz", piernas=False, tam=.9)


# ---------------------------------------------------------------- palabras y escena
def palabras():
    from faster_whisper import WhisperModel
    m = WhisperModel("small.en", device="cpu", compute_type="int8"); out = {}
    for s in SCRIPT["scenes"]:
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(HERE, "audio", s["id"] + ".wav"), "-ac", "1", "-ar", "16000",
                              "-f", "f32le", "-"], capture_output=True).stdout
        segs, _ = m.transcribe(np.frombuffer(raw, np.float32), beam_size=1, word_timestamps=True)
        out[s["id"]] = [{"w": w.word.strip(), "a": round(float(w.start), 2), "b": round(float(w.end), 2)} for g in segs for w in g.words]
    json.dump(out, open(os.path.join(HERE, "palabras.json"), "w"), indent=0)


class Escena:
    def __init__(self, sid):
        ws, m = json.load(open(os.path.join(HERE, "palabras.json")))[sid], []
        for x in ws:
            if m and (x["w"][:1] in ",-" and len(x["w"]) > 1 or x["w"][:1] == "." and x["w"][1:2].isdigit() or x["w"][:1] == "%"):
                m[-1] = {**m[-1], "w": m[-1]["w"] + x["w"], "b": x["b"]}
            else: m.append(dict(x))
        self.sid = sid; self.w = m; self.dur = m[-1]["b"] + 0.55; self.sfx = []; self.fx = []

    def T(self, *alts, n=0, defecto=0.0):
        for a in alts:
            k = 0
            for x in self.w:
                if x["w"].lower().strip(".,!?\"'").startswith(a.lower()):
                    if k == n: return x["a"]
                    k += 1
        return defecto


# ---------------------------------------------------------------- lienzo vertical
def figura():
    return plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=BG)


def capa(fig, stops):
    ax = fig.add_axes((0, 0, 1, 1), zorder=-10); ax.axis("off"); ax.set_xlim(0, W); ax.set_ylim(0, H)
    ys = np.linspace(0, 1, 64)
    cols = np.array([mc.to_rgb(c) for _, c in stops]); pos = [p for p, _ in stops]
    img = np.stack([np.interp(ys, pos, cols[:, k]) for k in range(3)], -1)[:, None, :].repeat(2, 1)
    ax.imshow(img, extent=(0, W, 0, H), origin="lower", aspect="auto", zorder=-10)
    return ax


def pix(ax, fig, x, y):
    if not isinstance(x, (int, float, np.floating, np.integer)):
        import matplotlib.dates as mdates; x = mdates.date2num(x)
    d = ax.transData.transform((x, y)); w, h = fig.get_size_inches() * fig.dpi
    return d[0] * W / w, d[1] * H / h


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
    # subtítulos de 3 palabras, grandes, en la zona segura (encima de los botones de YouTube)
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
    st.add_patch(mp.FancyBboxPatch((W / 2 - 440 * k, 1640), 880 * k, 130 * k, boxstyle="round,pad=0,rounding_size=30", fc=RED, ec=PAPER, lw=5, zorder=88))
    st.text(W / 2, 1640 + 65 * k, "FULL STORY ON THE CHANNEL", fontsize=33 * k, color=PAPER,
            fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=89)
    MARGIN.dibujar(st, 110, 1440 + 10 * math.sin(t * 5), t=t, accion="señalar", mira=1)


# ================================================================ SHORT 1 · -22.6% en un día
def k01(fig, t, E):
    T_oct, T_fell, T_226, T_single = E.T("october"), E.T("fell"), E.T("twenty-two", "22"), E.T("single", "one")
    capa(fig, [(0, "#2a0c10"), (1, "#0c1220")])
    st = escenario(fig, W, H)
    # hoja de calendario que cae del cielo
    k = ease((t - T_oct) / .5); y = lerp(2300, 940, k)
    st.add_patch(mp.FancyBboxPatch((290, y), 500, 460, boxstyle="round,pad=0,rounding_size=24", fc=PAPER, ec=BG, lw=6, zorder=60))
    st.add_patch(mp.Rectangle((290, y + 340), 500, 120, fc=RED, zorder=61))
    st.text(540, y + 400, "OCTOBER", fontsize=52, color=PAPER, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=62)
    st.text(540, y + 190, "19", fontsize=190, color=BG, fontfamily=SERIF, ha="center", va="center", zorder=62)
    st.text(540, y + 50, "MONDAY · 1987", fontsize=34, color=RED, fontfamily=MONO, ha="center", va="center", zorder=62)
    # el suelo se abre y el inversor cae
    if t > T_fell:
        kk = ease((t - T_fell) / .6)
        st.add_patch(mp.Polygon([(380, 740), (700, 740), (620 + 60 * kk, 480), (460 - 60 * kk, 480)], fc="#050608", zorder=55))
        Personaje("bola", GOLD, "panico", ["sudor", "corbata"], semilla=300, tam=1.5).dibujar(st, 540, lerp(780, 520, kk), t=t, accion="caer")
    else:
        Personaje("bola", GOLD, "feliz", ["corbata"], semilla=300, tam=1.5).dibujar(st, 540, 780, t=t, accion="respirar")
    st.add_patch(mp.Rectangle((0, 650), W, 90, fc="#2b2f3a", zorder=54))
    texto_pop(fig, .5, .9, "-22.6%", t, T_226, size=190, color=RED, rot=-4)
    texto_pop(fig, .5, .785, "IN ONE DAY", t, T_single, size=90, color=PAPER)


def k01_sfx(E):
    E.sfx += [("whoosh", E.T("october"), .8), ("thud", E.T("october") + .45, .8), ("thunder", E.T("fell"), .7), ("thud", E.T("twenty-two", "22"), 1),
              ("boing", E.T("single", "one"), .5)]
    E.fx += [(E.T("twenty-two", "22"), "shake", 20), (E.T("twenty-two", "22"), "flash", .35)]


def k02(fig, t, E):
    T_from, T_to, T_508, T_bell = E.T("from"), E.T("seventeen", "1738"), E.T("five", "508"), E.T("bell", "closing")
    capa(fig, [(0, "#16110f"), (1, "#2a1d16")])
    st = escenario(fig, W, H)
    # pozo de ascensor: pisos = puntos del Dow
    k = ease_io((t - T_from) / max(.8, T_to - T_from + 1.0)) if t > T_from else 0
    val = lerp(2246.74, 1738.74, k)
    off = (2246.74 - val) * 1.6
    for lvl in range(1650, 2351, 50):
        y = 910 + (lvl - 2246.74) * 1.6 + off
        if -100 < y < 2000:
            st.plot([120, 960], [y, y], color="#5a463b", lw=4, zorder=40)
            st.text(80, y + 8, f"{lvl:,}", fontsize=30, color="#a08d76", fontfamily=MONO, ha="left", va="bottom", zorder=41)
    st.add_patch(mp.Rectangle((340, 0), 400, H, fc="#0d0a08", alpha=.5, zorder=42))
    # la cabina con el inversor
    st.add_patch(mp.FancyBboxPatch((370, 720), 340, 380, boxstyle="round,pad=0,rounding_size=14", fc="#3a3f4a", ec=GOLD, lw=6, zorder=60))
    st.plot([540, 540], [1100, H], color="#888", lw=4, zorder=59)
    Personaje("judia", BLUE, "panico" if t > T_from + .5 else "neutral", ["sudor", "gafas"] if t > T_from + .5 else ["gafas"], semilla=301, tam=1.6).dibujar(
        st, 540, 740, t=t, accion="temblar" if t > T_from + .5 else "respirar")
    # marcador
    st.add_patch(mp.FancyBboxPatch((190, 1520), 700, 200, boxstyle="round,pad=0,rounding_size=22", fc="#0a0a0a", ec=RED, lw=6, zorder=70))
    st.text(540, 1675, "DOW JONES", fontsize=30, color=PAPER, fontfamily=MONO, ha="center", va="center", zorder=71)
    st.text(540, 1580, f"{val:,.2f}", fontsize=92, color=RED if k > .02 else PAPER, fontfamily=MONO, ha="center", va="center", zorder=71, fontweight="bold")
    texto_pop(fig, .5, .67, "-508 POINTS", t, T_508, size=110, color=RED, rot=-3)
    if t > T_bell:  # campana de cierre
        kk = back((t - T_bell) / .3); sw = 18 * math.sin((t - T_bell) * 18) * clamp(1 - (t - T_bell) / 1.5)
        st.add_patch(mp.Wedge((940, 1130), 80 * kk, 200 + sw, 340 + sw, fc=GOLD, ec=BG, lw=4, zorder=75))
        st.text(940, 1020, "4:00 PM", fontsize=34, color=GOLD, fontfamily=MONO, ha="center", zorder=75, alpha=clamp(kk))


def k02_sfx(E):
    for k in range(18): E.sfx.append(("tick", E.T("from") + k * .13, .45))
    E.sfx += [("thud", E.T("seventeen", "1738"), .9), ("thud", E.T("five", "508"), 1), ("ding", E.T("bell", "closing"), .9),
              ("ding", E.T("bell", "closing") + .35, .6)]
    E.fx += [(E.T("five", "508"), "shake", 16)]


WORST = (DJ.pct_change().dropna() * 100).nsmallest(5)  # verificado: 1987-10-19 -22.61, 1929-10-28 -12.82, 1929-10-29 -11.73...


def k03(fig, t, E):
    T_every, T_1885, T_1929, T_128, T_bm, T_twice = E.T("every"), E.T("1885"), E.T("1929"), E.T("twelve", "12"), E.T("black"), E.T("twice")
    capa(fig, [(0, "#1d180f"), (1, "#0f1a14")])
    ax = fig.add_axes((0, 0, 1, 1), zorder=-9); ax.axis("off"); ax.set_xlim(0, W); ax.set_ylim(0, H)
    for x in range(0, W, 135):  # archivo
        for y in range(0, H, 170): ax.add_patch(mp.Rectangle((x + 10, y + 10), 115, 150, fc=["#3a301f", "#2f2719", "#44382a"][(x // 135 + y // 170) % 3], alpha=.55))
    st = escenario(fig, W, H)
    # contador de días revisados
    n = int(len(DJ) * ease((t - T_every) / 1.6)) if t > T_every else 0
    texto_pop(fig, .5, .9, f"{n:,} days checked", t, T_every, size=60, color=PAPER, font=MONO, salida=T_1929 - .1)
    texto_pop(fig, .5, .95, "since 1885", t, T_1885, size=40, color=GOLD, font=MONO, salida=T_1929 - .1)
    # ranking de los peores días, barras horizontales hacia la izquierda
    filas = [(pd.Timestamp("1929-10-28"), T_1929), (pd.Timestamp("1987-10-19"), T_bm)]
    escala = 34
    for i, (d, t0) in enumerate(filas):
        if t < t0: continue
        v = WORST[d]; y = 1150 - i * 330; k = ease((t - t0) / .6); largo = -v * escala * k
        col = GOLD if d.year == 1929 else RED
        st.add_patch(mp.FancyBboxPatch((980 - largo, y), largo, 150, boxstyle="round,pad=0,rounding_size=16", fc=col, ec=BG, lw=4, zorder=60))
        st.text(980, y + 200, f"{d:%b %d, %Y}".upper(), fontsize=34, color=PAPER, fontfamily=MONO, ha="right", zorder=61)
        st.text(980 - largo + 30, y + 75, f"{v * k:.1f}%", fontsize=58, color=BG, fontfamily=MONO, va="center", zorder=61, fontweight="bold")
        Personaje("nube", GREY if d.year == 1929 else "#3a2a2a", "enfadado", semilla=310 + i, tam=.9 if i else .65, brazos=False).dibujar(
            st, 980 - largo - 10, y + 120, t=t, accion="temblar")
    if t > T_twice:
        st.annotate("", xy=(980 - 22.61 * escala, 780), xytext=(980 - 12.82 * escala, 780),
                    arrowprops=dict(arrowstyle="<->", color=PAPER, lw=4), zorder=70)
        lapiz_circulo(st, 980 - 22.61 * escala / 2, 880, 430, 150, t, T_twice + .1, margin=MARGIN)
    texto_pop(fig, .5, .9, "ALMOST 2X WORSE", t, T_twice, size=84, color=RED, rot=-3)


def k03_sfx(E):
    for k in range(12): E.sfx.append(("tick", E.T("every") + k * .12, .35))
    E.sfx += [("thunder", E.T("1929"), .5), ("pop", E.T("twelve", "12"), .6), ("thud", E.T("black"), 1), ("scribble", E.T("twice") + .2, .7),
              ("ding", E.T("twice"), .6)]
    E.fx += [(E.T("black"), "shake", 14)]


def k04(fig, t, E):
    T_reasons, T_computer, T_protect, T_story = E.T("reasons", "biggest"), E.T("computer"), E.T("protect"), E.T("full", "story")
    capa(fig, [(0, "#0c1a24"), (1, "#14262d")])
    st = escenario(fig, W, H)
    for i in range(8):  # columnas de código
        x = 60 + i * 135
        for j in range(14): st.text(x, (j * 150 - t * 120 * (1 + i % 3)) % 2100 - 100, "SELL" if (i + j) % 3 == 0 else "0101",
                                     fontsize=24, color=CYAN if (i + j) % 3 else RED, alpha=.25, fontfamily=MONO, zorder=5)
    mal = t > T_protect + .6
    k = back((t - T_computer) / .4) if t > T_computer else 0
    if k > 0:
        Personaje("caja", "#b05050" if mal else "#9aa8a0", "enfadado" if mal else "feliz", semilla=320, tam=2.2 * k).dibujar(st, 540, 700, t=t,
                                                                                                             accion="temblar" if mal else "respirar")
        # escudo de "protección" que se agrieta
        sx, sy = 540, 1180
        st.add_patch(mp.Polygon([(sx - 150, sy + 120), (sx + 150, sy + 120), (sx + 150, sy), (sx, sy - 150), (sx - 150, sy)], fc=BLUE if not mal else "#555",
                                ec=PAPER, lw=6, zorder=60, alpha=clamp(k)))
        st.text(sx, sy + 20, "PROTECT", fontsize=40, color=BG, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=61, alpha=clamp(k))
        if mal: st.plot([sx - 40, sx + 10, sx - 20, sx + 30], [sy + 120, sy + 40, sy - 10, sy - 110], color=BG, lw=7, zorder=62)
    texto_pop(fig, .5, .9, "A COMPUTER RULE", t, T_computer, size=70, color=PAPER, salida=T_story - .1)
    canal(fig, st, t, T_story)


def k04_sfx(E):
    E.sfx += [("tick", E.T("computer"), .7), ("pop", E.T("computer") + .1, .6), ("thud", E.T("protect") + .6, .9), ("sad_trombone", E.T("protect") + .7, .4),
              ("swoosh_up", E.T("full", "story"), .8), ("ding", E.T("full", "story") + .3, .7)]
    E.fx += [(E.T("protect") + .6, "shake", 12)]


# ================================================================ SHORT 2 · la regla de seguridad
PENSION = Personaje("caja", BLUE, "feliz", ["gafas", "corbata"], semilla=330, tam=1.7)


def q01(fig, t, E):
    T_pension, T_safety, T_called, T_pi = E.T("pension"), E.T("safety"), E.T("called"), E.T("portfolio")
    capa(fig, [(0, "#2e2340"), (1, "#121b2b")])
    st = escenario(fig, W, H)
    # tienda: mostrador y vendedor
    st.add_patch(mp.Rectangle((0, 0), W, 760, fc="#3b2c22", zorder=10)); st.add_patch(mp.Rectangle((0, 740), W, 30, fc="#5a463b", zorder=11))
    st.text(540, 1180, "1987", fontsize=150, color=PAPER, alpha=.1, fontfamily=SERIF, ha="center", va="center", zorder=5)
    PENSION.dibujar(st, 300, 770, t=t, accion="saltar" if T_safety < t < T_safety + 1 else "respirar", mira=1)
    st.text(300, 720, "PENSION FUND", fontsize=26, color=PAPER, fontfamily=MONO, ha="center", va="top", zorder=12)
    vendedor = Personaje("alto", PURPLE, "chulo", ["chistera", "bigote"], semilla=331, tam=1.4)
    vendedor.dibujar(st, 800, 770, t=t, accion="señalar" if t > T_safety else "respirar", mira=-1)
    if t > T_safety:  # el escudo dorado pasa del vendedor al fondo
        k = ease_io((t - T_safety - .3) / .9); x = lerp(760, 340, k); y = lerp(1150, 1250, k) + 120 * math.sin(math.pi * k)
        st.add_patch(mp.Polygon([(x - 110, y + 90), (x + 110, y + 90), (x + 110, y), (x, y - 110), (x - 110, y)], fc=GOLD, ec=PAPER, lw=5, zorder=70))
        st.text(x, y + 10, "SAFE", fontsize=40, color=BG, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=71)
        particulas(st, 340, 1250, t, T_safety + 1.2, n=30, color=GOLD, vel=500, seed=4)
    texto_pop(fig, .5, .88, "A SAFETY RULE", t, T_safety, size=100, color=GOLD, salida=T_pi - .1)
    texto_pop(fig, .5, .88, "PORTFOLIO", t, T_pi, size=120, color=PAPER)
    texto_pop(fig, .5, .81, "INSURANCE", t, T_pi + .35, size=120, color=GOLD)


def q01_sfx(E):
    E.sfx += [("pop", E.T("pension"), .6), ("whoosh", E.T("safety") + .3, .7), ("cash", E.T("safety") + 1.2, .8), ("ding", E.T("portfolio"), .7),
              ("pop", E.T("portfolio") + .35, .6)]


def q02(fig, t, E):
    T_fell, T_computer, T_sold, T_smart = E.T("fell"), E.T("computer"), E.T("sold"), E.T("smart", "sounds")
    capa(fig, [(0, "#0f1d16"), (1, "#18281f")])
    st = escenario(fig, W, H)
    # monitor con la línea cayendo
    st.add_patch(mp.FancyBboxPatch((120, 900), 840, 620, boxstyle="round,pad=0,rounding_size=30", fc="#1d2a24", ec=PAPER, lw=8, zorder=20))
    st.add_patch(mp.Rectangle((160, 940), 760, 540, fc="#06100b", zorder=21))
    xs = np.linspace(180, 900, 60); k = clamp((t - T_fell) / 1.2) if t > T_fell else 0
    ys = 1350 - 300 * np.clip((xs - 180) / 720 - .4, 0, 1) * k * 1.6 + 18 * np.sin(xs * .05)
    st.plot(xs, ys, color=RED if k > .1 else MID, lw=8, zorder=22)
    # brazo robot que sella ventas
    if t > T_computer:
        Personaje("caja", "#9aa8a0", "neutral", semilla=340, tam=1.5).dibujar(st, 250, 660, t=t, accion="respirar")
        st.text(250, 830, "AUTO-SELL", fontsize=26, color=PAPER, fontfamily=MONO, ha="center", va="bottom", zorder=60)
    if t > T_sold:
        for i in range(int((t - T_sold) * 4) + 1):
            k2 = clamp((t - T_sold - i * .25) / .5); x = 380 + min(i, 5) * 55; y = lerp(660, 760 + (i % 3) * 40, ease(k2))
            st.add_patch(mp.Rectangle((x, y), 150, 90, fc=PAPER, ec=BG, lw=2, zorder=61, angle=(i * 13) % 20 - 10))
            st.text(x + 75, y + 45, "SELL", fontsize=30, color=RED, fontfamily=MONO, ha="center", va="center", zorder=62, fontweight="bold")
    if t > T_smart:
        PENSION.dibujar(st, 920, 640, t=t, accion="celebrar", mira=-1)
        bocadillo(st, 900, 840, "smart!", t, T_smart, E.dur, size=40)
    texto_pop(fig, .5, .9, "LIMIT THE LOSSES", t, T_computer + .4, size=84, color=PAPER, salida=T_smart - .1)
    texto_pop(fig, .5, .9, "SOUNDS SMART...", t, T_smart, size=96, color=GOLD, font=HAND)


def q02_sfx(E):
    E.sfx += [("whoosh", E.T("fell"), .5), ("tick", E.T("computer"), .7)]
    for i in range(6): E.sfx.append(("pop", E.T("sold") + i * .25, .5))
    E.sfx += [("ding", E.T("smart", "sounds"), .6)]


def q03(fig, t, E):
    T_every, T_fall, T_sell, T_lower, T_more = E.T("everyone"), E.T("falling"), E.T("selling"), E.T("lower"), E.T("more", "even")
    capa(fig, [(0, "#2a0f14"), (1, "#160c1e")])
    st = escenario(fig, W, H)
    # el bucle: tres estaciones en círculo que gira cada vez más rápido
    cx, cy, r = 540, 1010, 300
    vel = 0 if t < T_fall else (t - T_fall) * (1 + 2.2 * clamp((t - T_more) / 2))
    rot = vel * 1.2
    nodos = [("PRICES\nFALL", T_fall), ("SELL", T_sell), ("LOWER\nPRICES", T_lower)]
    th = np.linspace(0, 2 * np.pi, 200)
    if t > T_fall:
        st.plot(cx + r * np.cos(th), cy + r * np.sin(th), color=RED, lw=10, alpha=.6, zorder=30)
        for j in range(6):  # flechas viajando por el círculo
            a = -rot * 2 - j * np.pi / 3
            st.annotate("", xy=(cx + r * math.cos(a - .15), cy + r * math.sin(a - .15)), xytext=(cx + r * math.cos(a), cy + r * math.sin(a)),
                        arrowprops=dict(arrowstyle="-|>", color=PAPER, lw=5, mutation_scale=40), zorder=31)
    for i, (lab, t0) in enumerate(nodos):
        if t < t0: continue
        a = math.pi / 2 - i * 2 * math.pi / 3 - rot * .0; k = back((t - t0) / .35)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        st.add_patch(mp.Circle((x, y), 135 * k, fc=[GOLD, RED, PURPLE][i], ec=PAPER, lw=6, zorder=40))
        st.text(x, y, lab, fontsize=36 * k, color=BG, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=41, linespacing=.9)
    # robots idénticos (todos con la misma regla)
    for i in range(5):
        if t > T_every + i * .12:
            Personaje("caja", "#b05050" if t > T_more else "#9aa8a0", "enfadado" if t > T_more else "neutral", semilla=350 + i, tam=.9).dibujar(
                st, 140 + i * 200, 1510, t=t, accion="temblar" if t > T_more else "respirar")
    texto_pop(fig, .5, .9, "SAME RULE", t, T_every, size=110, color=PAPER, salida=T_fall - .1)
    texto_pop(fig, .5, .9, "A DOOM LOOP", t, T_more, size=110, color=RED, rot=-3)


def q03_sfx(E):
    for i in range(5): E.sfx.append(("pop", E.T("everyone") + i * .12, .4))
    E.sfx += [("thud", E.T("falling"), .7), ("thud", E.T("selling"), .7), ("thud", E.T("lower"), .7), ("thunder", E.T("more", "even"), .7)]
    for k in range(14): E.sfx.append(("tick", E.T("more", "even") + k * max(.08, .3 - k * .02), .4))
    E.fx += [(E.T("more", "even"), "shake", 14)]


def q04(fig, t, E):
    T_loop, T_dow, T_today, T_circuit, T_story = E.T("loop"), E.T("dow"), E.T("today"), E.T("circuit"), E.T("full", "story")
    capa(fig, [(0, "#101820"), (1, "#1c1414")])
    st = escenario(fig, W, H)
    if t < T_today - .1:  # el Dow en otoño de 1987 (datos reales)
        s = DJ["1987-08-01":"1987-11-30"]; a2 = chart(fig, (.14, .45, .78, .33))
        n = len(s) if t > T_dow else int(len(s) * .72 + len(s) * .28 * clamp((t - T_loop) / 1.0))
        a2.plot(s.index[:n], s.values[:n], color=RED, lw=6); a2.set_xlim(s.index[0], s.index[-1]); a2.set_ylim(1600, 2800)
        a2.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b")); a2.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
        a2.tick_params(labelsize=26)
        if t > T_dow:
            x, y = pix(a2, fig, pd.Timestamp("1987-10-19"), 1738.74)
            Personaje("bola", GOLD, "panico", ["sudor"], semilla=360, tam=1.0).dibujar(st, x, y - 60, t=t, accion="temblar")
            lapiz_circulo(st, x, y, 110, 90, t, T_dow + .3, margin=MARGIN)
        texto_pop(fig, .5, .9, "-22.6% IN ONE DAY", t, T_dow + .3, size=90, color=RED, rot=-3)
    else:  # panel de cortacircuitos actual
        k = back((t - T_today) / .4)
        st.add_patch(mp.FancyBboxPatch((140, 650), 800, 760, boxstyle="round,pad=0,rounding_size=30", fc="#2a2f36", ec=PAPER, lw=6, zorder=40, alpha=clamp(k)))
        st.text(540, 1330, "CIRCUIT BREAKERS", fontsize=42, color=PAPER, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=41, alpha=clamp(k))
        for i, (pct, lab) in enumerate([("-7%", "15 min pause"), ("-13%", "15 min pause"), ("-20%", "closed for the day")]):
            y = 1150 - i * 200; on = t > T_circuit + .4 + i * .4
            st.add_patch(mp.FancyBboxPatch((200, y - 60), 680, 140, boxstyle="round,pad=0,rounding_size=20", fc="#1a1e23", ec=RED if on else DIM, lw=5, zorder=42))
            st.text(250, y + 10, pct, fontsize=52, color=RED if on else PAPER, fontfamily=MONO, va="center", fontweight="bold", zorder=43)
            st.text(450, y + 10, lab, fontsize=23, color=PAPER, fontfamily=MONO, va="center", zorder=43)
            st.add_patch(mp.Circle((845, y + 10), 24, fc=RED if on else "#444", zorder=43))
        texto_pop(fig, .5, .9, "THE BRAKES", t, T_circuit, size=110, color=GOLD, salida=T_story - .1)
    canal(fig, st, t, T_story)


def q04_sfx(E):
    E.sfx += [("whoosh", E.T("loop"), .7), ("thud", E.T("dow") + .3, 1), ("scribble", E.T("dow") + .4, .6), ("swoosh_up", E.T("today"), .7)]
    for i in range(3): E.sfx.append(("tick", E.T("circuit") + .4 + i * .4, .8))
    E.sfx += [("swoosh_up", E.T("full", "story"), .8), ("ding", E.T("full", "story") + .3, .7)]
    E.fx += [(E.T("dow") + .3, "shake", 16)]


ESC = {"k01": (k01, k01_sfx), "k02": (k02, k02_sfx), "k03": (k03, k03_sfx), "k04": (k04, k04_sfx),
       "q01": (q01, q01_sfx), "q02": (q02, q02_sfx), "q03": (q03, q03_sfx), "q04": (q04, q04_sfx)}


def escena(sid):
    E = Escena(sid); ESC[sid][1](E); return E


def render_escena(sid):
    E = escena(sid); fn = ESC[sid][0]
    out = os.path.join(HERE, "out", sid + ".mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    fig = figura()
    for f in range(int(E.dur * FPS)):
        t = f / FPS; fig.clf(); fig.set_facecolor(BG); fn(fig, t, E); fig.canvas.draw()
        ff.stdin.write(post(Image.frombuffer("RGBA", (W, H), fig.canvas.buffer_rgba()).convert("RGB"), t, E).tobytes())
    plt.close(fig); ff.stdin.close(); ff.wait()
    return sid, int(E.dur * FPS) / FPS


def render(cuales):
    from multiprocessing import Pool
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    shorts = [s for s in SCRIPT["shorts"] if not cuales or s["id"] in cuales]
    ids = [x for s in shorts for x in s["scenes"]]
    with Pool(4) as pool: durs = dict(pool.map(render_escena, ids))
    for s in shorts:
        total, items = 0.0, []
        for sid in s["scenes"]: items.append((sid, total, escena(sid))); total += durs[sid]
        mx = Mezcla(total + .2)
        for sid, t0, E in items:
            mx.voz(os.path.join(HERE, "audio", sid + ".wav"), t0)
            for name, ts, vol in E.sfx: mx.efecto(name, t0 + ts, vol, seed=int(ts * 10))
            if t0 > 0: mx.efecto("whoosh", max(0, t0 - .12), .45)
        mx.musica("pulso", vol=.16); wav = os.path.join(HERE, "out", s["id"] + ".wav"); mx.guardar(wav)
        lst = os.path.join(HERE, "out", s["id"] + ".txt"); open(lst, "w").write("".join(f"file '{x}.mp4'\n" for x in s["scenes"]))
        final = os.path.join(HERE, "out", s["id"] + ".mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", final], check=True)
        print("listo:", final, round(total, 1), "s", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "palabras": palabras()
    elif a and a[0] == "stills":
        os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
        for sid in ESC:
            if a[1:] and sid not in a[1:]: continue
            E = escena(sid)
            for frac in (.3, .6, .92):
                t = E.dur * frac; fig = figura(); ESC[sid][0](fig, t, E); fig.canvas.draw()
                post(Image.frombuffer("RGBA", (W, H), fig.canvas.buffer_rgba()).convert("RGB"), t, E).resize((360, 640)).save(
                    os.path.join(HERE, "out", f"{sid}_{int(frac*100)}.png"))
                plt.close(fig)
            print("ok", sid, flush=True)
    else: render(a)
