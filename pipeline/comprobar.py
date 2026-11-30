"""Comprueba el canal de YouTube: marca como publicados los que ya salieron y guarda la lista del canal (anti-repetición)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from datos import leer, guardar, ahora, historial
from youtube import cliente, videos_del_canal


def main():
    nombre, canal = videos_del_canal(cliente())
    guardar("canal.json", {"nombre": nombre, "comprobado": ahora(), "videos": canal})
    por_id = {c["id"]: c for c in canal}
    videos = leer("videos.json", [])
    for v in videos:
        c = por_id.get(v.get("youtube_id"))
        if not c:
            if v.get("estado") == "programado" and v.get("youtube_id"):
                v["estado"] = "descartado"; v["motivo"] = "Borrado de YouTube"
                historial(v["id"], v["titulo"], "borrado en YouTube")
            continue
        if c["privacidad"] == "public" and v["estado"] != "publicado":
            v["estado"] = "publicado"; v["publicado_en"] = c["publicado_en"]
            historial(v["id"], v["titulo"], "publicado")
        elif c.get("publish_at"):
            v["programado_para"] = c["publish_at"]
    guardar("videos.json", videos)
    print(f"{nombre}: {len(canal)} vídeos en el canal")


if __name__ == "__main__":
    main()
