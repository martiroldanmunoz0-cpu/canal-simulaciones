# Estado (actualizado 2026-11-30)

## Hecho
- Repo conectado. Skills de YouTube en `.claude/skills/`. Investigación en `investigacion/`.
- Canal creado por el usuario: **Margin Notes**. Marca en `marca/` (perfil, banner, fuentes).
- **Vídeo 01** `videos/01-invest-100-a-month/`: "I Simulated 10,000 Americans Investing $100 a Month"
  - `sim.py` (simulación, datos Shiller 1871-2023), `out/results.json` (cifras)
  - `script.json` (guion por escenas), `render.py` (animaciones + montaje), `thumbnail.png`, `description.md`
  - Render: `python3 sim.py && python3 render.py` (out/ no se sube a git; se regenera)
  - `actores.py`: personajes y escenas propios de este vídeo (motor en `herramientas/personajes.py`).
  - Voz: `python3 herramientas/voz.py videos/01-invest-100-a-month` (Chatterbox, clon de
    `marca/voz/voz_referencia.mp3`, autorizado por el usuario). ~7 s de CPU por segundo de audio.
    Hosts de Hugging Face ya permitidos en el entorno "youtube 2".
  - Montaje final: `python3 render.py` (ajusta cada escena a su audio y mezcla) -> out/video_final.mp4

## Panel y automatización
- Código listo y subido (web/, pipeline/, .github/workflows/). FALTA que el usuario: haga público el repo,
  active Pages y permisos de Actions, y añada los secretos ANTHROPIC_API_KEY, YT_CLIENT_ID, YT_CLIENT_SECRET,
  YT_REFRESH_TOKEN (pasos en CONFIGURACION.md).

## Vídeo 01
- REHECHO en estilo 2 (4:47) con `v2/render_full.py` (escenas 1-3 en `v2/render_v3.py`). En `gh-pages`: videos/01-invest-100-a-month.mp4/.jpg. Estado en panel: revisar.

## Pendiente
- Voz del vídeo 01 y revisión final por el usuario. Subida manual del primero.
- Ideas de vídeo: SOLO de las 4 series activas (Paper Trail, Run the Numbers, Algorithms Decoded, Real Life Money). Ver formatos.md.
- Automatización: API de Claude + YouTube Data API (OAuth) desde tarea programada. Claves como secretos.
- Créditos de vidIQ agotados el 30-11.

## 30-nov-2026 (noche)
- Vídeo 01 subido a YouTube (Q8t3G2Mv52U), privado+programado. Miniatura falló: falta verificar el canal por teléfono (youtube.com/verify). Pendiente auditoría de la API.
- Vídeo 02 Black Monday (3:25) y sus 2 Shorts (0:33, 0:36) en «Revisar».
- Vídeo 03 "What Really Happens When You Press Buy" (3:23) en «Revisar». Pendiente: sus Shorts si el usuario los quiere.

## 01-dic-2026
- Norma nueva: máximo 1 vídeo largo y 2 Shorts al día al publicar (ver decisiones.md). En código: datos.py, publicar.py, mover.py, panel.
- Interacciones entre personajes: `herramientas/interacciones.py` (globos, grito, símbolos ! ? ♥ $, apretón de manos,
  empujón, persecución, entrar andando, reacción en cadena, cámara) + `personajes.py` acepta `brazos=` y `alcanza=`
  y devuelve la posición de manos y cabeza. Prueba de 10 s: `python3 pruebas/interacciones/demo.py`. APROBADA por el usuario (01-12): usar este estilo de interacciones en los próximos vídeos.
- **Vídeo 04 (Real Life Money)** [EN REVISAR, en gh-pages 01-12] `videos/04-401k-match/`: "401k Match: Why 3% Could Cost You $169,000" (~4 min, 11 escenas)
  + 4 Shorts en `shorts/` (3% default trap, +50% instantáneo, vesting cliff, 22 vs 32). Elegido por Claude como el de más potencial.
  - Render largo: `python3 render_401k.py` (modos `palabras`, `stills`); Shorts: `cd shorts && python3 render_shorts.py`.
  - Voz: `python3 herramientas/voz.py <dir>`; tiempos de palabras con faster-whisper (audio cargado con librosa: chatterbox rompe `av`).
  - Truco TTS: años en letra ("nineteen nineteen"), si no los lee mal.
