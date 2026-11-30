"""Vídeo 01 completo en estilo v3 (decorado propio por escena, personajes que actúan, frases grandes sincronizadas).

    python3 v2/render_full.py stills      -> fotogramas de control
    python3 v2/render_full.py             -> v2/out/video_v3_full.mp4
"""
import math, os, subprocess, sys
import numpy as np
import matplotlib.patches as mp
from matplotlib.collections import LineCollection
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_v3 as B
from render_v3 import (W, H, FPS, BG, PAPER, RED, DIM, MID, GOLD, BLUE, PURPLE, GREY, SERIF, MONO, HAND, P, R, MONTHS, YRS, FINAL, SAMPLE,
                       NEAR, clamp, ease, ease_io, back, lerp, Escena, figura, chart, money, texto_pop, bocadillo, particulas, lapiz_circulo,
                       _capa, _grad, _ciudad, _colinas, Personaje, escenario, en_pixeles, MARGIN, STEADY, PANICKER, LUCKY, MONEDA, Mezcla, post, V2, VID)
GREEN = "#7FA38F"
BIG = dict(size=118)


def velo(ax, a=.45):
    ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#0b1611", alpha=a, zorder=-8.4))


# ================================================================ 4. el taller: cortar y coser la historia
ERA_COL = ["#c9a76b", "#a8a8a8", "#8FC1E3", "#E9C46A", "#E0493D", "#7FA38F", "#B8A3D9", "#F3EBDD"]


def s04(fig, t, E, fx):
    T_cut, T_st, T_rand, T_dep, T_bef, T_nev = E.t("cut"), E.t("stitch"), E.t("random"), E.t("depression"), E.t("before"), E.t("never")
    ax = _capa(fig)
    ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#2e2219", zorder=-10))
    for x in range(30, W, 60):  # tablero perforado de taller
        for y in range(420, H, 60): ax.add_patch(mp.Circle((x, y), 5, fc="#1d150f", zorder=-9.9))
    ax.add_patch(mp.Rectangle((0, 0), W, 300, fc="#6b4a2f", zorder=-9.5)); ax.add_patch(mp.Rectangle((0, 290), W, 16, fc="#8a6040", zorder=-9.4))
    for x in range(0, W, 80): ax.plot([x, x], [0, 290], color="#5e4029", lw=2, zorder=-9.4)
    for i, (x, lab) in enumerate(((200, "tape"), (1700, "thread"))):  # carrete de hilo y metro
        ax.add_patch(mp.Circle((x, 760), 70, fc=["#c9a24a", RED][i], zorder=-9.3)); ax.add_patch(mp.Circle((x, 760), 22, fc="#2e2219", zorder=-9.2))
    velo(ax, .25)
    st = escenario(fig)
    # cinta de historia 1871-2023 dividida en tramos de 3 años
    n = 50; x0, x1, y = 160, 1760, 820; w = (x1 - x0) / n
    a_in = ease(t / .6)
    corte = clamp((t - T_cut) / 1.2)
    for i in range(n):
        st.add_patch(mp.Rectangle((x0 + i * w, y), w - (5 if corte * n > i else 0), 70 * a_in, fc=ERA_COL[i * 8 // n], ec="none", zorder=60))
    st.text(x0, y + 90, "1871", color=PAPER, fontsize=26, fontfamily=MONO, zorder=61); st.text(x1, y + 90, "2023", color=PAPER, fontsize=26, fontfamily=MONO, ha="right", zorder=61)
    if 0 < corte < 1:  # tijeras recorriendo la cinta
        sx = lerp(x0, x1, corte); op = abs(math.sin(t * 22)) * 18
        for sg in (1, -1):
            st.add_patch(mp.Polygon([(sx, y + 35), (sx - 90, y + 35 + sg * (12 + op)), (sx - 90, y + 35 + sg * (2 + op))], fc="#c0c6c8", ec=BG, lw=2, zorder=70))
            st.add_patch(mp.Circle((sx + 30, y + 35 + sg * 26), 22, fc="none", ec=RED, lw=7, zorder=70))
    # tres vidas cosidas al azar
    rng = np.random.default_rng(11)
    vidas = [("crash early", PANICKER, 0), ("crash right before retiring", Personaje("bola", BLUE, "sorpresa", ["sudor"], semilla=41, tam=.6), 1),
             ("never sees a crash", Personaje("alto", GOLD, "chulo", ["chistera"], semilla=42, tam=.55), 2)]
    for row, (lab, pj, _) in enumerate(vidas):
        yy = 560 - row * 150; picks = rng.integers(0, n, 14)
        if row == 0: picks[1] = 19   # 1929 al principio
        if row == 1: picks[12] = 19  # 1929 al final
        if row == 2: picks = np.array([p if p not in (18, 19, 20, 33, 42, 45) else p + 3 for p in picks])
        for b, p in enumerate(picks):
            k = ease((t - T_st - row * .5 - b * .05) / .45)
            if k <= 0: continue
            sx, sy = x0 + p * w, y; tx, ty = 330 + b * 95, yy
            st.add_patch(mp.Rectangle((lerp(sx, tx, k), lerp(sy, ty, k) + 90 * math.sin(math.pi * k)), 92, 56, fc=ERA_COL[p * 8 // n], ec="none", zorder=62))
            if p == 19 and k >= 1:
                Personaje("nube", GREY, "enfadado", semilla=50 + row, tam=.38, brazos=False).dibujar(st, tx + 46, ty + 70, t=t, accion="temblar")
        if t > T_st + row * .5 + .8:  # puntadas
            st.plot([330, 330 + 14 * 95 * ease((t - T_st - row * .5 - .8) / .6)], [yy + 28] * 2, color=PAPER, lw=2, ls=(0, (6, 6)), zorder=63)
        if t > [T_dep, T_bef, T_nev][row] - .2:
            a = ease((t - [T_dep, T_bef, T_nev][row] + .2) / .3)
            pj.dibujar(st, 200, yy + 4, t=t, accion=["temblar", "temblar", "celebrar"][row], alpha=a)
            st.text(330, yy + 78, lab, color=[RED, BLUE, GOLD][row], fontsize=30, fontfamily=HAND, va="center", alpha=a, zorder=70)
    texto_pop(fig, .5, .93, "REAL 3-YEAR PIECES", t, E.t("three"), size=72, color=GOLD, salida=T_st - .1)
    texto_pop(fig, .5, .93, "STITCHED AT RANDOM", t, T_rand, size=72, color=PAPER, salida=T_dep - .3)


def s04_sfx(E):
    E.sfx += [("scribble", E.t("cut"), .9), ("scribble", E.t("cut") + .6, .7), ("pop", E.t("three"), .6), ("swoosh_up", E.t("stitch"), .7),
              ("thud", E.t("random"), .8), ("thunder", E.t("depression"), .6), ("boing", E.t("before"), .5), ("ding", E.t("never"), .5)]
    E.fx += [(E.t("random"), "punch", .05)]


# ================================================================ 5. ¡al play!: la carrera de 40 años hasta las estrellas
def s05(fig, t, E, fx):
    T_play, T_40, T_10k, T_first, T_comp, T_apart, T_univ = E.t("play"), E.t("40"), E.t("10,000"), E.t("first"), E.t("compounding"), E.t("apart"), E.t("universe")
    yr = np.interp(t, [T_play + .4, T_first, E.t("decade"), T_comp, T_univ - .6], [0, 1, 10, 13, 40])
    sp = ease((t - T_comp) / 3)  # el fondo se convierte en espacio
    ax = _capa(fig)
    _grad(ax, [(0, "#14261C"), (1, lerp_col("#14261C", "#05070f", sp))])
    rng = np.random.default_rng(3); sx, sy = rng.uniform(0, W, 220), rng.uniform(0, H, 220)
    ax.scatter(sx, sy, s=rng.uniform(1, 8, 220), c="#fff6dc", alpha=.85 * sp, zorder=-9, lw=0)
    for k, (cx, cy, r, c) in enumerate(((1550, 820, 110, "#B8A3D9"), (320, 900, 50, "#8FC1E3"))):
        ax.add_patch(mp.Circle((cx, cy), r, fc=c, alpha=.5 * sp, zorder=-8.9))
    ax2 = chart(fig); up = max(2, int(yr * 12))
    ax2.set_xlim(0, 40); ax2.set_ylim(0, lerp(120_000, 1_000_000, ease_io((yr - 10) / 30)))
    ax2.yaxis.set_major_formatter(lambda v, _: money(v))
    st = escenario(fig)
    if t < T_play + .5:  # botón de play gigante que Margin pulsa
        k = back(t / .3); pr = clamp((t - T_play + .1) / .15)
        st.add_patch(mp.Circle((960, 540), 150 * k * (1 - .1 * pr), fc=RED, ec=PAPER, lw=8, zorder=80))
        st.add_patch(mp.Polygon([(915, 470), (915, 610), (1030, 540)], fc=PAPER, zorder=81))
        MARGIN.dibujar(st, lerp(1300, 1080, ease(t / max(.1, T_play))), 640 - 40 * pr, t=t, accion="quieto", angulo=40)
        return
    if t >= T_play: particulas(st, 960, 540, t, T_play, n=40, color=RED, vel=800, seed=2)
    segs = [np.column_stack([YRS[:up], P["steady"][i, :up]]) for i in SAMPLE]
    ax2.add_collection(LineCollection(segs, colors=MID, alpha=.2, linewidths=1.1))
    med = np.median(P["steady"][:, :up], axis=0); ax2.plot(YRS[:up], med, color=GOLD, lw=4)
    order = np.argsort(FINAL[SAMPLE]); riders = [SAMPLE[order[int(q * (len(order) - 1))]] for q in (.04, .3, .55, .8, .97)]
    cols = [RED, PURPLE, GREEN, BLUE, GOLD]; formas = ["bola", "caja", "judia", "triangulo", "alto"]
    for j, idx in enumerate(riders):
        x, y = en_pixeles(ax2, fig, YRS[up - 1], min(P["steady"][idx, up - 1], 990_000))
        emo = "feliz" if j >= 2 else ("triste" if yr > 25 else "neutral")
        Personaje(formas[j], cols[j], emo, semilla=60 + j, tam=.42, brazos=False).dibujar(st, x, y + 3, t=t, accion="andar")
    fig.text(.9, .9, f"year {yr:4.1f}", color=PAPER, fontsize=40, fontfamily=MONO, ha="right", va="center")
    texto_pop(fig, .5, .62, "40 YEARS", t, T_40, size=110, color=GOLD, salida=T_10k - .1)
    texto_pop(fig, .5, .62, "10,000 PEOPLE", t, T_10k, size=110, color=PAPER, salida=E.t("same") + .6)
    texto_pop(fig, .5, .62, "COMPOUNDING", t, T_comp, size=120, color=GOLD, salida=T_apart + .6, rot=-3)
    texto_pop(fig, .5, .6, "NOT EVEN THE SAME UNIVERSE", t, T_univ - .4, size=74, color=PAPER, font=SERIF)


def lerp_col(a, b, k):
    import matplotlib.colors as mc
    ca, cb = np.array(mc.to_rgb(a)), np.array(mc.to_rgb(b)); return tuple(ca + (cb - ca) * clamp(k))


def s05_sfx(E):
    E.sfx += [("boing", E.t("play") - .05, .7), ("whoosh", E.t("play") + .1, .8), ("pop", E.t("40"), .6), ("pop", E.t("10,000"), .6),
              ("swoosh_up", E.t("compounding"), .9), ("ding", E.t("universe"), .6)]
    E.fx += [(E.t("play"), "punch", .07), (E.t("compounding"), "shake", 8)]


# ================================================================ 6. aterrizaje en paracaídas sobre el histograma
BINS = np.logspace(np.log10(10_000), np.log10(5_000_000), 60)


def s06(fig, t, E, fx):
    T_land, T_med, T_260, T_spr, T_97, T_700, T_same, T_hun = E.t("land"), E.t("median"), E.t("$260"), E.t("spread"), E.t("$97"), E.t("$700"), E.t("same"), E.t("hundred")
    ax = _capa(fig)
    _grad(ax, [(0, "#1d3a4a"), (.6, "#2b5266"), (1, "#5b8aa0")])
    for i, (cx, cy) in enumerate(((300, 900), (900, 980), (1500, 870), (1750, 1000))):  # nubes de cielo de día
        for dx, r in ((-50, 45), (0, 65), (55, 50)): ax.add_patch(mp.Circle((cx + dx + (t * 12 * (i + 1)) % 200, cy), r, fc="#dfe9ee", alpha=.25, zorder=-9))
    _colinas(ax, 170, 50, "#2d4a36", 0, 1, z=-8.9, seed=9); velo(ax, .35)
    ax2 = chart(fig, (0.08, 0.2, 0.84, 0.55)); ax2.set_xscale("log")
    h, e = np.histogram(FINAL, bins=BINS); grow = ease((t - T_land + .3) / 1.5)
    ax2.bar(e[:-1], h * grow, width=np.diff(e), align="edge", color=MID, edgecolor="#0b1611")
    ax2.set_ylim(0, h.max() * 1.3); ax2.set_yticks([]); ax2.xaxis.set_major_formatter(lambda v, _: money(v))
    st = escenario(fig)
    for j, (val, pj, T0, c) in enumerate(((R["steady"]["median"], STEADY, T_med, GOLD), (R["steady"]["p10"], Personaje("bola", RED, "triste", semilla=70, tam=.6), T_97, RED),
                                           (R["steady"]["p90"], Personaje("alto", GOLD, "chulo", ["chistera"], semilla=71, tam=.6), T_700, GOLD))):
        if t < T0 - 1.2: continue
        k = ease((t - T0 + 1.2) / 1.2); bi = np.searchsorted(BINS, val) - 1
        x, ytop = en_pixeles(ax2, fig, val, h[bi] * grow); y = lerp(1150, ytop + 8, k)
        if k < 1:  # paracaídas
            st.add_patch(mp.Wedge((x, y + 190), 90, 0, 180, fc=c, ec=PAPER, lw=3, zorder=64))
            for dx in (-85, 0, 85): st.plot([x + dx, x], [y + 190, y + 100], color=PAPER, lw=1.5, zorder=63)
        pj.dibujar(st, x, y, t=t, accion="celebrar" if (k >= 1 and j != 1) else ("temblar" if k >= 1 else "quieto"))
        ax2.axvline(val, color=c, lw=3, alpha=ease((t - T0) / .3) if t > T0 else 0)
    texto_pop(fig, .5, .9, "$260K", t, T_260, size=130, color=GOLD, salida=T_spr - .1)
    texto_pop(fig, .5, .79, "typical result · from $48K", t, T_260 + .4, size=34, color=PAPER, font=MONO, salida=T_spr - .1)
    texto_pop(fig, .27, .9, "1 in 10: under $97K", t, T_97, size=56, color=RED, salida=T_same - .1)
    texto_pop(fig, .73, .9, "1 in 10: over $700K", t, T_700, size=56, color=GOLD, salida=T_same - .1)
    texto_pop(fig, .5, .9, "SAME MONEY. SAME DISCIPLINE.", t, T_same, size=64, color=PAPER, salida=T_hun - .2)
    texto_pop(fig, .5, .9, "only ~1 in 100 lost money", t, T_hun, size=60, color=PAPER, font=HAND)


def s06_sfx(E):
    E.sfx += [("whoosh", E.t("land") - .3, .7), ("thud", E.t("$260"), .9), ("cash", E.t("$260") + .1, .6), ("sad_trombone", E.t("$97"), .45),
              ("ding", E.t("$700"), .6), ("pop", E.t("same"), .6), ("pop", E.t("hundred"), .5)]
    E.fx += [(E.t("$260"), "shake", 10)]


# ================================================================ 7. el casino de la suerte de secuencia
def s07(fig, t, E, fx):
    T_un, T_14, T_lu, T_43, T_noth, T_ord, T_seq = E.t("unluckiest"), E.t("$14"), E.t("luckiest"), E.t("$4"), E.t("nothing"), E.t("order"), E.t("sequence")
    ax = _capa(fig)
    _grad(ax, [(0, "#2a0f14"), (1, "#4a1620")])
    for i in range(24):  # bombillas del casino
        on = (int(t * 6) + i) % 3 == 0
        for y in (60, H - 60): ax.add_patch(mp.Circle((40 + i * 80, y), 14, fc=GOLD if on else "#6b4a2a", zorder=-9))
    ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#000", alpha=.3, zorder=-8.5))
    st = escenario(fig)
    if t < T_ord - .3:
        ax2 = chart(fig, (0.08, 0.2, 0.84, 0.6)); ax2.set_yscale("log")
        lo, hi = int(FINAL.argmin()), int(FINAL.argmax()); up = max(2, int(ease((t - .2) / (T_43 - .2)) * MONTHS))
        ax2.set_xlim(0, 44); ax2.set_ylim(1_000, 6_000_000); ax2.yaxis.set_major_formatter(lambda v, _: money(v))
        ax2.plot(YRS[:up], 100 * np.arange(1, up + 1), color=PAPER, lw=2, ls="--")
        ax2.plot(YRS[:up], P["steady"][hi, :up], color=GOLD, lw=4); ax2.plot(YRS[:up], P["steady"][lo, :up], color=RED, lw=4)
        x, y = en_pixeles(ax2, fig, YRS[up - 1], P["steady"][hi, up - 1]); LUCKY.dibujar(st, x, y + 3, t=t, accion="celebrar" if t > T_43 else "andar")
        x, y = en_pixeles(ax2, fig, YRS[up - 1], P["steady"][lo, up - 1]); Personaje("bola", RED, "triste", ["lagrimas"], semilla=4, tam=.7).dibujar(st, x, y + 3, t=t, accion="respirar" if t > T_14 else "andar")
        texto_pop(fig, .3, .9, "$48K → $14K", t, T_14, size=74, color=RED, salida=T_ord - .4)
        texto_pop(fig, .7, .9, "$48K → $4.3M", t, T_43, size=74, color=GOLD, salida=T_ord - .4)
        texto_pop(fig, .5, .55, "SAME PLAN", t, T_noth, size=110, color=PAPER, salida=T_ord - .4, rot=-3)
    else:  # máquina tragaperras: los años en otro orden
        k = back((t - T_ord + .3) / .4)
        st.add_patch(mp.FancyBboxPatch((960 - 520 * k, 260), 1040 * k, 520 * k, boxstyle="round,pad=0,rounding_size=40", fc="#7a1c24", ec=GOLD, lw=8, zorder=60))
        for i in range(3):
            cx = 960 + (i - 1) * 300 * k
            st.add_patch(mp.Rectangle((cx - 120 * k, 380), 240 * k, 300 * k, fc=PAPER, ec=BG, lw=4, zorder=61))
            gira = t < T_seq + .4 + i * .35
            yr_ = 1871 + int((t * 37 + i * 13) * 7) % 150 if gira else [1929, 2008, 1973][i]
            st.text(cx, 530, str(yr_), fontsize=64 * k, color=RED if not gira else BG, fontfamily=MONO, ha="center", va="center", zorder=62, fontweight="bold")
        st.add_patch(mp.Rectangle((1480 * k + 480 * (1 - k), 600), 30, 220 * k, fc="#c0c6c8", zorder=59)); st.add_patch(mp.Circle((1495, 830), 40 * k, fc=RED, zorder=59))
        texto_pop(fig, .5, .86, "SEQUENCE LUCK", t, T_seq, size=120, color=GOLD)
        texto_pop(fig, .5, .18, "you don't get to choose it", t, E.t("choose"), size=44, color=PAPER, font=HAND)


def s07_sfx(E):
    E.sfx += [("sad_trombone", E.t("$14"), .5), ("cash", E.t("$4"), .9), ("ding", E.t("$4") + .2, .6), ("thud", E.t("nothing"), .7), ("boing", E.t("order") - .2, .6)]
    for k in range(14): E.sfx.append(("tick", E.t("order") + k * .1, .5))
    E.sfx += [("thud", E.t("sequence") + .4 + i * .35, .7) for i in range(3)] + [("ding", E.t("sequence") + 1.2, .7)]
    E.fx += [(E.t("$4"), "shake", 10), (E.t("sequence"), "punch", .06)]


# ================================================================ 8. la sala de pruebas: comprobación con la historia real
def s08(fig, t, E, fx):
    T_rc, T_ran, T_1350, T_w, T_1881, T_b, T_1919, T_roar, T_med, T_not = (E.t("reality"), E.t("ran"), E.t("1,350"), E.t("worst"), E.t("1881"),
                                                                        E.t("best"), E.t("1919"), E.t("roaring"), E.t("median"), E.t("not"))
    ax = _capa(fig)
    ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#1e2a2e", zorder=-10))
    for x in range(40, W, 220):  # archivadores
        ax.add_patch(mp.Rectangle((x, 0), 190, 420, fc="#2c3b40", ec="#3a4d52", lw=3, zorder=-9.8))
        for y in (40, 170, 300):
            ax.add_patch(mp.Rectangle((x + 15, y), 160, 100, fc="#33454a", ec="#45595e", lw=2, zorder=-9.7)); ax.add_patch(mp.Rectangle((x + 75, y + 60), 40, 10, fc="#c0c6c8", zorder=-9.6))
    velo(ax, .45)
    st = escenario(fig)
    if t < T_ran:  # sello REALITY CHECK
        texto_pop(fig, .5, .78, "can shuffling fake it?", t, .3, size=54, color=PAPER, font=HAND, salida=T_rc - .1)
        if t > T_rc:
            k = back((t - T_rc) / .25)
            st.text(960, 560, "REALITY CHECK", fontsize=120 * k, color=RED, fontfamily=SERIF, ha="center", va="center", rotation=-8, zorder=80,
                    bbox=dict(boxstyle="round,pad=.3", fc="none", ec=RED, lw=8 * k))
        return
    ax2 = chart(fig, (0.08, 0.2, 0.84, 0.58)); rf = P["real_final"]; sy = 1871 + 1 / 12 + np.arange(len(rf)) / 12
    n = max(1, int(ease((t - T_ran) / (T_1350 - T_ran + .5)) * len(rf)))
    ax2.bar(sy[:n], rf[:n], width=1 / 12, color=MID); ax2.set_xlim(1870, 1985); ax2.set_ylim(0, 620_000)
    ax2.yaxis.set_major_formatter(lambda v, _: money(v)); ax2.axhline(48_000, color=PAPER, ls="--", lw=2)
    ax2.set_xlabel("year they started investing", color=MID, fontsize=20, fontfamily=MONO)
    w, b = int(rf.argmin()), int(rf.argmax())
    if t > T_w:
        ax2.bar(sy[w], rf[w], width=.8, color=RED); x, y = en_pixeles(ax2, fig, sy[w], rf[w])
        Personaje("bola", RED, "triste", semilla=80, tam=.5).dibujar(st, x, y + 4, t=t, accion="respirar")
        texto_pop(fig, .3, .88, "WORST: started 1881 · $78K", t, T_1881, size=46, color=RED, salida=T_b - .1)
    if t > T_b:
        ax2.bar(sy[b], rf[b], width=.8, color=GOLD); x, y = en_pixeles(ax2, fig, sy[b], rf[b])
        Personaje("alto", GOLD, "chulo", ["chistera", "pajarita"], semilla=81, tam=.5).dibujar(st, x, y + 4, t=t, accion="celebrar")
        texto_pop(fig, .5, .88, "BEST: started 1919 · $511K", t, T_1919, size=46, color=GOLD, salida=T_med - .1)
        particulas(st, x, y + 120, t, T_roar, n=50, color=GOLD, vel=500, seed=5, dur=1.6)
    texto_pop(fig, .5, .88, "real median: $220K", t, T_med, size=56, color=PAPER, salida=T_not - .1)
    texto_pop(fig, .5, .55, "0 LOST MONEY", t, T_not, size=140, color=GOLD, rot=-4)
    texto_pop(fig, .84, .78, "1,350 real stretches", t, T_1350, size=40, color=PAPER, font=MONO)


def s08_sfx(E):
    E.sfx += [("thud", E.t("reality"), 1), ("swoosh_up", E.t("ran"), .6), ("pop", E.t("1,350"), .6), ("sad_trombone", E.t("1881"), .4),
              ("ding", E.t("1919"), .6), ("cash", E.t("roaring"), .6), ("thud", E.t("not"), 1), ("ding", E.t("not") + .2, .7)]
    E.fx += [(E.t("reality"), "shake", 14), (E.t("not"), "shake", 12)]


# ================================================================ 9. de robots a humanos: la regla del pánico (con tormenta)
def _panic_person():
    pk = np.where(P["panicked"])[0]; st_, pa = P["steady"][pk], P["panic"][pk]
    first = np.argmax(np.abs(st_ - pa) > 1, axis=1); ratio = pa[:, -1] / st_[:, -1]
    cand = np.where((first > 15 * 12) & (first < 28 * 12))[0]
    return int(pk[cand[np.abs(ratio[cand] - np.median(ratio)).argmin()]])
PI = _panic_person(); PST, PPA = P["steady"][PI], P["panic"][PI]
_d = np.where(np.abs(PST - PPA) > 1)[0]; SELL = int(_d[0])
_f = np.where((np.arange(MONTHS) > SELL + 1) & (np.abs(np.diff(np.concatenate([[0], PPA])) - 100) < 1e-3))[0]; RB = int(_f[-1]) + 1


def s09(fig, t, E, fx):
    T_rob, T_hum, T_30, T_pan, T_sell, T_park, T_buy, T_rec, T_car, T_safe = (E.t("robots"), E.t("human"), E.t("30"), E.t("panic"), E.t("sell"),
                                                                           E.t("cash"), E.t("buy"), E.t("recovered"), E.t("careful"), E.t("safe"))
    lluvia = clamp((t - T_pan + .5) / .5) * clamp(1 - (t - T_rec) / 1.0)
    ax = _capa(fig)
    _grad(ax, [(0, lerp_col("#1b2b24", "#151c24", lluvia)), (1, lerp_col("#24382d", "#2a3340", lluvia))])
    _ciudad(ax, 0, "#18241f", t, escala=1.1, seed=12, z=-9.2, luces="#c9b26a")
    if lluvia > 0:
        rng = np.random.default_rng(int(t * 30))
        xs, ys = rng.uniform(0, W, 160), rng.uniform(0, H, 160)
        for x, y in zip(xs, ys): ax.plot([x, x - 12], [y, y - 40], color="#9fb6c8", alpha=.35 * lluvia, lw=1.5, zorder=-8.6)
    velo(ax, .4)
    st = escenario(fig)
    if t < T_hum + .4:  # robots que no se inmutan -> se vuelven humanos
        hum = ease((t - T_hum) / .4)
        for i in range(5):
            x = 400 + i * 280
            p = Personaje("caja", "#9aa8a0", "neutral", semilla=90 + i, tam=.9) if hum < .5 else Personaje(["judia", "bola", "alto", "judia", "caja"][i], [GREEN, BLUE, GOLD, RED, PURPLE][i], "sorpresa", semilla=90 + i, tam=.9)
            p.dibujar(st, x, 380, t=t, accion="quieto" if hum < .5 else "saltar")
            if hum < .5:
                st.plot([x, x], [470, 510], color="#9aa8a0", lw=4, zorder=70); st.add_patch(mp.Circle((x, 515), 9, fc=RED, zorder=70))
        texto_pop(fig, .5, .8, "ROBOTS", t, T_rob, size=110, color="#9aa8a0", salida=T_hum - .1)
        texto_pop(fig, .5, .8, "ONE HUMAN RULE", t, T_hum, size=100, color=GOLD)
        return
    ax2 = chart(fig, (0.08, 0.2, 0.84, 0.56)); i = max(2, int(np.interp(t, [T_hum + .4, T_pan, T_rec, E.dur], [SELL - 70, SELL, RB, MONTHS])))
    ax2.set_xlim(0, 40); ax2.set_ylim(0, max(PST.max(), PPA.max()) * 1.15); ax2.yaxis.set_major_formatter(lambda v, _: money(v))
    ax2.plot(YRS[:i], PST[:i], color=MID, lw=3); ax2.plot(YRS[:i], PPA[:i], color=RED, lw=4)
    x, y = en_pixeles(ax2, fig, YRS[i - 1], PST[i - 1]); STEADY.dibujar(st, x, y + 3, t=t, accion="andar")
    px, py = en_pixeles(ax2, fig, YRS[SELL], PPA[SELL]); pile_x = px + 130
    if i > SELL:
        for k_, (w_, c_) in enumerate(((150, "#5E8C61"), (126, "#6FA172"), (96, "#5E8C61"))):
            st.add_patch(mp.FancyBboxPatch((pile_x - w_ / 2, 230 + k_ * 28), w_, 26, boxstyle="round,pad=0,rounding_size=4", fc=c_, ec="none", zorder=55))
    if i <= SELL:
        x, y = en_pixeles(ax2, fig, YRS[i - 1], PPA[i - 1]); PANICKER.dibujar(st, x, y + 3, t=t, accion="andar")
    elif i < RB:
        k = clamp((t - T_sell) / .7); PANICKER.dibujar(st, lerp(px, pile_x - 30, k), lerp(py, 330, k), t=t, accion="huir" if k < 1 else "temblar")
        bocadillo(st, pile_x - 30, 450, "SELL EVERYTHING!", t, T_sell, T_park + .8, size=26, color=RED, tinta=PAPER)
    else:
        x, y = en_pixeles(ax2, fig, YRS[i - 1], PPA[i - 1]); Personaje("judia", RED, "neutral", semilla=2, tam=.8).dibujar(st, x, y + 3, t=t, accion="andar")
    texto_pop(fig, .5, .9, "-30%? PANIC.", t, T_30, size=90, color=RED, salida=T_buy - .2, rot=-3)
    texto_pop(fig, .5, .9, "back in only after FULL recovery", t, T_buy, size=56, color=GOLD, salida=T_car - .1)
    texto_pop(fig, .35, .9, "it sounds careful.", t, T_car, size=58, color=PAPER, font=HAND)
    texto_pop(fig, .68, .9, "it feels safe.", t, T_safe, size=58, color=PAPER, font=HAND)


def s09_sfx(E):
    E.sfx += [("tick", E.t("robots") + k * .15, .5) for k in range(6)] + [("boing", E.t("human"), .8), ("thunder", E.t("panic"), .9),
              ("whoosh", E.t("sell"), .8), ("cash", E.t("cash"), .6), ("swoosh_up", E.t("buy"), .6), ("ding", E.t("recovered"), .5)]
    E.fx += [(E.t("panic"), "shake", 14), (E.t("panic"), "flash", .3)]


# ================================================================ 10. la sala de urgencias del dinero: lo que costó el pánico
def s10(fig, t, E, fx):
    T_91, T_9, T_244, T_139, T_43, T_start = E.t("91"), E.t("9"), E.t("$244"), E.t("$139"), E.t("43"), E.t("start")
    ax = _capa(fig)
    ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#1f1416", zorder=-10))
    alarma = .5 + .5 * math.sin(t * 6) if t > T_43 else 0
    ax.add_patch(mp.Rectangle((0, 0), W, H, fc=RED, alpha=.10 * alarma, zorder=-9.9))
    for x in (160, 1760):  # luces giratorias de alarma
        ax.add_patch(mp.Wedge((x, 980), 60, 0, 180, fc=RED if alarma > .5 else "#5a1a1a", zorder=-9.5))
    velo(ax, .35)
    pk = P["panicked"]; ax2 = chart(fig, (0.08, 0.2, 0.84, 0.55)); ax2.set_xscale("log")
    h1, e = np.histogram(P["steady"][pk, -1], bins=BINS); h2, _ = np.histogram(P["panic"][pk, -1], bins=BINS)
    g1 = ease((t - T_244 + .4) / .8); g2 = ease((t - T_139 + .4) / .8)
    ax2.bar(e[:-1], h1 * g1, width=np.diff(e), align="edge", color=MID, alpha=.75); ax2.bar(e[:-1], h2 * g2, width=np.diff(e), align="edge", color=RED, alpha=.75)
    ax2.set_ylim(0, max(h1.max(), h2.max()) * 1.3); ax2.set_yticks([]); ax2.xaxis.set_major_formatter(lambda v, _: money(v))
    st = escenario(fig)
    if t > T_244: ax2.axvline(R["panic"]["steady_median_same_people"], color=PAPER, lw=3)
    if t > T_139: ax2.axvline(R["panic"]["median_among_panickers"], color=RED, lw=3)
    PANICKER.dibujar(st, 300, 330, t=t, accion="temblar")
    for k_, (w_, c_) in enumerate(((150, "#5E8C61"), (126, "#6FA172"), (96, "#5E8C61"))):
        st.add_patch(mp.FancyBboxPatch((300 - w_ / 2, 230 + k_ * 28), w_, 26, boxstyle="round,pad=0,rounding_size=4", fc=c_, ec="none", zorder=55))
    texto_pop(fig, .5, .55, "91%", t, T_91, size=230, color=RED, salida=T_9 - .1)
    texto_pop(fig, .5, .35, "hit a 30% drop", t, T_91 + .3, size=46, color=PAPER, font=MONO, salida=T_9 - .1)
    texto_pop(fig, .5, .9, "~9 YEARS out of the market", t, T_9, size=64, color=GOLD, salida=T_244 - .2)
    texto_pop(fig, .32, .9, "held on: $244K", t, T_244, size=58, color=PAPER, salida=T_43 - .1)
    texto_pop(fig, .7, .9, "panicked: $139K", t, T_139, size=58, color=RED, salida=T_43 - .1)
    texto_pop(fig, .74, .74, "-43%", t, T_43, size=170, color=RED, rot=-6)
    lapiz_circulo(st, 1420, 800, 250, 120, t, T_43 + .35, margin=MARGIN)


def s10_sfx(E):
    E.sfx += [("thud", E.t("91"), 1), ("pop", E.t("9"), .6), ("pop", E.t("$244"), .6), ("sad_trombone", E.t("$139"), .5),
              ("thunder", E.t("43"), .8), ("scribble", E.t("43") + .4, .8)]
    E.fx += [(E.t("91"), "shake", 12), (E.t("43"), "shake", 18), (E.t("43"), "flash", .3)]


# ================================================================ 11. el dormitorio del que empieza tarde
def s11(fig, t, E, fx):
    T_35, T_260, T_123, T_less, T_sur, T_dbl, T_200, T_72, T_245, T_less2 = (E.t("35"), E.t("$260"), E.t("$123"), E.t("less"), E.t("surprised"),
                                                                          E.t("doubles"), E.t("$200"), E.t("$72"), E.t("$245"), E.t("less", 1))
    ax = _capa(fig)
    ax.add_patch(mp.Rectangle((0, 0), W, H, fc="#231f33", zorder=-10))
    ax.add_patch(mp.Rectangle((1250, 560), 420, 360, fc="#0e1730", ec="#4a4060", lw=12, zorder=-9.6))  # ventana con luna
    ax.add_patch(mp.Circle((1520, 820), 50, fc="#f3e7c0", zorder=-9.5)); ax.add_patch(mp.Circle((1545, 835), 45, fc="#0e1730", zorder=-9.4))
    ax.add_patch(mp.Rectangle((0, 0), W, 200, fc="#3a3050", zorder=-9.3))
    # cama
    ax.add_patch(mp.FancyBboxPatch((120, 200), 640, 150, boxstyle="round,pad=0,rounding_size=20", fc="#6b5a8a", zorder=-9.1))
    ax.add_patch(mp.FancyBboxPatch((100, 200), 40, 300, boxstyle="round,pad=0,rounding_size=10", fc="#4a3a62", zorder=-9))
    ax.add_patch(mp.FancyBboxPatch((160, 330), 160, 60, boxstyle="round,pad=0,rounding_size=25", fc=PAPER, zorder=-8.9))
    velo(ax, .3)
    st = escenario(fig)
    late = Personaje("bola", PURPLE, "dormido" if t < T_less else "sorpresa", ["zzz"] if t < T_less else ["sudor"], semilla=5, tam=.75)
    late.dibujar(st, 260, 400 if t < T_less else 470, t=t, accion="respirar" if t < T_less else "saltar")
    # despertador
    suena = T_less <= t < T_less + 1.2
    cx, cy = 900, 420 + (6 * math.sin(t * 60) if suena else 0)
    st.add_patch(mp.Circle((cx, cy), 70, fc=RED, zorder=60)); st.add_patch(mp.Circle((cx, cy), 55, fc=PAPER, zorder=61))
    for sg in (-1, 1): st.add_patch(mp.Circle((cx + sg * 50, cy + 65), 22, fc=GOLD, zorder=59))
    st.plot([cx, cx], [cy, cy + 38], color=BG, lw=5, zorder=62); st.plot([cx, cx + 28], [cy, cy], color=BG, lw=5, zorder=62)
    # barras: empieza a los 25 vs a los 35 vs a los 35 con el doble
    ax2 = chart(fig, (0.5, 0.25, 0.44, 0.55))
    groups = [("25 · $100", 48_000, R["steady"]["median"], T_260), ("35 · $100", 36_000, R["late"]["median"], T_123), ("35 · $200", 72_000, R["double"]["median"], T_245)]
    for i, (lab, c, m, T0) in enumerate(groups):
        a = ease((t - T0 + .3) / .5)
        ax2.bar(i - .18, c * a, .34, color=PAPER, alpha=.9); ax2.bar(i + .18, m * a, .34, color=[GOLD, RED, BLUE][i])
        if a > .95: ax2.text(i + .18, m + 8000, money(m), color=PAPER, fontsize=24, fontfamily=MONO, ha="center")
    ax2.set_xticks(range(3)); ax2.set_xticklabels([g[0] for g in groups], fontsize=20, color=PAPER, fontfamily=MONO)
    ax2.set_ylim(0, 320_000); ax2.yaxis.set_major_formatter(lambda v, _: money(v))
    texto_pop(fig, .3, .88, "START AT 35?", t, T_35, size=84, color=PURPLE, salida=T_less - .1)
    texto_pop(fig, .3, .88, "LESS THAN HALF", t, T_less, size=96, color=RED, salida=T_sur - .1, rot=-4)
    texto_pop(fig, .3, .88, "double it: $200/mo", t, T_dbl, size=70, color=BLUE, salida=T_less2 - .1)
    texto_pop(fig, .3, .88, "STILL LESS.", t, T_less2, size=110, color=GOLD, rot=-4)
    texto_pop(fig, .3, .78, "than starting at 25 with $24K less", t, T_less2 + .5, size=32, color=PAPER, font=MONO)


def s11_sfx(E):
    E.sfx += [("pop", E.t("35"), .6), ("cash", E.t("$260"), .5), ("sad_trombone", E.t("$123"), .45), ("ding", E.t("less"), .9),
              ("ding", E.t("less") + .25, .9), ("ding", E.t("less") + .5, .9), ("boing", E.t("surprised"), .6), ("pop", E.t("doubles"), .6),
              ("thud", E.t("less", 1), 1)]
    E.fx += [(E.t("less"), "shake", 12), (E.t("less", 1), "shake", 12)]


# ================================================================ 12. el amanecer: lo que decidió quién se hizo rico
def s12(fig, t, E, fx):
    T_time, T_sell, T_luck, T_2, T_src, T_adv, T_next = E.t("time"), E.t("selling"), E.t("luck"), E.t("2"), E.t("source"), E.t("advice"), E.t("next")
    sol = ease(t / 8)
    ax = _capa(fig)
    _grad(ax, [(0, lerp_col("#1d2a3a", "#e3a46a", sol)), (.45, lerp_col("#16263a", "#7a5a6a", sol)), (1, "#0e1626")])
    ax.add_patch(mp.Circle((960, lerp(80, 260, sol)), 160, fc="#f6c76b", alpha=.6, zorder=-9))
    _colinas(ax, 180, 70, "#1c2e25", 0, 1, z=-8.8, seed=21); velo(ax, .25)
    st = escenario(fig)
    for i, (lab, sub, c, T0, pj) in enumerate((("TIME", "you control it", GOLD, T_time, Personaje("bola", PAPER, "feliz", semilla=100, tam=.8)),
                                               ("NOT SELLING", "you control it", GREEN, T_sell, Personaje("judia", GREEN, "chulo", semilla=101, tam=.8)),
                                               ("LUCK", "you don't", RED, T_luck, Personaje("moneda", GOLD, "sorpresa", semilla=102, tam=.7, brazos=False)))):
        if t < T0 - .1: continue
        k = back((t - T0 + .1) / .35); x = 420 + i * 540
        st.add_patch(mp.FancyBboxPatch((x - 235 * k, 300), 470 * k, 480 * k, boxstyle="round,pad=0,rounding_size=24", fc="#0f1d16", ec=c, lw=5, alpha=.9, zorder=60))
        st.text(x, 700, lab, fontsize=(58 if len(lab) < 8 else 46) * k, color=c, fontfamily=SERIF, ha="center", va="center", zorder=61)
        st.text(x, 360, sub, fontsize=28 * k, color=PAPER, fontfamily=MONO, ha="center", va="center", zorder=61)
        pj.dibujar(st, x, 430, t=t, accion="celebrar" if i < 2 else "quieto", angulo=(t * 120 if i == 2 else 0))
    texto_pop(fig, .5, .9, "2 OUT OF 3", t, T_2, size=110, color=GOLD, salida=T_src - .1)
    texto_pop(fig, .5, .9, "method + sources in the description", t, T_src, size=44, color=PAPER, font=MONO, salida=T_next - .2)
    texto_pop(fig, .5, .16, "a simulation, not financial advice", t, T_adv, size=34, color=PAPER, font=MONO)
    if t > T_next - .3:
        k = back((t - T_next + .3) / .35)
        st.add_patch(mp.FancyBboxPatch((960 - 210 * k, 860), 420 * k, 110 * k, boxstyle="round,pad=0,rounding_size=30", fc=RED, ec=PAPER, lw=4, zorder=80))
        st.text(960, 915, "SUBSCRIBE", fontsize=48 * k, color=PAPER, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=81)
        MARGIN.dibujar(st, lerp(1500, 1230, ease((t - T_next) / .6)), 880, t=t, accion="saludar")


def s12_sfx(E):
    E.sfx += [("pop", E.t("time"), .7), ("pop", E.t("selling"), .7), ("boing", E.t("luck"), .6), ("thud", E.t("2"), 1), ("ding", E.t("2") + .2, .7),
              ("pop", E.t("next"), .6), ("ding", E.t("do"), .5)]
    E.fx += [(E.t("2"), "shake", 10)]


ESCENAS = B.ESCENAS + [("s04_method", s04, s04_sfx), ("s05_run", s05, s05_sfx), ("s06_results", s06, s06_sfx), ("s07_extremes", s07, s07_sfx),
                       ("s08_reality", s08, s08_sfx), ("s09_panic_rule", s09, s09_sfx), ("s10_panic_results", s10, s10_sfx),
                       ("s11_late", s11, s11_sfx), ("s12_close", s12, s12_sfx)]


def render_escena(item):
    sid, fn, sfx = item
    E = Escena(sid); sfx(E)
    out = os.path.join(V2, "out", "full_" + sid + ".mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    fig = figura()
    for f in range(int(E.dur * FPS)):
        t = f / FPS; fig.clf(); fig.set_facecolor(BG); fn(fig, t, E, None); fig.canvas.draw()
        ff.stdin.write(post(Image.frombuffer("RGBA", (W, H), fig.canvas.buffer_rgba()).convert("RGB"), t, E).tobytes())
    B.plt.close(fig); ff.stdin.close(); ff.wait()
    return sid, int(E.dur * FPS) / FPS


def render():
    from multiprocessing import Pool
    os.makedirs(os.path.join(V2, "out"), exist_ok=True)
    with Pool(4) as pool:
        durs = dict(pool.map(render_escena, ESCENAS))
    mx_items, total = [], 0.0
    for sid, fn, sfx in ESCENAS:
        E = Escena(sid); sfx(E); mx_items.append((sid, total, E)); total += durs[sid]
    mx = Mezcla(total + .2)
    for sid, t0, E in mx_items:
        mx.voz(os.path.join(VID, "audio", sid + ".wav"), t0)
        for name, ts, vol in E.sfx: mx.efecto(name, t0 + ts, vol, seed=int(ts * 10))
        mx.efecto("whoosh", max(0, t0 - .15), .5)
    mx.musica("pulso", vol=.16); wav = os.path.join(V2, "out", "mezcla_full.wav"); mx.guardar(wav)
    lst = os.path.join(V2, "out", "lista_full.txt")
    open(lst, "w").write("".join(f"file 'full_{s}.mp4'\n" for s, _, _ in ESCENAS))
    final = os.path.join(V2, "out", "video_v3_full.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", final], check=True)
    print("listo:", final, round(total, 1), "s")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        only = sys.argv[2:]
        for sid, fn, sfx in ESCENAS:
            if only and sid not in only: continue
            E = Escena(sid); sfx(E)
            for frac in (.2, .5, .8, .97):
                t = E.dur * frac; fig = figura(); fn(fig, t, E, None); fig.canvas.draw()
                img = post(Image.frombuffer("RGBA", (W, H), fig.canvas.buffer_rgba()).convert("RGB"), t, E)
                img.resize((640, 360)).save(os.path.join(V2, "out", f"full_{sid}_{int(frac*100)}.png")); B.plt.close(fig)
            print("ok", sid, flush=True)
    else:
        render()
