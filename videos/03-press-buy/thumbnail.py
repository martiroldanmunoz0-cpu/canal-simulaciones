"""Miniatura del vídeo 03 (1280x720)."""
import render_pb as R
import matplotlib.patches as mp
from render_v3 import figura, BG, PAPER, GOLD, RED, SERIF, MONO
from personajes import escenario

fig = figura(); ax = R._capa(fig); R._grad(ax, [(0, "#0c1420"), (1, "#22324a")]); R._ciudad(ax, 0, "#141c2a", 0, escala=1.4, seed=41, z=-9.2); R.velo(ax, .3)
st = escenario(fig)
R.telefono(st, 420, 560, 1.55, 10, 0.1)
R.MAYORISTA.dibujar(st, 1480, 120, escala=2.0, t=.3, accion="celebrar", mira=-1)
for i, (x, y) in enumerate([(1200, 470), (1720, 520), (1270, 280), (1740, 300), (1110, 150)]):
    st.add_patch(mp.Circle((x, y), 46, fc=GOLD, ec=BG, lw=4, zorder=60)); st.text(x, y, "$", fontsize=48, color=BG, fontfamily=SERIF, ha="center", va="center", zorder=61)
fig.text(.62, .86, "WHO GOT", fontsize=120, color=PAPER, fontfamily=SERIF, ha="center", va="center")
fig.text(.62, .69, "PAID?", fontsize=170, color=GOLD, fontfamily=SERIF, ha="center", va="center", rotation=-3)
fig.savefig("thumbnail.png", dpi=100 * 1280 / 1920); print("ok")
