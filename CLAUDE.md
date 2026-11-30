# Proyecto: canal de YouTube faceless sobre dinero (EE. UU.)

Lee SIEMPRE la carpeta `contexto/` al empezar una conversación nueva:
- `contexto/estado.md`: en qué punto estamos y siguiente paso
- `contexto/decisiones.md`: lo ya decidido (no volver a discutirlo)
- `contexto/formatos.md`: las series del canal y sus ideas de vídeo

## Reglas
- Habla con el usuario en español. Los vídeos se hacen en inglés para público de EE. UU.
- Todo el contenido lo genera Claude: datos, código, gráficos, guion y voz.
- Cada vídeo debe ser un cálculo o análisis original con datos reales y fuentes citadas. Nada de
  plantillas repetidas: la política de "contenido no auténtico" de YouTube desmonetiza eso.
- No inventar cifras. Si un dato no está verificado, se dice.
- Nunca guardar claves o tokens (API de Claude, YouTube) en el repo. Van como secretos.
- ESCENAS Y PERSONAJES SE CREAN PARA CADA GUION. No hay biblioteca de escenas reutilizables: cada
  vídeo diseña sus escenas, decorados y personajes nuevos según lo que pida el guion. El elenco de
  `marca/personajes/` es solo la guía de ESTILO (formas simples con cara, colores de marca), no un
  catálogo cerrado. El narrador Margin (lápiz rojo) es la única constante del canal.
- Voz: clonada de `marca/voz/voz_referencia.mp3` (voz generada por el usuario con IA, uso autorizado).
- Al terminar algo importante, actualiza `contexto/estado.md` y haz commit + push.
- Skills de YouTube disponibles en `.claude/skills/` (`/yt-script`, `/yt-package`, `/yt-seo`...).
  `hookscore.py` y `title.py` funcionan bien con títulos en inglés.
