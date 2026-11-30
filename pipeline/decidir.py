"""Aplica una decisión del panel.

    python3 pipeline/decidir.py <id> <decision> [nota]

decision: si | no | cambios | crear | idea_no
Escribe en GITHUB_OUTPUT `publicar=1` cuando hay que lanzar la subida.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from datos import leer, guardar, historial, problema, repeticiones, siguiente_franja, ahora


def salida(k, v):
    p = os.environ.get("GITHUB_OUTPUT")
    if p:
        with open(p, "a") as f:
            f.write(f"{k}={v}\n")
    print(f"{k}={v}")


def slug(t):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", t.lower())).strip("-")[:48]


def main():
    id_, decision = sys.argv[1], sys.argv[2]
    nota = sys.argv[3] if len(sys.argv) > 3 else ""
    videos = leer("videos.json", [])

    if decision in ("alerta_si", "alerta_no"):
        alertas = leer("alertas.json", [])
        al = next((a for a in alertas if a["id"] == id_), None)
        if not al:
            sys.exit(f"No existe la alerta {id_}")
        if decision == "alerta_no":
            al["estado"] = "descartada"; historial(id_, al["titular"], "noticia descartada", nota)
        else:
            n = max([int(v["id"][:2]) for v in videos if re.match(r"^\d\d-", v["id"])] + [0]) + 1
            vid = f"{n:02d}-{slug(al['idea_video'])}"
            videos.append({"id": vid, "titulo": al["idea_video"], "serie": al.get("serie", "Why It Moved"), "tema": slug(al["idea_video"]),
                           "estado": "en_marcha", "pasos": {}, "urgente": True, "alerta": al,
                           "paso_actual": "URGENTE (noticia bomba): esperando a Claude («haz los vídeos en marcha»)",
                           "creado": ahora(), "actualizado": ahora()})
            al["estado"] = "aprobada"; al["video_id"] = vid
            historial(vid, al["idea_video"], "hacer vídeo de noticia bomba")
        guardar("alertas.json", alertas); guardar("videos.json", videos)
        return

    if decision in ("crear", "idea_no"):
        ideas = leer("ideas.json", [])
        idea = next((i for i in ideas if i["id"] == id_), None)
        if not idea:
            sys.exit(f"No existe la idea {id_}")
        if decision == "idea_no":
            idea["estado"] = "descartada"
            historial(id_, idea["titulo"], "idea descartada", nota)
        else:
            rep = repeticiones(idea["titulo"], idea.get("tema"))
            if rep:
                problema(f"Idea repetida: {idea['titulo']}", "Se parece a " + ", ".join(rep), id_)
                idea["estado"] = "repetida"
                historial(id_, idea["titulo"], "no se crea: repetida", ", ".join(rep))
            else:
                n = max([int(v["id"][:2]) for v in videos if re.match(r"^\d\d-", v["id"])] + [0]) + 1
                vid = f"{n:02d}-{slug(idea['titulo'])}"
                videos.append({"id": vid, "titulo": idea["titulo"], "serie": idea.get("serie", ""), "tema": idea.get("tema", ""),
                               "estado": "en_marcha", "pasos": {}, "paso_actual": "Esperando a Claude (di «haz los vídeos en marcha»)",
                               "idea": idea, "creado": ahora(), "actualizado": ahora()})
                idea["estado"] = "creada"; idea["video_id"] = vid
                historial(vid, idea["titulo"], "crear")
        guardar("ideas.json", ideas); guardar("videos.json", videos)
        return

    v = next((x for x in videos if x["id"] == id_), None)
    if not v:
        sys.exit(f"No existe el vídeo {id_}")
    v["actualizado"] = ahora()
    if decision == "si":
        rep = repeticiones(v["titulo"], v.get("tema"), excluir_id=v["id"])
        if rep:
            v["qa"] = {"ok": False, "texto": "No se ha publicado: se parece a " + ", ".join(rep)}
            problema(f"Repetido: {v['titulo']}", "Se parece a " + ", ".join(rep), v["id"])
            historial(v["id"], v["titulo"], "bloqueado: repetido", ", ".join(rep))
        else:
            v["estado"] = "aprobado"
            v["programado_para"] = v.get("programado_para") or siguiente_franja(tipo=v.get("tipo", "largo"))
            historial(v["id"], v["titulo"], "publicar", v["programado_para"] or "")
            salida("publicar", "1")
    elif decision == "no":
        v["estado"] = "descartado"; v["motivo"] = nota
        historial(v["id"], v["titulo"], "descartado", nota)
    elif decision == "cambios":
        v["estado"] = "cambios"; v["nota"] = nota
        v["paso_actual"] = "Esperando a Claude para aplicar tus cambios"
        historial(v["id"], v["titulo"], "cambios", nota)
    else:
        sys.exit(f"Decisión desconocida: {decision}")
    guardar("videos.json", videos)


if __name__ == "__main__":
    main()
