"""Motor de personajes: crea personajes nuevos a partir de piezas, para cada guion.

No hay catálogo cerrado. Un personaje = forma + color + ojos/boca (emoción) + accesorios + acción.
Se dibuja sobre un "escenario" en píxeles que cubre toda la imagen, así puede pisar gráficas,
caerse de una línea, esconderse detrás de objetos, etc.

    from personajes import Personaje, escenario, en_pixeles
    st = escenario(fig)                                  # capa encima de todo, coords en píxeles
    p = Personaje(forma="judia", color="#E0493D", emocion="panico", accesorios=["sudor"])
    p.dibujar(st, x, y, escala=1.0, t=t, accion="andar")
    x, y = en_pixeles(ax, fig, xdata, ydata)             # posar un personaje sobre un punto de una gráfica

Formas: judia, bola, caja, triangulo, alto, lapiz, nube, papel, moneda, gota
Emociones: feliz, neutral, sorpresa, panico, triste, dormido, chulo, enfadado
Accesorios: chistera, gafas, monoculo, corbata, gorra, sudor, zzz, maletin, bigote, pajarita, lagrimas
Acciones: quieto, respirar, andar, saltar, caer, temblar, señalar, saludar, huir, celebrar

Interacción entre personajes (ver `interacciones.py`):
    p.dibujar(..., brazos=(ang_izq, ang_der))            # ángulos a mano (grados; 0 = hacia delante)
    p.dibujar(..., alcanza={"d": (x, y), "i": (x, y)})   # la mano llega a ese punto (brazo elástico)
    manos = p.dibujar(...)                               # devuelve {"i": (x, y), "d": (x, y), "cabeza": (x, y), "alto": px}
"""
import math
import numpy as np
import matplotlib.patches as mp
from matplotlib.path import Path
from matplotlib.transforms import Affine2D

INK = "#12261C"


def escenario(fig, W=1920, H=1080):
    st = fig.add_axes((0, 0, 1, 1), facecolor="none", zorder=50)
    st.set_xlim(0, W); st.set_ylim(0, H); st.axis("off")
    st._W, st._H = W, H
    return st


def en_pixeles(ax, fig, x, y):
    """Punto de datos de una gráfica -> píxeles del escenario."""
    if not isinstance(x, (int, float, np.floating, np.integer)):  # fechas (pandas / datetime) -> número de matplotlib
        import matplotlib.dates as mdates
        x = mdates.date2num(x)
    disp = ax.transData.transform((x, y))
    W, H = fig.get_size_inches() * fig.dpi
    return disp[0] * 1920 / W, disp[1] * 1080 / H


class Personaje:
    def __init__(self, forma="judia", color="#7FA38F", emocion="feliz", accesorios=(), tam=1.0, piernas=True, brazos=True, semilla=0):
        self.forma, self.color, self.emocion = forma, color, emocion
        self.acc = list(accesorios); self.tam = tam
        self.piernas, self.brazos = piernas, brazos
        self.fase = (semilla * 0.37) % 1.0

    # ------------------------------------------------------------------ geometría base (unidades: px a escala 1)
    def _cuerpo(self):
        f = self.forma
        if f == "judia":    return mp.FancyBboxPatch((-34, 0), 68, 120, boxstyle="round,pad=0,rounding_size=34"), 120, 34
        if f == "alto":     return mp.FancyBboxPatch((-28, 0), 56, 160, boxstyle="round,pad=0,rounding_size=28"), 160, 28
        if f == "bola":     return mp.Circle((0, 55), 55), 110, 55
        if f == "caja":     return mp.FancyBboxPatch((-46, 0), 92, 100, boxstyle="round,pad=0,rounding_size=14"), 100, 46
        if f == "triangulo":return mp.Polygon([(-62, 0), (62, 0), (0, 150)]), 150, 40
        if f == "moneda":   return mp.Circle((0, 50), 50), 100, 50
        if f == "gota":
            v = [(0, 130), (40, 60), (40, 30), (0, 0), (-40, 30), (-40, 60), (0, 130)]
            c = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.CURVE4]
            return mp.PathPatch(Path(v, c)), 130, 40
        if f == "papel":    return mp.Rectangle((-55, 0), 110, 140), 140, 55
        if f == "nube":     return None, 110, 90
        if f == "lapiz":    return mp.Rectangle((-28, 60), 56, 200), 300, 28
        raise ValueError(f)

    # ------------------------------------------------------------------ dibujo
    def dibujar(self, st, x, y, escala=1.0, t=0.0, accion="respirar", mira=1, angulo=0.0, alpha=1.0,
                brazos=None, alcanza=None):
        s = escala * self.tam
        ph = (t * 6 + self.fase) * 2 * math.pi       # ~6 ciclos por unidad de t (t = segundos/escena)
        dy, rot, leg = 0.0, angulo, 0.0
        arm_l, arm_r = -30, -30
        if accion == "respirar": dy = 2 * math.sin(ph / 2)
        elif accion == "andar":  dy = abs(math.sin(ph)) * 6; leg = math.sin(ph) * 9; rot += math.sin(ph) * 3
        elif accion == "huir":   dy = abs(math.sin(ph * 1.6)) * 10; leg = math.sin(ph * 1.6) * 14; rot += -10 * mira; arm_l = arm_r = 40
        elif accion == "saltar": dy = abs(math.sin(ph / 2)) * 45; arm_l = arm_r = 50
        elif accion == "celebrar": dy = abs(math.sin(ph / 1.5)) * 30; arm_l = arm_r = 70
        elif accion == "temblar": x += math.sin(ph * 5) * 4
        elif accion == "caer":   rot += 75 * mira; arm_l = arm_r = 60
        elif accion == "señalar": arm_r = 35
        elif accion == "saludar": arm_r = 60 + 25 * math.sin(ph)
        if brazos is not None:
            arm_l, arm_r = brazos
        lt = Affine2D().scale(s * mira, s).rotate_deg(rot).translate(x, y + dy * s)
        tr = lt + st.transData
        add = lambda p, z=0: (p.set_transform(tr), p.set_alpha(alpha), p.set_zorder(60 + z), st.add_patch(p))
        col = self.color
        body, h, w = self._cuerpo()
        # piernas
        if self.piernas and self.forma not in ("nube", "lapiz", "papel"):
            for sx, sg in ((-14, 1), (14, -1)):
                add(mp.FancyBboxPatch((sx - 6, -24 + max(0, sg * leg)), 12, 26, boxstyle="round,pad=0,rounding_size=6", fc=col, ec="none"), -1)
        # brazos
        manos = {}
        alcanza = alcanza or {}
        inv = lt.inverted()
        for side, ang, k in ((-1, arm_l, "i"), (1, arm_r, "d")):
            bx, by = side * (w - 2), h * 0.45
            L = 34
            if k in alcanza:                          # estira el brazo hasta el punto (brazo de goma, máx. 3x)
                lx, ly = inv.transform(alcanza[k])
                ang = math.degrees(math.atan2(ly - by, (lx - bx) * side))
                L = min(max(math.hypot(lx - bx, ly - by), 20), 34 * 3)
            ex, ey = bx + side * L * math.cos(math.radians(ang)), by + L * math.sin(math.radians(ang))
            manos[k] = tuple(lt.transform((ex, ey)))
            if self.brazos and self.forma not in ("nube", "moneda", "gota"):
                add(mp.PathPatch(Path([(bx, by), (ex, ey)]), ec=col, lw=9 * s, capstyle="round", fill=False), -1)
        # cuerpo
        if self.forma == "nube":
            for cx, cy, r in ((-45, 45, 42), (5, 70, 52), (52, 48, 40)):
                add(mp.Circle((cx, cy), r, fc=col, ec="none"))
            add(mp.FancyBboxPatch((-85, 0), 175, 50, boxstyle="round,pad=0,rounding_size=25", fc=col, ec="none"))
        else:
            body.set_facecolor(col); body.set_edgecolor("none"); add(body)
        if self.forma == "lapiz":
            add(mp.Polygon([(-28, 60), (28, 60), (0, 0)], fc="#E9C46A", ec="none"))
            add(mp.Polygon([(-9, 19), (9, 19), (0, 0)], fc=INK, ec="none"), 1)
            add(mp.Rectangle((-28, 245), 56, 14, fc="#C9B79C", ec="none"), 1)
            add(mp.FancyBboxPatch((-28, 259), 56, 30, boxstyle="round,pad=0,rounding_size=8", fc="#F3EBDD", ec="none"), 1)
        if self.forma == "papel":
            for k in range(3):
                add(mp.Rectangle((-38, 112 - k * 17), 76 - (k == 2) * 20, 4, fc="#C9B79C", ec="none"), 1)
        if self.forma == "moneda":
            add(mp.Circle((0, 50), 42, fc="none", ec=INK, lw=3 * s, alpha=0.35), 1)
        # cara
        fy = {"judia": 82, "alto": 112, "bola": 66, "caja": 66, "triangulo": 62, "moneda": 56, "gota": 50,
              "papel": 60, "nube": 66, "lapiz": 200}[self.forma]
        self._cara(add, fy, s, ph)
        self._accesorios(add, fy, h, w, s, ph)
        manos["cabeza"] = tuple(lt.transform((0, fy)))
        manos["arriba"] = tuple(lt.transform((0, h)))
        manos["alto"] = h * s
        return manos

    def _cara(self, add, fy, s, ph):
        e = self.emocion
        parpadeo = (ph % (2 * math.pi * 3)) < 0.25
        if e == "dormido" or parpadeo:
            for ex in (-11, 11):
                add(mp.PathPatch(Path([(ex - 7, fy), (ex + 7, fy)]), ec=INK, lw=5 * s, fill=False, capstyle="round"), 2)
        else:
            r = 8 if e in ("sorpresa", "panico") else 6
            for ex in (-11, 11):
                add(mp.Circle((ex, fy), r, fc=INK, ec="none"), 2)
            if e in ("sorpresa", "panico", "feliz"):
                for ex in (-8, 14):
                    add(mp.Circle((ex, fy + 3), 2.2, fc="white", ec="none"), 3)
        if e == "enfadado":
            for ex, sg in ((-11, 1), (11, -1)):
                add(mp.PathPatch(Path([(ex - 9, fy + 14 + 4 * sg), (ex + 9, fy + 14 - 4 * sg)]), ec=INK, lw=4 * s, fill=False), 2)
        my = fy - 24
        if e in ("feliz", "chulo"):
            v = [(-10, my + 4), (0, my - 6), (10, my + 4)] if e == "feliz" else [(-8, my), (2, my - 4), (12, my + 3)]
            add(mp.PathPatch(Path(v, [Path.MOVETO, Path.CURVE3, Path.CURVE3]), ec=INK, lw=4 * s, fill=False, capstyle="round"), 2)
        elif e in ("sorpresa", "panico"):
            add(mp.Ellipse((0, my), 14, 18, fc=INK, ec="none"), 2)
        elif e in ("triste", "enfadado"):
            add(mp.PathPatch(Path([(-10, my - 4), (0, my + 5), (10, my - 4)], [Path.MOVETO, Path.CURVE3, Path.CURVE3]), ec=INK, lw=4 * s, fill=False), 2)
        elif e == "dormido":
            add(mp.Ellipse((0, my), 12, 9, fc=INK, ec="none"), 2)
        else:
            add(mp.PathPatch(Path([(-8, my), (8, my)]), ec=INK, lw=4 * s, fill=False, capstyle="round"), 2)

    def _accesorios(self, add, fy, h, w, s, ph):
        for a in self.acc:
            if a == "chistera":
                add(mp.Rectangle((-34, h - 4), 68, 10, fc="#0b1711", ec="#E9C46A", lw=2), 3)
                add(mp.Rectangle((-22, h + 6), 44, 40, fc="#0b1711", ec="#E9C46A", lw=2), 3)
                add(mp.Rectangle((-22, h + 6), 44, 7, fc="#E0493D", ec="none"), 4)
            elif a == "gorra":
                add(mp.Wedge((0, h - 8), 34, 0, 180, fc="#E0493D", ec="none"), 3)
                add(mp.Rectangle((0, h - 10), 46, 7, fc="#E0493D", ec="none"), 3)
            elif a == "gafas":
                for ex in (-13, 13):
                    add(mp.Circle((ex, fy), 12, fc="none", ec=INK, lw=3 * s), 3)
                add(mp.PathPatch(Path([(-1, fy), (1, fy)]), ec=INK, lw=3 * s, fill=False), 3)
            elif a == "monoculo":
                add(mp.Circle((11, fy), 13, fc="none", ec=INK, lw=3 * s), 3)
            elif a == "corbata":
                add(mp.Polygon([(0, fy - 40), (-9, fy - 58), (0, fy - 80), (9, fy - 58)], fc="#E0493D", ec="none"), 3)
            elif a == "pajarita":
                add(mp.Polygon([(0, fy - 42), (-14, fy - 34), (-14, fy - 50)], fc="#E9C46A", ec="none"), 3)
                add(mp.Polygon([(0, fy - 42), (14, fy - 34), (14, fy - 50)], fc="#E9C46A", ec="none"), 3)
            elif a == "bigote":
                add(mp.Ellipse((-7, fy - 14), 16, 7, fc=INK, ec="none"), 3)
                add(mp.Ellipse((7, fy - 14), 16, 7, fc=INK, ec="none"), 3)
            elif a == "sudor":
                k = (math.sin(ph) + 1) * 4
                for sx, yy in ((w + 10, h - 10 - k), (-w - 10, h - 25 - k)):
                    add(mp.Ellipse((sx, yy), 9, 14, fc="#9fd3ff", ec="none"), 3)
            elif a == "lagrimas":
                k = (ph % (2 * math.pi)) / (2 * math.pi) * 30
                for ex in (-11, 11):
                    add(mp.Ellipse((ex, fy - 10 - k), 6, 9, fc="#9fd3ff", ec="none"), 3)
            elif a == "zzz":
                k = (ph % (2 * math.pi)) / (2 * math.pi)
                from matplotlib.textpath import TextPath
                for j, zz in enumerate(("z", "z")):
                    tp = TextPath((w + 10 + j * 20 + k * 14, h + j * 22 + k * 30), zz, size=26 - j * 4)
                    add(mp.PathPatch(tp, fc=self.color, ec="none"), 3)
            elif a == "maletin":
                add(mp.Rectangle((w + 6, 18), 44, 32, fc="#8B5E3C", ec="none"), 3)
                add(mp.Rectangle((w + 20, 50), 16, 7, fc="none", ec="#8B5E3C", lw=3), 3)
