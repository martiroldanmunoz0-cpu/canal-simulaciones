"""Cambiar la fecha de un vídeo o eliminarlo, en el panel y en YouTube.

    python3 pipeline/mover.py <id> reprogramar 2026-12-05T20:00:00Z
    python3 pipeline/mover.py <id> eliminar
    python3 pipeline/mover.py <id> titulo "New Title"
"""
import os, sys
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from datos import leer, guardar, ahora, historial, problema, cabe_ese_dia


def yt():
    from youtube import cliente
    return cliente()


def main():
    id_, accion = sys.argv[1], sys.argv[2]
    videos = leer("videos.json", [])
    v = next((x for x in videos if x["id"] == id_), None)
    if not v:
        sys.exit(f"No existe el vídeo {id_}")
    if accion == "reprogramar":
        cuando = sys.argv[3]
        t = datetime.fromisoformat(cuando.replace("Z", "+00:00"))
        if t <= datetime.now(timezone.utc):
            sys.exit("La nueva fecha ya ha pasado")
        if not cabe_ese_dia(cuando, v.get("tipo", "largo"), excluir_id=id_):
            sys.exit("Ese día ya está lleno: máximo 1 vídeo largo y 2 Shorts al día")
        if v["estado"] == "publicado":
            sys.exit("Ya está publicado: YouTube no deja cambiar la fecha de un vídeo público")
        if v.get("youtube_id"):
            try:
                yt().videos().update(part="status", body={"id": v["youtube_id"], "status": {
                    "privacyStatus": "private", "publishAt": cuando, "selfDeclaredMadeForKids": False}}).execute()
            except Exception as e:
                problema(f"No se pudo cambiar la fecha en YouTube: {v['titulo']}", str(e)[:400], id_); raise
        v["programado_para"] = cuando; v["actualizado"] = ahora()
        historial(id_, v["titulo"], "fecha cambiada", cuando)
    elif accion == "eliminar":
        if v.get("youtube_id"):
            try:
                yt().videos().delete(id=v["youtube_id"]).execute()
            except Exception as e:
                if "404" not in str(e) and "videoNotFound" not in str(e):
                    problema(f"No se pudo borrar de YouTube: {v['titulo']}", str(e)[:400], id_); raise
            canal = leer("canal.json", {})
            canal["videos"] = [c for c in canal.get("videos", []) if c.get("id") != v["youtube_id"]]
            guardar("canal.json", canal)
        v.update({"estado": "eliminado", "programado_para": None, "youtube_id": None, "actualizado": ahora()})
        historial(id_, v["titulo"], "eliminado (también de YouTube)")
    elif accion == "titulo":
        nuevo = sys.argv[3].strip()
        if not nuevo or len(nuevo) > 100:
            sys.exit("El título debe tener entre 1 y 100 caracteres")
        if v.get("youtube_id"):
            try:
                c = yt()
                sn = c.videos().list(part="snippet", id=v["youtube_id"]).execute()["items"][0]["snippet"]
                body = {k: sn[k] for k in ("categoryId", "description", "tags", "defaultLanguage") if k in sn}
                body["title"] = nuevo
                c.videos().update(part="snippet", body={"id": v["youtube_id"], "snippet": body}).execute()
            except Exception as e:
                problema(f"No se pudo cambiar el título en YouTube: {v['titulo']}", str(e)[:400], id_); raise
        historial(id_, nuevo, "título cambiado", v["titulo"])
        v["titulo_anterior"] = v["titulo"]; v["titulo"] = nuevo; v["actualizado"] = ahora()
    else:
        sys.exit(f"Acción desconocida: {accion}")
    guardar("videos.json", videos)


if __name__ == "__main__":
    main()
