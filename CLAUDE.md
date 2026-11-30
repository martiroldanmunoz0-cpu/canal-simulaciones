# Proyecto: canal de YouTube faceless sobre dinero (EE. UU.)

Lee SIEMPRE la carpeta `contexto/` al empezar una conversación nueva:
- `contexto/ideas.md`: TODAS las ideas y peticiones del usuario (personajes, voz, panel, automatización)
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
- Panel del canal: https://claude.ai/artifact/QNeDFrQu1b7jkPHoqyiwdD (herramienta ArtifactData, colección
  `videos`, doc por vídeo con `estado`: en_marcha | revisar | cambios | aprobado | programado | publicado,
  y `config/horario`). Actualiza el panel en cada cambio de estado de un vídeo. Lee los vídeos en `cambios`
  y `aprobado` al empezar cada sesión.
- Antes de proponer o subir un vídeo: comprobar en el panel y en el canal que el tema no se ha hecho ya.
- Toda idea o decisión nueva del usuario se apunta en `contexto/` en el momento.
- Al terminar algo importante, actualiza `contexto/estado.md` y haz commit + push.
- Skills de YouTube disponibles en `.claude/skills/` (`/yt-script`, `/yt-package`, `/yt-seo`...).
  `hookscore.py` y `title.py` funcionan bien con títulos en inglés.
