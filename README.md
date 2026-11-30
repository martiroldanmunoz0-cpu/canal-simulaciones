# Canal: respuestas calculadas a preguntas de la vida en EE. UU.

Canal faceless en inglés para público estadounidense. Cada vídeo toma una pregunta cotidiana
(dinero, comida, viajes, tiendas, clima) y la RESUELVE con datos públicos reales y código:
optimización, mapas de los 3.143 condados, análisis de millones de registros. Todo lo genera
Claude: código, datos, gráficos/animaciones, guion y voz.

## Por qué no es "contenido en masa"
Cada vídeo es un cálculo original con un resultado que no existía antes. No hay plantilla
narrativa reutilizable: el producto es la respuesta.

## Estructura
- `videos/<slug>/` — código, datos, render y guion de cada vídeo
- `investigacion/` — validación de nicho y competencia
- `voice.md` — voz del canal (lo leen las skills `yt-*`)
- `.claude/skills/` — [youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill) (MIT)
