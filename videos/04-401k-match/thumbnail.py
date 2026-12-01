"""Miniatura del vídeo 04 (1280x720): el 3 % que deja escapar el dinero gratis."""
import math
import matplotlib.patches as mp
import render_401k as V
from render_v3 import figura, BG, PAPER, GOLD, RED, SERIF, MONO
from personajes import escenario, Personaje

fig = figura(); st = escenario(fig)
st.add_patch(mp.Rectangle((0, 0), 1920, 1080, fc="#173027", zorder=-9))
st.add_patch(mp.Rectangle((0, 0), 1920, 230, fc="#10221b", zorder=-8))
# tarro (el 401k) con un agujero por el que se caen las monedas
st.add_patch(mp.FancyBboxPatch((180, 250), 520, 600, boxstyle="round,pad=0,rounding_size=70", fc="#cfe8e0", ec=PAPER, lw=8, alpha=.22, zorder=30))
st.add_patch(mp.Rectangle((230, 850), 420, 60, fc="#8a7a5c", ec=PAPER, lw=5, zorder=31))
st.text(440, 960, "YOUR 401(k)", fontsize=46, color=PAPER, fontfamily=MONO, ha="center", fontweight="bold", zorder=32)
for i, (x, y) in enumerate([(320, 330), (450, 320), (560, 340), (380, 450), (510, 460)]):
    V.moneda(st, x, y, "$", r=58)
st.add_patch(mp.Ellipse((700, 330), 40, 90, fc="#050a08", zorder=33))
for i, (x, y) in enumerate([(800, 300), (900, 210), (980, 110)]):
    V.moneda(st, x, y, "$", r=50, alpha=1 - i * .18)
st.text(440, 640, "3%", fontsize=190, color=RED, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=40)
Personaje("judia", "#e0a458", "panico", ["corbata", "sudor"], semilla=411).dibujar(st, 1010, 330, escala=2.0, t=.3, accion="temblar", mira=-1)
st.text(1440, 870, "FREE", fontsize=150, color=GOLD, fontfamily=SERIF, ha="center", va="center", rotation=-3, zorder=90)
st.text(1440, 640, "MONEY?", fontsize=150, color=GOLD, fontfamily=SERIF, ha="center", va="center", rotation=-3, zorder=90)
st.text(1500, 170, "-$169,000", fontsize=100, color=RED, fontfamily=MONO, ha="center", va="center", fontweight="bold", zorder=90)
fig.savefig("thumbnail.png", dpi=100 * 1280 / 1920); print("ok")
