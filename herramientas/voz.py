"""Narración con la voz del canal (Chatterbox, open source, MIT), clonada de marca/voz/voz_referencia.mp3.

    python3 herramientas/voz.py videos/<carpeta>            # genera audio/<id>.wav por escena de script.json
    python3 herramientas/voz.py videos/<carpeta> s01_hook   # solo esas escenas

Cada escena se parte en frases (el modelo rinde mejor con textos cortos) y se une con pausas cortas.
Los audios de Chatterbox llevan una marca de agua inaudible (Perth) de serie.
"""
import json, os, re, subprocess, sys
import torch, torchaudio
from chatterbox.tts import ChatterboxTTS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF_MP3 = os.path.join(ROOT, "marca", "voz", "voz_referencia.mp3")
REF = os.path.join(ROOT, "marca", "voz", "ref.wav")
PAUSE = 0.28  # segundos entre frases

if not os.path.exists(REF):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "2", "-t", "14", "-i", REF_MP3, "-ac", "1", "-ar", "24000", REF], check=True)


def sentences(text):
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    out, buf = [], ""
    for p in parts:  # junta frases muy cortas
        buf = (buf + " " + p).strip()
        if len(buf.split()) >= 6:
            out.append(buf); buf = ""
    if buf: out.append(buf)
    return out


def main():
    vdir = os.path.abspath(sys.argv[1]); only = sys.argv[2:]
    scenes = json.load(open(os.path.join(vdir, "script.json")))["scenes"]
    os.makedirs(os.path.join(vdir, "audio"), exist_ok=True)
    torch.manual_seed(1130)
    m = ChatterboxTTS.from_pretrained(device="cuda" if torch.cuda.is_available() else "cpu")
    for s in scenes:
        if only and s["id"] not in only: continue
        chunks = []
        for sent in sentences(s["text"]):
            w = m.generate(sent, audio_prompt_path=REF, exaggeration=0.5, cfg_weight=0.5)
            chunks += [w, torch.zeros(1, int(PAUSE * m.sr))]
        torchaudio.save(os.path.join(vdir, "audio", s["id"] + ".wav"), torch.cat(chunks[:-1], dim=1), m.sr)
        print("voz", s["id"], flush=True)


if __name__ == "__main__":
    main()
