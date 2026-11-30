# Estado (actualizado 2026-11-30)

## Hecho
- Repo conectado. Skills de YouTube en `.claude/skills/`. Investigación en `investigacion/`.
- Canal creado por el usuario: **Margin Notes**. Marca en `marca/` (perfil, banner, fuentes).
- **Vídeo 01** `videos/01-invest-100-a-month/`: "I Simulated 10,000 Americans Investing $100 a Month"
  - `sim.py` (simulación, datos Shiller 1871-2023), `out/results.json` (cifras)
  - `script.json` (guion por escenas), `render.py` (animaciones + montaje), `thumbnail.png`, `description.md`
  - Render: `python3 sim.py && python3 render.py` (out/ no se sube a git; se regenera)
  - FALTA: la voz. Kokoro TTS (open source) necesita descargar el modelo de huggingface.co; el
    host ya está permitido en el entorno, pero la descarga fue denegada por permisos de la sesión.
    Alternativas: el usuario autoriza la descarga, recarga créditos de vidIQ (voiceover), o una clave
    de ElevenLabs/OpenAI TTS.
    Cuando haya audio en `audio/<id_escena>.wav`, `render.py` ajusta cada escena a la voz y mezcla.

## Pendiente
- Voz del vídeo 01 y revisión final por el usuario. Subida manual del primero.
- Vídeo 02 (serie The Fine Print o Paper Trail para variar formato).
- Automatización: API de Claude + YouTube Data API (OAuth) desde tarea programada. Claves como secretos.
- Créditos de vidIQ agotados el 30-11.
