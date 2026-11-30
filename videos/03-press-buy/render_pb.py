"""Vídeo 03 · What Really Happens When You Press 'Buy'. Escenas, decorados y personajes nuevos para este guion.

    python3 render_pb.py stills [ids] -> out/*.png
    python3 render_pb.py              -> out/press_buy.mp4   (REHACER=id1,id2 para volver a montar escenas concretas)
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
from sonido import Mezcla
import render_v3 as B
from render_v3 import (W, H, FPS, BG, PAPER, RED, DIM, MID, GOLD, BLUE, PURPLE, GREY, SERIF, MONO, HAND, clamp, ease, ease_io, back, lerp,
                       figura, texto_pop, bocadillo, particulas, lapiz_circulo, _capa, _grad, _ciudad, MARGIN, post)
GREEN = "#7FA38F"; TEAL = "#4fb3a9"; NAVY = "#0f1a2b"
S = json.load(open(os.path.join(HERE, "script.json")))["scenes"]


class Escena(B.Escena):
    def __init__(self, sid):
        ws, m = json.load(open(os.path.join(HERE, "palabras.json")))[sid], []
        for x in ws:
            x = dict(x)
            if m and (x["w"][:1] in ",-%" or x["w"][:1] == "." and x["w"][1:2].isdigit()):
                m[-1] = {**m[-1], "w": m[-1]["w"] + x["w"], "b": x["b"]}
            else: m.append(x)
        for i in range(len(m) - 2):  # "$100, and $0.01" -> "$100.01" (el transcriptor parte la cifra)
            if i + 2 < len(m) and m[i]["w"].startswith("$100") and m[i + 1]["w"] == "and" and m[i + 2]["w"].startswith("$0.01"):
                m[i] = {**m[i], "w": "$100.01" + m[i + 2]["w"][5:], "b": m[i + 2]["b"]}; del m[i + 1:i + 3]
        self.sid = sid; self.w = m; self.dur = m[-1]["b"] + 0.7; self.sfx = []; self.fx = []

    def T(self, *alts, n=0, defecto=0.0):
        for a in alts:
            try: return self.t(a, n)
            except KeyError: pass
        return defecto


def globo(st, x, y, txt, t, t0, size=24, color=PAPER, tinta=BG):
    if t < t0: return
    k = back((t - t0) / .3); w = (len(txt) * size * .86 + 50) * k; h = size * 2.2 * k
    st.add_patch(mp.FancyBboxPatch((x - w / 2, y), w, h, boxstyle="round,pad=0,rounding_size=20", fc=color, ec=tinta, lw=3, zorder=90))
    st.add_patch(mp.Polygon([(x - 16 * k, y + 2), (x + 12 * k, y + 2), (x - 24 * k, y - 30 * k)], fc=color, ec=tinta, lw=3, zorder=89))
    st.text(x, y + h / 2, txt, fontsize=size * k, color=tinta, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=92)


def velo(ax, a=.4):
    ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#0b1611", alpha=a, zorder=-8.4))


# ---------------------------------------------------------------- reparto de este vídeo
class Orden:
    """El protagonista: una orden de compra (papel azul con etiqueta BUY)."""
    def __init__(self, tam=.8, emocion="feliz"):
        self.p = Personaje("papel", BLUE, emocion, semilla=401, tam=tam)
        self.tam = tam

    def dibujar(self, st, x, y, t=0, accion="respirar", escala=1.0, mira=1):
        self.p.dibujar(st, x, y, escala=escala, t=t, accion=accion, mira=mira)
        s = self.tam * escala
        st.add_patch(mp.FancyBboxPatch((x - 34 * s, y + 150 * s), 68 * s, 30 * s, boxstyle="round,pad=0,rounding_size=6", fc=GOLD, ec=BG, lw=2, zorder=58))
        st.text(x, y + 165 * s, "BUY 1", fontsize=max(1, 15 * s), color=BG, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=59)


ORDEN = Orden()
BROKER = Personaje("caja", TEAL, "feliz", ["gafas", "corbata"], semilla=402, tam=1.0)
MAYORISTA = Personaje("alto", PURPLE, "chulo", ["chistera", "monoculo"], semilla=403, tam=1.0)
FONDO = Personaje("bola", "#3a3f4a", "chulo", ["monoculo", "maletin"], semilla=404, tam=1.3)
TU = Personaje("judia", GOLD, "feliz", ["gorra"], semilla=405, tam=.8)
ARBITRO = Personaje("papel", PAPER, "neutral", ["gafas", "pajarita"], semilla=406, tam=1.1)
CREADOR = Personaje("bola", GREEN, "chulo", ["gafas"], semilla=407, tam=.9)


def edificio(st, x, y, w, h, color, letrero, t=0, z=20):
    st.add_patch(mp.Rectangle((x, y), w, h, fc=color, ec=BG, lw=3, zorder=z))
    for i in range(int(w // 50)):
        for j in range(int((h - 90) // 60)):
            on = (i * 7 + j * 3 + int(t * 2)) % 5 != 0
            st.add_patch(mp.Rectangle((x + 18 + i * 50, y + 20 + j * 60), 26, 34, fc="#f2d27a" if on else "#1a2230", alpha=.8, zorder=z + .1))
    st.add_patch(mp.FancyBboxPatch((x + 10, y + h - 70), w - 20, 56, boxstyle="round,pad=0,rounding_size=10", fc=PAPER, ec=BG, lw=3, zorder=z + .2))
    st.text(x + w / 2, y + h - 42, letrero, fontsize=26, color=BG, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=z + .3)


def telefono(st, cx, cy, s, t, T_tap, z=40, precio="$100.00"):
    w, h = 300 * s, 560 * s
    st.add_patch(mp.FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle=f"round,pad=0,rounding_size={40 * s}", fc="#1b1f26", ec=PAPER, lw=5, zorder=z))
    st.add_patch(mp.FancyBboxPatch((cx - w / 2 + 16 * s, cy - h / 2 + 40 * s), w - 32 * s, h - 80 * s, boxstyle=f"round,pad=0,rounding_size={16 * s}", fc="#0c1218", zorder=z + .1))
    st.text(cx, cy + 190 * s, "ACME", fontsize=26 * s, color=MID, fontfamily=MONO, ha="center", zorder=z + .2)
    st.text(cx, cy + 120 * s, precio, fontsize=44 * s, color=PAPER, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=z + .2)
    xs = np.linspace(cx - 110 * s, cx + 110 * s, 40); ys = cy + 20 * s + 30 * s * np.sin(xs / 40 / s + 1) + (xs - cx) * .15
    st.plot(xs, ys, color=GREEN, lw=4, zorder=z + .2)
    pressed = T_tap <= t < T_tap + .25
    bw = (220 if not pressed else 200) * s
    st.add_patch(mp.FancyBboxPatch((cx - bw / 2, cy - 200 * s), bw, 80 * s, boxstyle=f"round,pad=0,rounding_size={30 * s}", fc=GREEN if not pressed else "#5d8a72", ec=PAPER, lw=3, zorder=z + .3))
    st.text(cx, cy - 160 * s, "BUY", fontsize=34 * s, color=BG, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=z + .4)
    if T_tap - .6 < t < T_tap + .5:  # dedo
        k = ease((t - T_tap + .6) / .6); fy = lerp(cy - 420 * s, cy - 170 * s, k) if t < T_tap else cy - 170 * s - (t - T_tap) * 200
        st.add_patch(mp.FancyBboxPatch((cx + 20 * s, fy - 160 * s), 60 * s, 170 * s, boxstyle=f"round,pad=0,rounding_size={30 * s}", fc="#e8b98f", ec=BG, lw=3, zorder=z + 1))


def sello(st, x, y, txt, t, t0, color=RED, size=40, rot=-8, z=90):
    if t < t0: return
    k = back((t - t0) / .3); w = len(txt) * size * .72 + 40
    st.add_patch(mp.FancyBboxPatch((x - w * k / 2, y - 40 * k), w * k, 80 * k, boxstyle="round,pad=0,rounding_size=10", fc="none", ec=color, lw=6, zorder=z,
                                   transform=matplotlib.transforms.Affine2D().rotate_deg_around(x, y, rot) + st.transData))
    st.text(x, y, txt, fontsize=size * k, color=color, fontfamily=MONO, ha="center", va="center", fontweight="bold", rotation=rot, zorder=z)


def ruta(st, t, activa, x0=200, x1=1720, y=240, labels=("BROKER", "WHOLESALER", "PRICE CHECK", "CLEARING")):
    """Mapa del viaje de la orden, se reutiliza como hilo dentro de ESTE vídeo."""
    st.plot([x0, x1], [y, y], color=PAPER, lw=4, ls=(0, (6, 8)), alpha=.6, zorder=30)
    for i, lab in enumerate(labels):
        x = x0 + (x1 - x0) * (i + .5) / len(labels); on = i == activa
        st.add_patch(mp.Circle((x, y), 26 if on else 18, fc=GOLD if on else DIM, ec=PAPER, lw=3, zorder=31))
        st.text(x, y - 60, lab, fontsize=22, color=GOLD if on else MID, fontfamily=MONO, ha="center", zorder=31, fontweight="bold" if on else "normal")


# ================================================================ 1. el botón
def p01(fig, t, E, fx):
    T_tap, T_sec, T_feels, T_didnt, T_follow = E.T("tap"), E.T("second"), E.T("feels"), E.T("didn't", "didn"), E.T("follow")
    ax = _capa(fig); _grad(ax, [(0, "#0c1420"), (1, "#1b2a3d")]); _ciudad(ax, 0, "#141c2a", t, escala=1.3, seed=41, z=-9.2); velo(ax, .35)
    st = escenario(fig)
    zo = ease_io((t - T_follow) / 1.0)
    telefono(st, lerp(960, 420, zo), lerp(560, 600, zo), lerp(1.3, .9, zo), t, T_tap)
    if t > T_tap + .1:  # la orden sale del teléfono
        k = ease((t - T_tap - .1) / .7)
        ox = lerp(960, 1450, k) if t < T_follow else lerp(1450, 760, zo)
        ORDEN.dibujar(st, ox + 10 * math.sin(t * 3), lerp(500, 420, k) if t < T_follow else lerp(420, 280, zo), t=t, accion="saltar" if t < T_tap + 1.5 else "andar" if t > T_follow else "respirar", escala=1.2)
    texto_pop(fig, .78, .85, "< 1 second", t, T_sec, size=70, color=GOLD, font=MONO, salida=T_feels - .1)
    if T_feels < t < T_follow:  # la bolsa que crees
        k = ease((t - T_feels) / .5)
        st.add_patch(mp.Rectangle((1250, 620), 520 * k, 330, fc="#2a3446", ec=PAPER, lw=4, zorder=20, alpha=clamp(k)))
        for i in range(5): st.add_patch(mp.Rectangle((1280 + i * 100, 640), 60 * k, 230, fc="#3d4a60", zorder=20.5))
        st.add_patch(mp.Polygon([(1230, 950), (1790, 950), (1510, 1040)], fc="#2a3446", ec=PAPER, lw=4, zorder=20, alpha=clamp(k)))
        st.text(1510, 985, "STOCK EXCHANGE", fontsize=26 * k, color=PAPER, fontfamily=MONO, ha="center", va="center", zorder=21)
        if t > T_didnt:
            st.plot([1240, 1780], [630, 1030], color=RED, lw=14, zorder=22); st.plot([1240, 1780], [1030, 630], color=RED, lw=14, zorder=22)
    texto_pop(fig, .5, .87, "MOST OF THE TIME, NOT THERE", t, T_didnt + .2, size=80, color=RED, salida=T_follow - .1, rot=-2)
    if t > T_follow: ruta(st, t, -1, x0=700)
    texto_pop(fig, .62, .87, "FOLLOW ONE ORDER", t, T_follow + .2, size=96, color=PAPER)


def p01_sfx(E):
    E.sfx += [("tick", E.T("tap"), 1), ("swoosh_up", E.T("tap") + .1, .7), ("pop", E.T("second"), .6), ("whoosh", E.T("feels"), .6),
              ("thud", E.T("didn't", "didn"), 1), ("whoosh", E.T("follow"), .7), ("ding", E.T("follow") + .3, .6)]
    E.fx += [(E.T("tap"), "punch", .04), (E.T("didn't", "didn"), "shake", 12)]


# ================================================================ 2. el bróker a cero comisiones
def p02(fig, t, E, fx):
    T_meet, T_share, T_first, T_zero, T_how = E.T("meet"), E.T("share"), E.T("first"), E.T("zero"), E.T("how")
    ax = _capa(fig); _grad(ax, [(0, "#16202e"), (1, "#2c3d4f")]); _ciudad(ax, 140, "#1d2838", t, escala=.9, seed=42, z=-9.2); velo(ax, .25)
    ax.add_patch(mp.Rectangle((0, 0), W, 220, fc="#3a3f48", zorder=-8))
    st = escenario(fig)
    edificio(st, 1180, 220, 520, 520, "#24415a", "YOUR BROKER", t)
    k = ease_io((t - T_first) / 2.2)
    ORDEN.dibujar(st, lerp(420, 1060, k), 220, t=t, accion="andar" if 0 < k < 1 else "respirar", escala=1.6 if t < T_first else lerp(1.6, 1.2, k))
    if T_share - .2 < t < T_first + .3:  # ficha técnica de la orden
        a = clamp((t - T_share + .2) / .3) * clamp((T_first + .3 - t) / .3)
        st.add_patch(mp.FancyBboxPatch((560, 520), 520, 300, boxstyle="round,pad=0,rounding_size=20", fc=PAPER, ec=BG, lw=4, zorder=60, alpha=a))
        for i, line in enumerate(["1 share", "$100 stock", "market order", "Tuesday, 10:31 AM"]):
            st.text(600, 770 - i * 62, ("› " if i else "") + line, fontsize=30, color=BG, fontfamily=MONO, va="center", zorder=61, alpha=a)
    if t > T_zero:  # cartel luminoso $0
        on = int((t - T_zero) * 4) % 2 == 0 or t > T_zero + 1.5
        st.add_patch(mp.FancyBboxPatch((1230, 760), 420, 150, boxstyle="round,pad=0,rounding_size=20", fc="#0a0a0a", ec=GOLD if on else DIM, lw=6, zorder=40))
        st.text(1440, 860, "$0", fontsize=56, color=GOLD if on else DIM, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=41)
        st.text(1440, 795, "COMMISSION", fontsize=24, color=GOLD if on else DIM, fontfamily=MONO, ha="center", va="center", zorder=41)
    if t > T_how:
        BROKER.dibujar(st, 1440, 220, t=t, accion="temblar", escala=1.2)
        st.text(1600, 520, "?", fontsize=160, color=GOLD, fontfamily=SERIF, ha="center", va="center", zorder=70, alpha=clamp((t - T_how) / .3))
    texto_pop(fig, .5, .9, "MEET THE ORDER", t, T_meet, size=90, color=PAPER, salida=T_zero - .1)
    texto_pop(fig, .4, .9, "SO HOW DOES IT GET PAID?", t, T_how, size=84, color=GOLD, rot=-2)


def p02_sfx(E):
    E.sfx += [("pop", E.T("meet"), .6), ("scribble", E.T("share"), .5), ("whoosh", E.T("first"), .5), ("ding", E.T("zero"), .7), ("boing", E.T("how"), .6)]


# ================================================================ 3. tu orden se vende
def p03(fig, t, E, fx):
    T_sold, T_whole, T_pays, T_pfof, T_sec, T_90, T_exch = (E.T("sold"), E.T("wholesaler"), E.T("pays"), E.T("payment"), E.T("sec"), E.T("90"),
                                                            E.T("exchange"))
    ax = _capa(fig); ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#1c1726", zorder=-10))
    for i in range(12): ax.add_patch(mp.Rectangle((i * 170, 0), 150, H, fc="#221c2e", zorder=-9.8))
    st = escenario(fig)
    if t < T_sec - .2:  # la subasta
        st.add_patch(mp.Rectangle((0, 0), W, 230, fc="#2e2638", zorder=10))
        BROKER.dibujar(st, 520, 230, t=t, accion="señalar" if t > T_whole else "respirar", escala=1.3)
        if t > T_whole - .3:
            MAYORISTA.dibujar(st, 1400, 230, t=t, accion="saludar" if t < T_pays else "celebrar", escala=1.3 * ease((t - T_whole + .3) / .4), mira=-1)
            st.text(1400, 205, "WHOLESALER", fontsize=24, color=PURPLE, fontfamily=MONO, ha="center", va="top", zorder=12)
        st.text(520, 205, "BROKER", fontsize=24, color=TEAL, fontfamily=MONO, ha="center", va="top", zorder=12)
        k = ease_io((t - T_whole) / 1.0) if t > T_whole else 0
        ORDEN.dibujar(st, lerp(700, 1200, k), 230 + 220 * math.sin(math.pi * k), t=t, accion="saltar" if 0 < k < 1 else "respirar", escala=1.1)
        if t > T_pays:  # monedas de vuelta
            for i in range(8):
                kk = clamp((t - T_pays - i * .12) / .8)
                if 0 < kk < 1: st.add_patch(mp.Circle((lerp(1300, 600, kk), 400 + 200 * math.sin(math.pi * kk)), 22, fc=GOLD, ec=BG, lw=2, zorder=60))
        sello(st, 960, 760, "SOLD", t, T_sold, size=56)
        texto_pop(fig, .5, .87, "PAYMENT FOR ORDER FLOW", t, T_pfof, size=86, color=GOLD, salida=T_sec - .3)
    else:  # 100 órdenes: adónde van
        k0 = ease((t - T_sec + .2) / .5)
        edificio(st, 1180, 520, 330, 420, "#3a2a50", "WHOLESALERS", t, z=20)
        edificio(st, 1560, 520, 280, 300, "#24415a", "EXCHANGE", t, z=20)
        rng = np.random.default_rng(3)
        for i in range(100):
            r, c = divmod(i, 10); x0, y0 = 140 + c * 72, 860 - r * 68
            dest_ex = i >= 91  # "más del 90%" → dibujamos 91 frente a 9 (ilustrativo)
            kk = ease((t - T_90 - (i % 25) * .03) / .9) if t > T_90 else 0
            tx, ty = (1700 + rng.uniform(-80, 80), 560 + rng.uniform(0, 60)) if dest_ex else (1345 + rng.uniform(-120, 120), 560 + rng.uniform(0, 120))
            x, y = lerp(x0, tx, kk), lerp(y0, ty, kk)
            st.add_patch(mp.Rectangle((x - 18, y - 22), 36 * k0, 44 * k0, fc=BLUE if not dest_ex else PAPER, ec=BG, lw=1.5, zorder=50))
        texto_pop(fig, .33, .9, "100 orders from regular investors", t, T_sec, size=36, color=PAPER, font=MONO, salida=T_90 - .1)
        texto_pop(fig, .3, .86, "MORE THAN 90%", t, T_90, size=88, color=PURPLE, rot=-3)
        texto_pop(fig, .3, .77, "went to a small group of firms", t, T_90 + .5, size=44, color=PAPER, font=MONO)
        texto_pop(fig, .87, .14, "not the exchange", t, T_exch, size=48, color=RED, font=HAND)
        st.text(60, 40, "Source: SEC Order Competition Rule proposal, 2022 (marketable orders, NMS stocks)", fontsize=18, color=MID, fontfamily=MONO, zorder=70, alpha=k0)


def p03_sfx(E):
    E.sfx += [("thud", E.T("sold"), .9), ("whoosh", E.T("wholesaler"), .6)]
    for i in range(8): E.sfx.append(("coin", E.T("pays") + i * .12, .5))
    E.sfx += [("ding", E.T("payment"), .6), ("swoosh_up", E.T("sec"), .6), ("whoosh", E.T("90"), .8), ("thud", E.T("90") + .1, .8), ("pop", E.T("exchange"), .6)]
    E.fx += [(E.T("sold"), "shake", 10), (E.T("90"), "punch", .05)]


# ================================================================ 4. por qué pagan: el cliente más seguro
def p04(fig, t, E, fx):
    T_why, T_safest, T_hedge, T_one, T_risk, T_slice = E.T("why"), E.T("safest"), E.T("hedge"), E.T("buying", "one"), E.T("risk"), E.T("slice")
    ax = _capa(fig); _grad(ax, [(0, "#14241c"), (1, "#20362b")])
    for x in range(0, W, 80): ax.plot([x, x], [0, H], color="#1a3327", lw=1.5, zorder=-9.5)
    st = escenario(fig)
    st.add_patch(mp.Rectangle((0, 0), W, 250, fc="#18261f", zorder=10))
    # el mayorista en el centro, con una balanza de riesgo
    MAYORISTA.dibujar(st, 960, 250, t=t, accion="respirar" if t < T_slice else "celebrar", escala=1.2)
    if t > T_hedge - .2:
        k = ease((t - T_hedge + .2) / .4)
        FONDO.dibujar(st, 420, 250, t=t, accion="respirar", escala=1.3 * k)
        st.text(420, 220, "HEDGE FUND", fontsize=24, color=PAPER, fontfamily=MONO, ha="center", va="top", zorder=12)
        globo(st, 420, 560, "I know something", t, T_hedge + .4) if t < T_risk else None
    if t > T_one - .2:
        k = ease((t - T_one + .2) / .4)
        TU.dibujar(st, 1500, 250, t=t, accion="saludar", escala=1.3 * k, mira=-1)
        st.text(1500, 220, "YOU · 1 share", fontsize=24, color=PAPER, fontfamily=MONO, ha="center", va="top", zorder=12)
    if t > T_risk - .2:  # medidores de riesgo
        for cx, nivel, col in ((420, .92, RED), (1500, .12, GREEN)):
            k = ease((t - T_risk + .2) / .8)
            st.add_patch(mp.Wedge((cx, 740), 150, 0, 180, width=30, fc=DIM, zorder=40))
            st.add_patch(mp.Wedge((cx, 740), 150, 180 - 180 * nivel * k, 180, width=30, fc=col, zorder=41))
            st.text(cx, 700, "RISK", fontsize=26, color=PAPER, fontfamily=MONO, ha="center", zorder=42)
    if t > T_slice:  # tarta con una porción minúscula
        k = back((t - T_slice) / .4)
        st.add_patch(mp.Circle((960, 740), 110 * k, fc=PAPER, ec=BG, lw=3, zorder=50))
        st.add_patch(mp.Wedge((978, 746), 122 * k, 78, 96, fc=GOLD, ec=BG, lw=2, zorder=51))
    texto_pop(fig, .5, .9, "WHY PAY FOR IT?", t, T_why, size=90, color=PAPER, salida=T_safest - .1)
    texto_pop(fig, .5, .9, "THE SAFEST CUSTOMER", t, T_safest, size=96, color=GOLD, rot=-2, salida=T_slice - .1)
    texto_pop(fig, .5, .9, "A TINY SLICE", t, T_slice, size=96, color=GOLD)


def p04_sfx(E):
    E.sfx += [("boing", E.T("why"), .5), ("ding", E.T("safest"), .6), ("pop", E.T("hedge"), .6), ("pop", E.T("buying", "one"), .6), ("tick", E.T("risk"), .6),
              ("coin", E.T("slice"), .8)]


# ================================================================ 5. el spread
def p05(fig, t, E, fx):
    T_spread, T_two, T_buyers, T_sellers, T_99, T_gap, T_ex, T_makers = (E.T("spread"), E.T("two"), E.T("buyers"), E.T("sellers"), E.T("99", "$99", "ninety"),
                                                                       E.T("2", "two", n=1), E.T("example"), E.T("makers", "market"))
    ax = _capa(fig); ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#111821", zorder=-10))
    for i in range(30): ax.add_patch(mp.Rectangle((i * 66, 0), 4, H, fc="#18222e", zorder=-9.8))
    st = escenario(fig)
    st.add_patch(mp.Rectangle((0, 0), W, 230, fc="#1a2430", zorder=10))
    # dos marcadores: BID y ASK que se separan
    sep = ease((t - T_gap) / .6) if t > T_gap else 0
    for lado, x, lab, precio, col, tt in ((-1, 560, "BUYERS PAY", "$99.99", GREEN, T_buyers), (1, 1360, "SELLERS ACCEPT", "$100.01", RED, T_sellers)):
        if t < tt - .2: continue
        k = back((t - tt + .2) / .35); xx = x + lado * 80 * sep
        st.add_patch(mp.FancyBboxPatch((xx - 230 * k, 560), 460 * k, 260 * k, boxstyle="round,pad=0,rounding_size=24", fc="#0a0a0a", ec=col, lw=6, zorder=40))
        st.text(xx, 760, lab, fontsize=28 * k, color=col, fontfamily=MONO, ha="center", va="center", zorder=41)
        if t > T_99 - .1: st.text(xx, 650, precio, fontsize=72 * k, color=PAPER, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=41)
    if t > T_gap:  # el hueco y el creador de mercado viviendo en él
        k = ease((t - T_gap) / .5)
        st.annotate("", xy=(1110 + 80 * sep, 500), xytext=(810 - 80 * sep, 500), arrowprops=dict(arrowstyle="<->", color=GOLD, lw=5), zorder=50)
        st.text(960, 430, "2 CENTS", fontsize=40 * k, color=GOLD, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=51)
        CREADOR.dibujar(st, 960, 230, t=t, accion="celebrar" if t > T_makers else "respirar", escala=1.2 * k)
        particulas(st, 960, 330, t, T_makers, n=30, color=GOLD, vel=500, seed=5, simbolo="¢")
    texto_pop(fig, .5, .9, "THE SPREAD", t, T_spread, size=110, color=GOLD, salida=T_makers - .1)
    texto_pop(fig, .5, .9, "WHERE MARKET MAKERS LIVE", t, T_makers, size=86, color=GOLD, rot=-2)
    sello(st, 1700, 960, "EXAMPLE", t, T_ex, color=MID, size=30, rot=8)
    if t > T_two - .2 and t < T_buyers: st.text(960, 700, "2 PRICES", fontsize=90, color=PAPER, fontfamily=SERIF, ha="center", va="center", zorder=60,
                                                 alpha=clamp((t - T_two + .2) / .3))


def p05_sfx(E):
    E.sfx += [("ding", E.T("spread"), .6), ("pop", E.T("buyers"), .6), ("pop", E.T("sellers"), .6), ("tick", E.T("99", "$99", "ninety"), .7),
              ("swoosh_up", E.T("2", "two", n=1), .6), ("thud", E.T("example"), .5), ("cash", E.T("makers", "market"), .8)]


# ================================================================ 6. la regla que vigila: NBBO
def p06(fig, t, E, fx):
    T_rule, T_reg, T_worse, T_best, T_nbbo, T_fill, T_frac, T_impr = (E.T("rule"), E.T("regulation"), E.T("worse"), E.T("best"), E.T("nbbo", "n"),
                                                                     E.T("wholesalers"), E.T("fraction"), E.T("improvement"))
    ax = _capa(fig); _grad(ax, [(0, "#1a1f14"), (1, "#2c3320")]); velo(ax, .2)
    st = escenario(fig)
    st.add_patch(mp.Rectangle((0, 0), W, 230, fc="#22281a", zorder=10))
    ARBITRO.dibujar(st, 260, 230, t=t, accion="señalar" if t > T_worse else "respirar", escala=1.3)
    st.text(260, 205, "REG NMS", fontsize=24, color=PAPER, fontfamily=MONO, ha="center", va="top", zorder=12)
    if t > T_rule:  # silbato
        st.add_patch(mp.Circle((330, 480), 14, fc=GOLD, ec=BG, lw=2, zorder=60))
    # tablero de cotizaciones de varias bolsas (ilustrativo)
    quotes = [("EXCHANGE A", "$100.03"), ("EXCHANGE B", "$100.01"), ("EXCHANGE C", "$100.02"), ("EXCHANGE D", "$100.04")]
    if t > T_reg:
        k = ease((t - T_reg) / .5)
        st.add_patch(mp.FancyBboxPatch((620, 280), 760, 560, boxstyle="round,pad=0,rounding_size=24", fc="#0a0a0a", ec=PAPER, lw=4, zorder=30, alpha=k))
        st.text(1000, 790, "OFFERS TO SELL", fontsize=28, color=PAPER, fontfamily=MONO, ha="center", va="center", zorder=31, alpha=k)
        for i, (ex, q) in enumerate(quotes):
            best = q == "$100.01" and t > T_best
            y = 690 - i * 105
            st.add_patch(mp.FancyBboxPatch((660, y - 40), 680, 82, boxstyle="round,pad=0,rounding_size=14", fc="#1b2318" if not best else "#3a3216",
                                           ec=GOLD if best else DIM, lw=4, zorder=31, alpha=k))
            st.text(700, y, ex, fontsize=28, color=PAPER, fontfamily=MONO, va="center", zorder=32, alpha=k)
            st.text(1300, y, q, fontsize=34, color=GOLD if best else PAPER, fontfamily=MONO, va="center", ha="right", fontweight="bold", zorder=32, alpha=k)
        st.text(1000, 250, "illustrative quotes", fontsize=20, color=MID, fontfamily=MONO, ha="center", zorder=31, alpha=k)
    if t > T_nbbo: lapiz_circulo(st, 1000, 585, 380, 60, t, T_nbbo, margin=MARGIN)
    if t > T_fill:
        ORDEN.dibujar(st, 1640, 230, t=t, accion="celebrar" if t > T_impr else "respirar", escala=1.4)
        if t > T_frac:
            k = back((t - T_frac) / .35)
            st.add_patch(mp.FancyBboxPatch((1460, 600), 380 * k, 130 * k, boxstyle="round,pad=0,rounding_size=20", fc=PAPER, ec=BG, lw=4, zorder=60))
            st.text(1650, 665, "$100.0099", fontsize=40 * k, color=BG, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=61)
    texto_pop(fig, .5, .9, "NEVER WORSE THAN THE BEST QUOTE", t, T_worse, size=72, color=PAPER, salida=T_nbbo - .1)
    texto_pop(fig, .5, .9, "THE NBBO", t, T_nbbo, size=120, color=GOLD, salida=T_impr - .1)
    texto_pop(fig, .5, .9, "\"PRICE IMPROVEMENT\"", t, T_impr, size=96, color=GOLD, rot=-2)


def p06_sfx(E):
    E.sfx += [("tick", E.T("rule"), .8), ("ding", E.T("rule") + .15, .6), ("whoosh", E.T("regulation"), .6), ("pop", E.T("best"), .7), ("scribble", E.T("nbbo", "n"), .7),
              ("pop", E.T("fraction"), .6), ("cash", E.T("improvement"), .7)]


# ================================================================ 7. ahora mismo: la SEC quiere quitar la regla
def p07(fig, t, E, fx):
    T_now, T_june, T_611, T_20, T_sup, T_crit, T_floor, T_prop = (E.T("now"), E.T("june"), E.T("611", "rule", n=0), E.T("20", "twenty"), E.T("supporters"),
                                                                 E.T("critics"), E.T("floor"), E.T("proposal"))
    ax = _capa(fig); _grad(ax, [(0, "#1d1414"), (1, "#2a1f2e")]); velo(ax, .15)
    st = escenario(fig)
    st.add_patch(mp.Rectangle((0, 0), W, 220, fc="#241a26", zorder=10))
    # el documento RULE 611 con 20 años, a punto de romperse
    if t < T_sup - .1:
        k = back((t - T_now - .3) / .4) if t > T_now + .3 else 0
        st.add_patch(mp.FancyBboxPatch((760, 260), 400 * k, 520 * k, boxstyle="round,pad=0,rounding_size=12", fc=PAPER, ec=BG, lw=4, zorder=40))
        if k > .5:
            st.text(960, 700, "RULE 611", fontsize=44, color=BG, fontfamily=SERIF, ha="center", va="center", zorder=41)
            st.text(960, 640, "order protection", fontsize=24, color=BG, fontfamily=MONO, ha="center", va="center", zorder=41)
            for i in range(6): st.plot([810, 1110], [580 - i * 45, 580 - i * 45], color="#b9ae99", lw=3, zorder=41)
            if t > T_20: st.text(960, 310, "since 2005", fontsize=28, color=RED, fontfamily=MONO, ha="center", zorder=41)
        if t > T_611:  # tijeras de la SEC
            x = lerp(1500, 1180, ease((t - T_611) / .8))
            st.add_patch(mp.Circle((x + 60, 560), 34, fc="none", ec=GREY, lw=10, zorder=50)); st.add_patch(mp.Circle((x + 60, 460), 34, fc="none", ec=GREY, lw=10, zorder=50))
            st.plot([x + 40, x - 140], [540, 500], color="#c0c6c8", lw=12, zorder=50); st.plot([x + 40, x - 140], [480, 520], color="#c0c6c8", lw=12, zorder=50)
            st.text(x + 160, 510, "SEC", fontsize=34, color=PAPER, fontfamily=MONO, va="center", fontweight="bold", zorder=50)
        texto_pop(fig, .5, .9, "HAPPENING RIGHT NOW", t, T_now, size=90, color=RED, salida=T_june - .1, rot=-2)
        texto_pop(fig, .5, .9, "JUNE 2026: PROPOSAL TO SCRAP IT", t, T_june + .3, size=76, color=PAPER)
    else:  # dos bandos
        k = ease((t - T_sup + .1) / .4)
        BROKER.dibujar(st, 480, 220, t=t, accion="señalar", escala=1.2 * k)
        globo(st, 480, 520, "Best execution still applies", t, T_sup + .3, color=GREEN)
        if t > T_crit - .1:
            Personaje("judia", RED, "enfadado", ["corbata"], semilla=410, tam=1.0).dibujar(st, 1420, 220, t=t, accion="señalar", mira=-1)
            Personaje("judia", "#c06060", "enfadado", ["gafas"], semilla=411, tam=.9).dibujar(st, 1560, 220, t=t, accion="respirar", mira=-1)
            globo(st, 1440, 520, "A floor for small investors", t, T_crit + .3, color=RED, tinta=PAPER)
            st.text(1490, 195, "critics incl. U.S. senators", fontsize=20, color=PAPER, fontfamily=MONO, ha="center", va="top", zorder=12)
        if t > T_floor:  # el suelo
            st.add_patch(mp.Rectangle((1100, 210), 700, 20, fc=GOLD, zorder=11))
        sello(st, 960, 800, "STILL ONLY A PROPOSAL", t, T_prop, color=GOLD, size=44, rot=-4)
        texto_pop(fig, .5, .62, "as of Nov 2026 · SEC Release 34-105655", t, T_prop + .3, size=24, color=PAPER, font=MONO)


def p07_sfx(E):
    E.sfx += [("thud", E.T("now"), .7), ("pop", E.T("june"), .6), ("scribble", E.T("611", "rule"), .4), ("whoosh", E.T("611", "rule") + .2, .7),
              ("ding", E.T("supporters"), .5), ("thunder", E.T("critics"), .4), ("thud", E.T("proposal"), .9)]
    E.fx += [(E.T("proposal"), "punch", .05)]


# ================================================================ 8. la liquidación T+1
def p08(fig, t, E, fx):
    T_back, T_milli, T_yet, T_swap, T_clear, T_may, T_two, T_three = (E.T("back"), E.T("milliseconds"), E.T("yet"), E.T("swap"), E.T("clearing"), E.T("may"),
                                                                     E.T("two"), E.T("three"))
    ax = _capa(fig); ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#1a1e24", zorder=-10))
    for i in range(0, W, 120): ax.add_patch(mp.Rectangle((i, 0), 6, H, fc="#22272f", zorder=-9.8))
    st = escenario(fig)
    if t < T_may - .2:
        st.add_patch(mp.Rectangle((0, 0), W, 230, fc="#262b33", zorder=10))
        ruta(st, t, 3, y=980)
        edificio(st, 760, 230, 400, 440, "#3b3326", "CLEARING HOUSE", t)
        k = ease_io((t - T_swap) / 1.6) if t > T_swap else 0
        ORDEN.dibujar(st, lerp(420, 1500, k), 230, t=t, accion="andar" if 0 < k < 1 else "respirar", escala=1.2)
        Personaje("moneda", GOLD, "feliz", semilla=420, tam=.9, brazos=False).dibujar(st, lerp(1500, 420, k), 230, t=t, accion="andar" if 0 < k < 1 else "respirar")
        texto_pop(fig, .5, .78, "TRADE: MILLISECONDS", t, T_milli, size=80, color=PAPER, salida=T_yet - .1)
        texto_pop(fig, .5, .78, "...NOT YOURS YET", t, T_yet, size=80, color=GOLD, salida=T_clear - .1)
    else:  # el calendario que encoge
        era = [("before 2017", "T+3", 3, T_three), ("2017", "T+2", 2, T_two), ("since May 28, 2024", "T+1", 1, T_may)]
        for i, (lab, tt, dias, t0) in enumerate(era):
            if t < t0 - .2: continue
            k = back((t - t0 + .2) / .35); y = 720 - i * 220
            st.text(260, y + 50, tt, fontsize=64 * k, color=GOLD if dias == 1 else PAPER, fontfamily=SERIF, ha="center", va="center", zorder=40)
            st.text(260, y - 15, lab, fontsize=22, color=MID, fontfamily=MONO, ha="center", va="center", zorder=40)
            for d in range(dias):
                st.add_patch(mp.FancyBboxPatch((460 + d * 300, y - 30), 260 * k, 140, boxstyle="round,pad=0,rounding_size=14", fc=PAPER if dias > 1 else GOLD,
                                               ec=BG, lw=3, zorder=40))
                st.text(460 + d * 300 + 130, y + 40, f"DAY {d + 1}", fontsize=30 * k, color=BG, fontfamily=MONO, ha="center", va="center", zorder=41)
        texto_pop(fig, .5, .9, "SETTLEMENT", t, T_may - .2, size=100, color=PAPER)


def p08_sfx(E):
    E.sfx += [("whoosh", E.T("back"), .6), ("tick", E.T("milliseconds"), .7), ("boing", E.T("yet"), .5), ("swoosh_up", E.T("swap"), .6), ("pop", E.T("may"), .7),
              ("pop", E.T("two"), .6), ("pop", E.T("three"), .6)]


# ================================================================ 9. Taiwán: menos del 1%
def p09(fig, t, E, fx):
    T_works, T_real, T_all, T_taiwan, T_15, T_less = E.T("works"), E.T("real"), E.T("day"), E.T("taiwan"), E.T("15", "fifteen"), E.T("less")
    ax = _capa(fig); _grad(ax, [(0, "#101a24"), (1, "#1f2b3a")]); velo(ax, .1)
    st = escenario(fig)
    if t < T_taiwan - .2:
        TU.dibujar(st, 960, 180, t=t, accion="saltar" if t > T_all else "respirar", escala=2.0)
        if t > T_all:  # flechas arriba y abajo frenéticas
            for i in range(10):
                x = 300 + i * 140; up = (i + int(t * 6)) % 2 == 0
                st.annotate("", xy=(x, 760 if up else 520), xytext=(x, 520 if up else 760), arrowprops=dict(arrowstyle="-|>", color=GREEN if up else RED, lw=5,
                                                                                                         mutation_scale=40), zorder=40)
        texto_pop(fig, .5, .9, "THE REAL QUESTION", t, T_real, size=96, color=GOLD, salida=T_all - .1)
        texto_pop(fig, .5, .9, "TRADING ALL DAY?", t, T_all + .2, size=96, color=PAPER)
    else:  # 100 traders: menos de 1 gana
        for i in range(100):
            r, c = divmod(i, 20); x, y = 230 + c * 74, 640 - r * 110
            gana = i == 57 and t > T_less
            k = ease((t - T_taiwan + .2 - i * .008) / .3)
            if k <= 0: continue
            col = GOLD if gana else (GREY if t > T_less + .3 else BLUE)
            Personaje("judia", col, "feliz" if gana or t < T_less else "triste", semilla=500 + i, tam=.42 * k).dibujar(st, x, y, t=t, accion="celebrar" if gana else "respirar")
        if t > T_less + .3: lapiz_circulo(st, 230 + 17 * 74, 640 - 2 * 110 + 30, 55, 60, t, T_less + .4, margin=MARGIN)
        texto_pop(fig, .5, .9, "TAIWAN · 15 YEARS OF DAY TRADERS", t, T_taiwan, size=66, color=PAPER, salida=T_less - .1)
        texto_pop(fig, .5, .9, "LESS THAN 1%", t, T_less, size=120, color=GOLD, rot=-2)
        texto_pop(fig, .5, .82, "reliably made money after fees", t, T_less + .6, size=40, color=PAPER, font=MONO)
        st.text(60, 40, "Barber, Lee, Liu & Odean, Journal of Financial Markets (2014)", fontsize=18, color=MID, fontfamily=MONO, zorder=70)


def p09_sfx(E):
    E.sfx += [("ding", E.T("real"), .6), ("whoosh", E.T("day"), .6)]
    for k in range(8): E.sfx.append(("tick", E.T("day") + .2 + k * .2, .3))
    E.sfx += [("swoosh_up", E.T("taiwan"), .7), ("sad_trombone", E.T("less") + .3, .5), ("ding", E.T("less") + .4, .7)]


# ================================================================ 10. Brasil: 97%
def p10(fig, t, E, fx):
    T_brazil, T_300, T_97, T_only, T_wage = E.T("brazil"), E.T("300", "three"), E.T("97", "ninety"), E.T("only"), E.T("minimum", "wage")
    ax = _capa(fig); _grad(ax, [(0, "#0f2016"), (1, "#1d3a28")]); velo(ax, .2)
    st = escenario(fig)
    # calendario de 300 días que se tacha
    if T_300 - .2 < t < T_97:
        k = ease((t - T_300 + .2) / 1.0)
        for d in range(int(300 * k)):
            r, c = divmod(d, 30)
            st.add_patch(mp.Rectangle((80 + c * 20, 900 - r * 20), 16, 16, fc=PAPER, alpha=.5 * clamp(1 - (t - T_97 + .3) / .3), zorder=20))
        st.text(380, 700, "300+ days of trading", fontsize=26, color=PAPER, fontfamily=MONO, ha="center", zorder=21, alpha=clamp(1 - (t - T_97 + .3) / .3))
    # gofre de 100 cuadrados
    for i in range(100):
        r, c = divmod(i, 10); x, y = 860 + c * 92, 820 - r * 76
        k = ease((t - T_97 + .4 - i * .006) / .3)
        if k <= 0: continue
        lost = i < 97; col = RED if lost else GREEN
        if i == 99 and t > T_wage: col = GOLD
        st.add_patch(mp.FancyBboxPatch((x, y), 80 * k, 64 * k, boxstyle="round,pad=0,rounding_size=8", fc=col, ec=BG, lw=2, zorder=30))
    texto_pop(fig, .5, .92, "BRAZIL · DAY TRADERS", t, T_brazil, size=80, color=PAPER, salida=T_97 - .1)
    texto_pop(fig, .2, .55, "97%", t, T_97, size=200, color=RED)
    texto_pop(fig, .2, .4, "lost money", t, T_97 + .4, size=48, color=PAPER, font=MONO)
    texto_pop(fig, .2, .25, "1.1% beat minimum wage", t, T_wage, size=40, color=GOLD, font=MONO)
    st.text(60, 40, "Chague, De-Losso & Giovannetti (2019) · futures, traders who persisted 300+ days", fontsize=18, color=MID, fontfamily=MONO, zorder=70)


def p10_sfx(E):
    E.sfx += [("whoosh", E.T("brazil"), .6), ("swoosh_up", E.T("300", "three"), .6), ("thud", E.T("97", "ninety"), 1), ("sad_trombone", E.T("97", "ninety") + .4, .5),
              ("ding", E.T("minimum", "wage"), .6)]
    E.fx += [(E.T("97", "ninety"), "shake", 12)]


# ================================================================ 11. cierre: quién cobra
def p11(fig, t, E, fx):
    T_free, T_every, T_before, T_side, T_sources, T_sub = E.T("free"), E.T("everyone"), E.T("before"), E.T("side"), E.T("sources"), E.T("subscribe")
    ax = _capa(fig); _grad(ax, [(0, "#0c1420"), (1, "#1b2a3d")]); _ciudad(ax, 0, "#141c2a", t, escala=1.3, seed=43, z=-9.2); velo(ax, .35)
    st = escenario(fig)
    telefono(st, 300, 560, .9, t, T_free + .3)
    texto_pop(fig, .16, .1, "$0", t, T_free, size=70, color=GOLD, font=MONO)
    reparto = [(BROKER, "BROKER", 700), (MAYORISTA, "WHOLESALER", 1000), (CREADOR, "MARKET MAKER", 1300), (Personaje("caja", "#8a7a5a", "neutral", semilla=430), "CLEARING", 1600)]
    for i, (p, lab, x) in enumerate(reparto):
        t0 = T_every + i * .35
        if t < t0: continue
        k = ease((t - t0) / .35)
        p.dibujar(st, x, 260, t=t, accion="celebrar" if t > T_before else "respirar", escala=1.0 * k)
        st.add_patch(mp.Circle((x, 560), 26 * k, fc=GOLD, ec=BG, lw=2, zorder=60)); st.text(x, 560, "$", fontsize=26 * k, color=BG, fontfamily=SERIF, ha="center", va="center", zorder=61)
        st.text(x, 230, lab, fontsize=20, color=PAPER, fontfamily=MONO, ha="center", va="top", zorder=61)
    texto_pop(fig, .6, .85, "EVERYONE GETS PAID", t, T_every + .3, size=90, color=GOLD, salida=T_side - .4, rot=-2)
    texto_pop(fig, .6, .85, "know who's on the other side", t, T_side - .3, size=60, color=PAPER, font=HAND, salida=T_sub - .2) if T_side > T_every else None
    texto_pop(fig, .3, .95, "sources in the description · not financial advice", t, T_sources, size=26, color=PAPER, font=MONO)
    if t > T_sub - .3:
        k = back((t - T_sub + .3) / .35)
        st.add_patch(mp.FancyBboxPatch((1160 - 210 * k, 860), 420 * k, 110 * k, boxstyle="round,pad=0,rounding_size=30", fc=RED, ec=PAPER, lw=4, zorder=80))
        st.text(1160, 915, "SUBSCRIBE", fontsize=48 * k, color=PAPER, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=81)
        MARGIN.dibujar(st, lerp(1700, 1430, ease((t - T_sub) / .6)), 880, t=t, accion="saludar")


def p11_sfx(E):
    E.sfx += [("tick", E.T("free") + .3, .8), ("ding", E.T("free"), .5)]
    for i in range(4): E.sfx.append(("coin", E.T("everyone") + i * .35, .6))
    E.sfx += [("pop", E.T("side"), .5), ("pop", E.T("subscribe"), .7), ("ding", E.T("subscribe") + .2, .6)]


ESCENAS = [("p01_hook", p01, p01_sfx), ("p02_broker", p02, p02_sfx), ("p03_sold", p03, p03_sfx), ("p04_why", p04, p04_sfx), ("p05_spread", p05, p05_sfx),
           ("p06_rule", p06, p06_sfx), ("p07_now", p07, p07_sfx), ("p08_settle", p08, p08_sfx), ("p09_taiwan", p09, p09_sfx), ("p10_brazil", p10, p10_sfx),
           ("p11_close", p11, p11_sfx)]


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
    final = os.path.join(HERE, "out", "press_buy.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", final], check=True)
    print("listo:", final, round(total, 1), "s")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "stills":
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
