"""Prueba (01-12-2026): personajes que interactúan ENTRE ELLOS. ~10 s, sin voz.

La orden de $100 llega al bróker («Free trades!»), entra el market maker, los dos se dan la mano por
encima de la cabeza de la orden (pago por flujo de órdenes), la orden protesta, el market maker se la lleva
y Margin anota en rojo. Ilustrativo: sin cifras.

    python3 pruebas/interacciones/demo.py   ->  pruebas/interacciones/out/demo.mp4 + hoja.png
"""
import os, subprocess, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mp

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "herramientas"))
sys.path.insert(0, os.path.join(ROOT, "videos", "01-invest-100-a-month", "v2"))
from personajes import Personaje, escenario
from interacciones import globo, simbolo, apreton, mirar, entra, contagio, camara
from matplotlib import font_manager
FONTS = os.path.join(ROOT, "marca", "fonts")
for f in os.listdir(FONTS):
    if f.endswith((".ttf", ".otf")): font_manager.fontManager.addfont(os.path.join(FONTS, f))
# mismos valores que videos/01-invest-100-a-month/v2/render_v3.py (que no se puede importar sin sus datos)
SERIF, MONO, HAND = "DM Serif Display", "IBM Plex Mono", "Caveat"
BG, PAPER, RED, DIM, MID, GOLD, BLUE = "#12261C", "#F3EBDD", "#E0493D", "#2f5243", "#7FA38F", "#E9C46A", "#8FC1E3"
W, H, FPS = 1920, 1080, 30

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)
DUR = 10.5
SUELO = 230

broker = Personaje("judia", MID, "feliz", ["gafas", "corbata"], semilla=11)
mm = Personaje("caja", GOLD, "chulo", ["chistera", "monoculo"], semilla=23)
orden = Personaje("papel", BLUE, "feliz", semilla=401)
margin = Personaje("lapiz", RED, "neutral", semilla=7)
publico = [Personaje(f, c, "neutral", semilla=50 + i, tam=.55)
           for i, (f, c) in enumerate([("bola", "#8FC1E3"), ("judia", "#B8A3D9"), ("caja", "#7FA38F"),
                                       ("triangulo", "#E9C46A"), ("bola", "#E0493D"), ("judia", "#8FC1E3")])]


def fondo(ax, t):
    ax.add_patch(mp.Rectangle((0, 0), W, H, fc=BG, zorder=-10))
    ax.add_patch(mp.Rectangle((0, 0), W, SUELO, fc="#0e1f16", zorder=-9))
    ax.plot([0, W], [SUELO, SUELO], color=DIM, lw=3, zorder=-8)
    # cartel del decorado: la «app» gratis y la bolsa al fondo
    ax.add_patch(mp.FancyBboxPatch((120, 760), 380, 170, boxstyle="round,pad=0,rounding_size=24", fc="#173326", ec=DIM, lw=3, zorder=-7))
    ax.text(310, 845, "BROKER APP\n$0 COMMISSION", color=PAPER, fontfamily=MONO, fontsize=22, ha="center", va="center",
            fontweight="bold", zorder=-6, linespacing=1.4)
    ax.add_patch(mp.FancyBboxPatch((1420, 760), 380, 170, boxstyle="round,pad=0,rounding_size=24", fc="#2a2614", ec=GOLD, lw=3, zorder=-7))
    ax.text(1610, 845, "WHOLESALER\nORDER FLOW", color=GOLD, fontfamily=MONO, fontsize=22, ha="center", va="center",
            fontweight="bold", zorder=-6, linespacing=1.4)


def frame(t):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    ax = fig.add_axes((0, 0, 1, 1)); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    fondo(ax, t)
    st = escenario(fig)

    # --- posiciones
    xb = 700
    xo, acc_o = entra(t, 0.0, -150, 960, 1.4)
    xm, acc_m = entra(t, 2.6, 2200, 1220, 1.0)
    mira_m = -1
    # 7.0: el market maker se lleva la orden hacia su lado; el bróker se despide contando su parte
    if t > 7.0:
        k = min(1, (t - 7.0) / 0.9); k = k * k * (3 - 2 * k)
        xo = 960 + 380 * k
        xm = 1220 + 380 * k
        acc_o = "temblar" if t < 7.9 else "respirar"
        acc_m = "andar" if t < 7.9 else "respirar"

    # --- público al fondo: se gira y reacciona en cadena cuando la orden grita
    for i, p in enumerate(publico):
        px = 120 + i * 80 if i < 3 else 1600 + (i - 3) * 85
        grita = contagio(t, 6.2, i, 0.12)
        p.emocion = "sorpresa" if grita else "neutral"
        p.dibujar(st, px, SUELO + 90, escala=1, t=t, accion="saltar" if grita and t < 7.5 else "respirar",
                  mira=mirar(px, xo), alpha=.55)

    # --- apretón de manos por encima de la orden (4.3 - 6.0)
    ya = SUELO + 250
    al_b, al_m = apreton(xb, xm, ya, t, 4.3, dur=1.5)

    # --- emociones
    orden.emocion = "feliz"
    if 4.5 < t < 6.2: orden.emocion = "sorpresa"
    if 6.2 <= t < 8.5: orden.emocion = "enfadado"
    if t >= 8.5: orden.emocion = "triste"
    broker.emocion = "feliz" if t < 7.0 else "chulo"
    acc_b = "saludar" if (0.9 < t < 2.2 or 7.2 < t < 8.6) else ("celebrar" if 5.9 < t < 7.0 else "respirar")

    mb = broker.dibujar(st, xb, SUELO, escala=2.3, t=t, accion=acc_b, mira=1, alcanza=al_b)
    # la orden mira a quien habla
    mira_o = -1 if t < 2.9 else (1 if t < 4.4 or t > 6.0 else (-1 if (t * 2) % 2 < 1 else 1))
    mo = orden.dibujar(st, xo, SUELO, escala=1.5, t=t, accion=acc_o, mira=mira_o)
    mmm = mm.dibujar(st, xm, SUELO, escala=2.3, t=t, accion=acc_m, mira=mira_m,
                     alcanza=al_m if al_m else ({"d": (xo + 70, SUELO + 140)} if t > 6.9 else None))

    # --- diálogo
    globo(st, "Trade for FREE!", mb["arriba"], t, 1.0, 2.6, lado=-1, size=32)
    simbolo(st, mo["arriba"], "♥", t, 1.7, 2.7)
    globo(st, "I'll PAY for\nyour orders.", mmm["arriba"], t, 3.4, 4.3, lado=1, size=32)
    simbolo(st, mb["arriba"], "$", t, 3.7, 4.4)
    simbolo(st, mo["arriba"], "?", t, 4.6, 6.0)
    globo(st, "HEY! I'm the\ncustomer!", (mo["arriba"][0], mo["arriba"][1] + 170), t, 6.2, 7.4, grito=True, lado=1, size=30)
    simbolo(st, mb["arriba"], "$", t, 7.3, 8.8)
    globo(st, "Deal.", mmm["arriba"], t, 7.9, 8.9, lado=1, size=32)
    globo(st, "Bye!", mb["arriba"], t, 7.6, 8.6, lado=-1, size=32)

    # --- Margin baja y escribe la nota roja
    if t > 8.6:
        k = min(1, (t - 8.6) / 0.6); k = 1 - (1 - k) ** 3
        yl = H + 50 - (H + 50 - 700) * k
        margin.dibujar(st, 1240, yl, escala=.75, t=t, accion="respirar", angulo=-25)
        nota = "Who's the customer here?"
        n = int(len(nota) * min(1, max(0, (t - 9.1) / 1.0)))
        st.text(640, 860, nota[:n], color=RED, fontfamily=HAND, fontsize=46, ha="left", va="center", zorder=96, rotation=3)

    # cámara: se acerca al apretón y vuelve a abrir para la nota de Margin
    if t < 6.9:
        camara([ax, st], t, 3.0, 5.0, 1.0, 1.3, foco=(960, 560))
    else:  # se aleja mientras el market maker se lleva la orden
        camara([ax, st], t, 7.9, 6.9, 1.0, 1.3, foco=(960, 560))
    fig.canvas.draw()
    img = np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()
    plt.close(fig)
    return img


def main():
    mp4 = os.path.join(OUT, "demo.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", mp4],
                          stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    claves = {int(s * FPS) for s in (1.8, 3.8, 5.2, 6.6, 8.0, 10.2)}
    hojas = []
    for i in range(n):
        img = frame(i / FPS)
        ff.stdin.write(img.tobytes())
        if i in claves:
            hojas.append(img[::2, ::2])
    ff.stdin.close(); ff.wait()
    hoja = np.vstack([np.hstack(hojas[j:j + 2]) for j in range(0, len(hojas), 2)])
    plt.imsave(os.path.join(OUT, "hoja.png"), hoja)
    print(mp4)


if __name__ == "__main__":
    main()
