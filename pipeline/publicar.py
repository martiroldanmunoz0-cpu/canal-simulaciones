"""Sube a YouTube los vídeos aprobados y los deja programados en su franja.

    python3 pipeline/publicar.py <carpeta con videos/<id>.mp4 y videos/<id>.jpg>
"""
import os, sys
from datetime import datetime, timezone
from googleapiclient.http import MediaFileUpload
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from datos import leer, guardar, ahora, historial, problema, repeticiones, siguiente_franja, cabe_ese_dia
from youtube import cliente, videos_del_canal


def limpio(t, n):
    """YouTube rechaza '<' y '>' en título y descripción."""
    t = str(t or "").replace("->", "→").replace("<-", "←").replace("<", "‹").replace(">", "›")
    return t[:n]


def main():
    medios = sys.argv[1]
    cfg = leer("config.json", {})
    videos = leer("videos.json", [])
    pendientes = [v for v in videos if v["estado"] == "aprobado"]
    if not pendientes:
        print("Nada que subir"); return
    yt = cliente()
    _, canal = videos_del_canal(yt)
    guardar("canal.json", {**leer("canal.json", {}), "comprobado": ahora(), "videos": canal})
    for v in pendientes:
        mp4 = os.path.join(medios, "videos", v["id"] + ".mp4")
        if not os.path.exists(mp4):
            problema(f"Falta el archivo de {v['titulo']}", f"No está {v['id']}.mp4 en la rama gh-pages", v["id"]); continue
        rep = repeticiones(v["titulo"], v.get("tema"), excluir_id=v["id"])  # última comprobación, ya con el canal al día
        if rep:
            v["estado"] = "revisar"; v["qa"] = {"ok": False, "texto": "No se subió: se parece a " + ", ".join(rep)}
            problema(f"Repetido: {v['titulo']}", ", ".join(rep), v["id"]); continue
        cuando = v.get("programado_para")
        padre = next((x for x in videos if x["id"] == v.get("de")), {}) if v.get("de") else {}
        tras = padre.get("programado_para") if padre.get("estado") in ("aprobado", "programado") else None
        if (not cuando or datetime.fromisoformat(cuando.replace("Z", "+00:00")) <= datetime.now(timezone.utc)
                or (tras and cuando <= tras)
                or not cabe_ese_dia(cuando, v.get("tipo", "largo"), excluir_id=v["id"])):
            cuando = siguiente_franja(tipo=v.get("tipo", "largo"), despues_de=tras)
        body = {
            "snippet": {"title": limpio(v["titulo"], 100), "description": limpio(v.get("descripcion", ""), 4900),
                        "tags": v.get("tags", [])[:15], "categoryId": cfg.get("categoria", "27"), "defaultLanguage": "en",
                        "defaultAudioLanguage": "en"},
            "status": {"privacyStatus": "private", "publishAt": cuando, "selfDeclaredMadeForKids": False,
                       "containsSyntheticMedia": bool(cfg.get("declarar_contenido_sintetico", False))},
        }
        try:
            r = yt.videos().insert(part="snippet,status", body=body,
                                   media_body=MediaFileUpload(mp4, chunksize=-1, resumable=True, mimetype="video/mp4")).execute()
        except Exception as e:
            problema(f"No se pudo subir a YouTube: {v['titulo']}", str(e)[:500], v["id"]); continue
        jpg = os.path.join(medios, "videos", v["id"] + ".jpg")
        if os.path.exists(jpg) and v.get("tipo") != "short":  # YouTube no admite miniatura personalizada en Shorts
            try:
                yt.thumbnails().set(videoId=r["id"], media_body=MediaFileUpload(jpg, mimetype="image/jpeg")).execute()
            except Exception as e:  # miniaturas personalizadas requieren canal verificado por teléfono
                problema(f"Miniatura no subida: {v['titulo']}", str(e)[:300], v["id"])
        v.update({"estado": "programado", "youtube_id": r["id"], "programado_para": cuando, "actualizado": ahora()})
        historial(v["id"], v["titulo"], "subido y programado", cuando)
        print("subido", v["id"], r["id"], cuando)
    guardar("videos.json", videos)


if __name__ == "__main__":
    main()

