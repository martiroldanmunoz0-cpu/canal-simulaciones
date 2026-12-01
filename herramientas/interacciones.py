"""Interacciones ENTRE personajes (idea del usuario, 01-12-2026).

Piezas para que los personajes de cada guion se relacionen entre sí, no solo con gráficas y decorado.
Inspirado en el motor del otro canal del usuario (Youtube-auto, gente.mjs / escenario.mjs), reescrito
en nuestro estilo. NO es una biblioteca de escenas: son gestos que cada vídeo combina a su manera.

    from interacciones import globo, simbolo, mareo, apreton, mirar, contagio, entra, empujon, persecucion
    m = a.dibujar(st, x, y, t=t, alcanza=apreton(a_x, b_x, y_mano, t, t0))  # dos personajes se dan la mano
    globo(st, "I'll take it!", m["arriba"], t, t0)                            # bocadillo que sale de su cabeza
    simbolo(st, m["arriba"], "?", t, t0)                                      # ! ? ♥ $ sobre la cabeza

Todas las funciones trabajan en segundos (t) y píxeles del escenario 1920x1080.
"""
import math
import matplotlib.patches as mp

INK = "#12261C"
PAPER = "#F3EBDD"
RED = "#E0493D"
GOLD = "#E9C46A"


def _cl(x):
    return max(0.0, min(1.0, x))


def _back(x):  # entrada con rebote
    x = _cl(x); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def _ease(x):
    x = _cl(x)
    return x * x * (3 - 2 * x)


# ------------------------------------------------------------------ hablar
def globo(st, texto, punta, t, t0, t1=None, size=26, grito=False, lado=1, color=PAPER, tinta=INK, fuente="IBM Plex Mono"):
    """Bocadillo que sale de `punta` (p. ej. m["arriba"] de quien habla). grito=True: borde en picos y rojo.
    lado: 1 el bocadillo va a la derecha de la cabeza, -1 a la izquierda. t1: momento en que desaparece."""
    if t < t0 or (t1 is not None and t > t1 + 0.25):
        return
    k = _back((t - t0) / 0.3) if t1 is None or t <= t1 else 1 - _ease((t - t1) / 0.25)
    if k <= 0.01:
        return
    px, py = punta
    lineas = texto.split("\n")
    w = (max(len(l) for l in lineas) * size * 0.80 + 56) * k
    h = (size * 1.55 * len(lineas) + 34) * k
    cx, by = px + lado * (w / 2 + 10), py + 46
    z = 90
    if grito:  # estrella de bordes en pico
        import numpy as np
        n = 18; ang = np.linspace(0, 2 * math.pi, 2 * n, endpoint=False)
        rx, ry = w * 0.62 + 24 * k, h * 0.62 + 24 * k
        pts = [(cx + math.cos(a) * rx * (1 if i % 2 else 0.86), by + h / 2 + math.sin(a) * ry * (1 if i % 2 else 0.80))
               for i, a in enumerate(ang)]
        st.add_patch(mp.Polygon(pts, fc="#FFF4D6", ec=RED, lw=4, zorder=z))
        tinta = RED
    else:
        st.add_patch(mp.FancyBboxPatch((cx - w / 2, by), w, h, boxstyle="round,pad=0,rounding_size=22",
                                       fc=color, ec=tinta, lw=3, zorder=z))
        st.add_patch(mp.Polygon([(cx - lado * w * 0.30, by + 3), (cx - lado * w * 0.12, by + 3), (px + lado * 6, py + 8)],
                                fc=color, ec=tinta, lw=3, zorder=z - 1))
        st.add_patch(mp.Rectangle((cx - lado * w * 0.30 - 2, by - 1), w * 0.18 + 4, 6, fc=color, ec="none", zorder=z + 0.5))
    st.text(cx, by + h / 2, texto, fontsize=size * k, color=tinta, fontfamily=fuente, ha="center", va="center",
            fontweight="bold", zorder=z + 2, linespacing=1.25)


def simbolo(st, arriba, s, t, t0, t1=None, size=70, color=None):
    """Símbolo que salta sobre la cabeza: '!' sorpresa, '?' duda, '♥' cariño, '$' dinero, '#!' enfado."""
    if t < t0 or (t1 is not None and t > t1):
        return
    k = _back((t - t0) / 0.25)
    x, y = arriba
    y += 55 + abs(math.sin((t - t0) * 7)) * 10
    col = color or {"♥": RED, "$": "#7BC47F"}.get(s, GOLD)
    st.text(x + 30, y, s, fontsize=size * k, color=col, ha="center", va="center", fontweight="bold",
            fontfamily="DejaVu Sans", zorder=95,
            path_effects=[__import__("matplotlib.patheffects", fromlist=["x"]).withStroke(linewidth=6, foreground=INK)])


def mareo(st, arriba, t, r=45):
    """Estrellitas girando sobre la cabeza (golpe, empujón, susto)."""
    x, y = arriba
    for i in range(3):
        a = t * 5 + i * 2.1
        st.text(x + math.cos(a) * r, y + 28 + math.sin(a) * r * 0.3, "★", fontsize=22, color=GOLD, ha="center",
                va="center", zorder=94, fontfamily="DejaVu Sans")


# ------------------------------------------------------------------ gestos entre dos
def mirar(x_yo, x_otro):
    """Hacia dónde debe mirar un personaje para mirar a otro (para el parámetro mira)."""
    return 1 if x_otro >= x_yo else -1


def apreton(x_a, x_b, y_mano, t, t0, dur=1.4):
    """Darse la mano. Devuelve (alcanza_a, alcanza_b): pásalos a cada personaje en `alcanza`.
    Los dos deben mirarse (mira=mirar(...)): se usa la mano de delante ("d") de cada uno.
    Las dos manos van al punto medio y se sacuden arriba y abajo durante `dur` segundos."""
    if t < t0:
        return None, None
    k = _ease((t - t0) / 0.35)
    xm = (x_a + x_b) / 2
    sacude = math.sin((t - t0) * 16) * 14 if t0 + 0.35 < t < t0 + dur else 0
    y = y_mano + sacude
    if t > t0 + dur + 0.35:
        return None, None
    if t > t0 + dur:
        k = 1 - _ease((t - t0 - dur) / 0.35)
    xa = x_a + (xm - x_a) * k
    xb = x_b + (xm - x_b) * k
    return {"d": (xa, y)}, {"d": (xb, y)}


def empujon(t, t0, x0, dist=160, dur=0.35):
    """Posición x de quien RECIBE un empujón: sale despedido `dist` px y frena. Devuelve (x, ángulo)."""
    if t < t0:
        return x0, 0
    k = _cl((t - t0) / dur)
    s = 1 - (1 - k) ** 3
    ang = -18 * math.sin(math.pi * k) * (1 if dist > 0 else -1)
    return x0 + dist * s, ang


def persecucion(t, t0, x0, x1, dur, ventaja=180):
    """Uno huye y otro le persigue. Devuelve (x_huye, x_persigue)."""
    k = _ease((t - t0) / dur)
    xh = x0 + (x1 - x0) * k
    return xh, xh - ventaja * (1 if x1 > x0 else -1) * (1 - 0.35 * math.sin(math.pi * k))


def entra(t, t0, x_fuera, x_dentro, dur=0.8):
    """Entrar andando en el plano. Devuelve (x, accion)."""
    k = _cl((t - t0) / dur)
    if k >= 1:
        return x_dentro, "respirar"
    return x_fuera + (x_dentro - x_fuera) * _ease(k), "andar"


# ------------------------------------------------------------------ cámara
def camara(axes, t, t0, t1, z0=1.0, z1=1.2, foco=(960, 540), W=1920, H=1080):
    """Zoom lento hacia quien habla. Pásale TODOS los ejes (fondo y escenario) al final del fotograma."""
    d = t1 - t0 if abs(t1 - t0) > 1e-6 else 1e-6   # t1 < t0 sirve para alejarse desde el foco
    k = _ease((t - t0) / d)
    z = z0 + (z1 - z0) * k
    fx = W / 2 + (foco[0] - W / 2) * k; fy = H / 2 + (foco[1] - H / 2) * k
    w, h = W / z, H / z
    x0 = min(max(fx - w / 2, 0), W - w); y0 = min(max(fy - h / 2, 0), H - h)
    for ax in axes:
        ax.set_xlim(x0, x0 + w); ax.set_ylim(y0, y0 + h)


# ------------------------------------------------------------------ grupo
def contagio(t, t0, i, retraso=0.18):
    """Reacción en cadena: el personaje i reacciona `retraso` s después del anterior (pánico que se contagia,
    ola de aplausos, todos giran la cabeza). Devuelve True si al personaje i ya le ha llegado."""
    return t >= t0 + i * retraso
