"""Efectos de sonido y música de fondo sintetizados con código (sin copyright).

    from sonido import Mezcla
    mx = Mezcla(duracion_s)
    mx.efecto("pop", t=3.2); mx.efecto("whoosh", t=5.0, vol=0.6)
    mx.voz("audio/s01.wav", t=0.0)
    mx.musica(estilo="pulso", vol=0.10)       # se agacha sola bajo la voz
    mx.guardar("mezcla.wav")

Efectos: pop, whoosh, coin, thud, thunder, tick, swoosh_up, ding, scribble, boing, sad_trombone, cash
"""
import subprocess, wave
import numpy as np

SR = 48000


def _env(n, a=0.005, d=None):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4))
    if d: e *= np.exp(-t / d)
    return e


def _noise(n, seed=0):
    return np.random.default_rng(seed).standard_normal(n)


def _lp(x, k):  # filtro paso bajo simple (media móvil exponencial)
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x):
        acc += k * (v - acc); y[i] = acc
    return y


def efecto(nombre, seed=0):
    if nombre == "pop":
        n = int(.12 * SR); t = np.arange(n) / SR
        f = 900 * np.exp(-t * 25) + 300
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, .002, .04)
    if nombre == "boing":
        n = int(.45 * SR); t = np.arange(n) / SR
        f = 220 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, .003, .18) * .8
    if nombre == "whoosh":
        n = int(.55 * SR); t = np.arange(n) / SR
        x = _noise(n, seed); k = .02 + .25 * np.sin(np.pi * t / t[-1]) ** 2
        y = np.empty(n); acc = 0.0
        for i in range(n): acc += k[i] * (x[i] - acc); y[i] = acc
        return y * np.sin(np.pi * t / t[-1]) ** 1.5 * 2.2
    if nombre == "swoosh_up":
        n = int(.4 * SR); t = np.arange(n) / SR
        return np.sin(2 * np.pi * np.cumsum(300 + 1500 * (t / t[-1]) ** 2) / SR) * np.sin(np.pi * t / t[-1]) * .35
    if nombre == "coin":
        n = int(.35 * SR)
        y = sum(np.sin(2 * np.pi * f * np.arange(n) / SR) * a for f, a in ((1975, 1), (2637, .6), (3951, .3)))
        y[int(.06 * SR):] += 0.8 * sum(np.sin(2 * np.pi * f * np.arange(n - int(.06 * SR)) / SR) * a for f, a in ((2637, 1), (3520, .5)))
        return y * _env(n, .001, .09) * .35
    if nombre == "cash":
        return np.concatenate([efecto("coin"), np.zeros(int(.02 * SR))]) + 0
    if nombre == "ding":
        n = int(.9 * SR)
        return sum(np.sin(2 * np.pi * f * np.arange(n) / SR) * a for f, a in ((1318, 1), (2637, .3))) * _env(n, .002, .3) * .4
    if nombre == "thud":
        n = int(.35 * SR); t = np.arange(n) / SR
        return (np.sin(2 * np.pi * np.cumsum(120 * np.exp(-t * 8) + 45) / SR) + .3 * _lp(_noise(n, seed), .05)) * _env(n, .002, .09)
    if nombre == "thunder":
        n = int(1.8 * SR); t = np.arange(n) / SR
        y = _lp(_noise(n, seed), .015) * 6
        crack = _noise(int(.08 * SR), seed + 1) * .6
        y[:len(crack)] += crack
        return y * (np.exp(-t * 1.8) * (1 + .5 * np.sin(2 * np.pi * 7 * t)))
    if nombre == "tick":
        n = int(.03 * SR)
        return np.sin(2 * np.pi * 2400 * np.arange(n) / SR) * _env(n, .0005, .006) * .4
    if nombre == "scribble":
        n = int(.6 * SR); t = np.arange(n) / SR
        x = _noise(n, seed) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 14 * t)))
        return (x - _lp(x, .3)) * .25 * np.sin(np.pi * t / t[-1])
    if nombre == "sad_trombone":
        out = []
        for f0, d in ((392, .3), (370, .3), (349, .3), (330, .9)):
            n = int(d * SR); t = np.arange(n) / SR
            f = f0 * (1 + .01 * np.sin(2 * np.pi * 5 * t))
            ph = 2 * np.pi * np.cumsum(f) / SR
            out.append((np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3 * ph)) * _env(n, .02, d * 1.5) * .25)
        return np.concatenate(out)
    raise ValueError(nombre)


def musica(dur, estilo="pulso", bpm=96, seed=3):
    """Cama musical suave: acordes pad + bajo + pulso ligero. Progresión i-VI-III-VII en La menor."""
    n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n)
    beat = 60 / bpm; bar = 4 * beat
    acordes = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (130.81, 196.0, 261.63), (196.0, 246.94, 293.66)]
    for i in range(int(dur / bar) + 1):
        a, b = int(i * bar * SR), min(n, int((i + 1) * bar * SR))
        if a >= n: break
        tt = t[a:b] - t[a]; env = np.minimum(1, tt / .4) * np.minimum(1, (bar - tt) / .4)
        for f in acordes[i % 4]:
            y[a:b] += (np.sin(2 * np.pi * f * tt) + .3 * np.sin(2 * np.pi * 2 * f * tt + .5)) * env * .06
        y[a:b] += np.sin(2 * np.pi * acordes[i % 4][0] / 2 * tt) * env * .10
    if estilo == "pulso":
        for k in range(int(dur / (beat / 2))):
            a = int(k * beat / 2 * SR); m = min(n - a, int(.05 * SR))
            if m <= 0: break
            y[a:a + m] += _noise(m, seed + k) * _env(m, .001, .01) * (.05 if k % 2 else .03)
    return y


class Mezcla:
    def __init__(self, dur):
        self.n = int(dur * SR); self.fx = np.zeros(self.n); self.vz = np.zeros(self.n); self.mu = None

    def _add(self, buf, x, t, vol):
        a = int(t * SR); x = x[: max(0, self.n - a)]
        if a < self.n and len(x): buf[a:a + len(x)] += x * vol

    def efecto(self, nombre, t, vol=1.0, seed=0):
        self._add(self.fx, efecto(nombre, seed), t, vol)

    def voz(self, path, t=0.0, vol=1.0):
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        self._add(self.vz, np.frombuffer(raw, np.float32).astype(float), t, vol)

    def musica(self, estilo="pulso", vol=0.10):
        self.mu = musica(self.n / SR, estilo) * vol

    def guardar(self, path):
        y = self.vz + self.fx * .5
        if self.mu is not None:
            env = np.abs(self.vz)
            k = int(.25 * SR); env = np.convolve(env, np.ones(k) / k, mode="same")
            duck = 1 - .6 * np.clip(env / (env.max() * .25 + 1e-9), 0, 1)
            y += self.mu * duck
        y = y / max(1e-9, np.abs(y).max()) * .89
        with wave.open(path, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((y * 32767).astype(np.int16).tobytes())
