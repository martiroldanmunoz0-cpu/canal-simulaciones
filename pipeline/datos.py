"""Datos compartidos del canal: data/*.json en el repo. Los lee el panel (web/) y los escriben los workflows."""
import json, os, re
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
ET = ZoneInfo("America/New_York")
DIAS = {"lun": 0, "mar": 1, "mie": 2, "mié": 2, "jue": 3, "vie": 4, "sab": 5, "sáb": 5, "dom": 6}


def ahora():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def leer(nombre, defecto):
    p = os.path.join(DATA, nombre)
    if not os.path.exists(p):
        return defecto
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def guardar(nombre, valor):
    os.makedirs(DATA, exist_ok=True)
    with open(os.path.join(DATA, nombre), "w", encoding="utf-8") as f:
        json.dump(valor, f, ensure_ascii=False, indent=1)
        f.write("\n")


def historial(id_, titulo, decision, nota=""):
    h = leer("historial.json", [])
    h.append({"fecha": ahora(), "id": id_, "titulo": titulo, "decision": decision, "nota": nota})
    guardar("historial.json", h[-500:])


def problema(titulo, detalle="", id_=None):
    p = leer("problemas.json", [])
    p.append({"fecha": ahora(), "titulo": titulo, "detalle": detalle, "id": id_, "resuelto": False})
    guardar("problemas.json", p)


def gasto(concepto, usd, tokens_in=0, tokens_out=0):
    g = leer("gasto.json", [])
    g.append({"fecha": ahora(), "concepto": concepto, "usd": round(usd, 5), "in": tokens_in, "out": tokens_out})
    guardar("gasto.json", g)


# ---------------- anti-repetición
STOP = set("the a an of to in for and or i is are was my your how what why with on at by it this that".split())


def palabras(t):
    return {w for w in re.sub(r"[^a-z0-9$ ]", " ", str(t or "").lower()).split() if len(w) > 2 and w not in STOP}


def parecido(a, b):
    A, B = palabras(a), palabras(b)
    return len(A & B) / max(1, len(A | B))


def repeticiones(titulo, tema, excluir_id=None):
    """Lo ya publicado, programado, aprobado o en marcha en el panel, más todo lo que hay en el canal de YouTube."""
    out = []
    yo = next((v for v in leer("videos.json", []) if v.get("id") == excluir_id), {}) if excluir_id else {}
    for v in leer("videos.json", []):
        if v.get("id") == excluir_id or v.get("estado") in ("descartado", "eliminado"):
            continue
        if excluir_id and (v.get("de") == excluir_id or v["id"] == yo.get("de") or (v.get("de") and v.get("de") == yo.get("de"))):
            continue  # un Short y su vídeo largo (o Shorts hermanos) tratan el mismo tema a propósito
        if tema and v.get("tema") == tema:
            out.append(f'"{v["titulo"]}" (mismo tema)')
        elif parecido(titulo, v.get("titulo")) >= 0.45:
            out.append(f'"{v["titulo"]}" (título parecido)')
    for c in leer("canal.json", {}).get("videos", []):
        if c.get("id") and any(v.get("youtube_id") == c["id"] for v in leer("videos.json", [])):
            continue
        if parecido(titulo, c.get("titulo")) >= 0.45:
            out.append(f'"{c["titulo"]}" (ya en el canal)')
    return out


# ---------------- franjas de subida
# Norma del usuario (01-12-2026): como máximo 1 vídeo largo y 2 Shorts al día (día de EE. UU., hora del Este).
LIMITE_DIARIO = {"largo": 1, "short": 2}


def limite_diario(tipo):
    return leer("config.json", {}).get("limite_diario", LIMITE_DIARIO).get(tipo, LIMITE_DIARIO.get(tipo, 1))


def dia_et(iso):
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(ET).date()


def subidas_del_dia(dia, tipo, excluir_id=None):
    """Cuántos vídeos de ese tipo hay ya aprobados, programados o publicados ese día (hora del Este)."""
    n = 0
    for v in leer("videos.json", []):
        cuando = v.get("programado_para") or v.get("publicado_en")
        if (v.get("id") != excluir_id and cuando and v.get("tipo", "largo") == tipo
                and v.get("estado") in ("aprobado", "programado", "publicado") and dia_et(cuando) == dia):
            n += 1
    return n


def cabe_ese_dia(iso, tipo, excluir_id=None):
    return subidas_del_dia(dia_et(iso), tipo, excluir_id) < limite_diario(tipo)


def siguiente_franja(ocupadas=None, tipo="largo", despues_de=None):
    cfg = leer("config.json", {})
    franjas = cfg.get("franjas_shorts" if tipo == "short" else "franjas", [])
    if not franjas:
        return None
    if ocupadas is None:
        ocupadas = {v["programado_para"][:13] for v in leer("videos.json", [])
                    if v.get("programado_para") and v.get("estado") in ("aprobado", "programado", "publicado")}
    margen = timedelta(minutes=cfg.get("margen_minutos", 45))
    now = datetime.now(ET)
    if despues_de:  # p. ej. un Short sale después de su vídeo largo
        now = max(now, datetime.fromisoformat(despues_de.replace("Z", "+00:00")).astimezone(ET))
    for i in range(120):
        dia = (now + timedelta(days=i)).date()
        for f in sorted(franjas, key=lambda f: f["hora"]):
            if DIAS[f["dia"]] != dia.weekday():
                continue
            hh, mm = map(int, f["hora"].split(":"))
            t = datetime(dia.year, dia.month, dia.day, hh, mm, tzinfo=ET)
            iso = t.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
            if t > now + margen and iso[:13] not in ocupadas and cabe_ese_dia(iso, tipo):
                return iso
    return None
