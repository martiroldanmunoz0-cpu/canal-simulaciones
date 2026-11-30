"""Acceso a YouTube con los secretos YT_CLIENT_ID, YT_CLIENT_SECRET y YT_REFRESH_TOKEN (ver CONFIGURACION.md)."""
import os
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build


def cliente():
    creds = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"], token_uri="https://oauth2.googleapis.com/token",
                        client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"],
                        scopes=["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly"])
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def videos_del_canal(yt):
    ch = yt.channels().list(part="contentDetails,snippet", mine=True).execute()["items"][0]
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, token = [], None
    while True:
        r = yt.playlistItems().list(part="contentDetails", playlistId=uploads, maxResults=50, pageToken=token).execute()
        ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
        token = r.get("nextPageToken")
        if not token:
            break
    out = []
    for k in range(0, len(ids), 50):
        r = yt.videos().list(part="snippet,status", id=",".join(ids[k:k + 50])).execute()
        for v in r.get("items", []):
            out.append({"id": v["id"], "titulo": v["snippet"]["title"], "publicado_en": v["snippet"].get("publishedAt"),
                        "privacidad": v["status"]["privacyStatus"], "publish_at": v["status"].get("publishAt")})
    return ch["snippet"]["title"], out
