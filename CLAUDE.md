# Proyecto: canal de YouTube faceless sobre dinero (EE. UU.)

Lee SIEMPRE la carpeta `contexto/` al empezar una conversación nueva:
- `contexto/ideas.md`: TODAS las ideas y peticiones del usuario (personajes, voz, panel, automatización)
- `contexto/estado.md`: en qué punto estamos y siguiente paso
- `contexto/decisiones.md`: lo ya decidido (no volver a discutirlo)
- `contexto/formatos.md`: las series del canal y sus ideas de vídeo

## AL EMPEZAR CADA CONVERSACIÓN (antes de nada)
1. `git pull` y lee `data/alertas.json`. Si hay alertas con `estado: "pendiente"`, lo PRIMERO que dices al usuario es
   «🚨 NOTICIA BOMBA» con el titular, qué pasó, por qué importa, la fuente y la idea de vídeo, y le preguntas si
   hacemos el vídeo. Si dice que sí: estado `aprobada` + crear el vídeo `en_marcha` (como hace `decidir.py alerta_si`)
   y hacerlo con prioridad. Si dice que no: estado `descartada`.
2. Revisa `data/videos.json`: vídeos `en_marcha` (urgentes primero) y `cambios`.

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
- Panel del canal (como el de Curiosidario): GitHub Pages, `web/index.html`, URL
  https://martiroldanmunoz0-cpu.github.io/canal-simulaciones/ . Datos en `data/*.json` (videos, ideas, config,
  historial, problemas, canal, gasto, saldo). Estados de vídeo: en_marcha | revisar | cambios | aprobado |
  programado | publicado | descartado. Automatizaciones en `.github/workflows/` + `pipeline/` (ver CONFIGURACION.md).
  Vídeos terminados: rama `gh-pages`, `videos/<id>.mp4` y `.jpg`. Para que la web los publique, después hay que
  hacer un commit en `main` que toque `web/` (p. ej. actualizar `web/version.txt`): Pages solo se despliega desde main.
  Al empezar cada sesión: `git pull` y revisa vídeos en `en_marcha` y `cambios`. Cada cambio de estado se
  escribe en `data/videos.json` y se sube con commit + push.
- SIEMPRE que empieces, rehagas, termines o cambies un vídeo, actualiza su `estado`/`pasos`/`paso_actual` en
  `data/videos.json` y haz push EN ESE MOMENTO (el usuario sigue el trabajo desde el panel).
- TEMAS (al pedir ideas de vídeo, proponer SOLO de estas y repartidas entre las 4; nunca Simulated, The Fine Print, Future Patents ni Why It Moved): 4 series: Paper Trail, Run the Numbers, Algorithms Decoded y Real Life Money (dudas prácticas que la gente busca: primera casa, primer sueldo, 401k...). Resto en pausa. Ver contexto/decisiones.md.
- TÍTULOS: siempre con la palabra clave que la gente busca (ej. «trading»), al principio si se puede, <60 caracteres, con cifra. Ver contexto/decisiones.md.
- Antes de proponer o subir un vídeo: comprobar en el panel y en el canal que el tema no se ha hecho ya.
- Toda idea o decisión nueva del usuario se apunta en `contexto/` en el momento.
- Al terminar algo importante, actualiza `contexto/estado.md` y haz commit + push.
- Skills de YouTube disponibles en `.claude/skills/` (`/yt-script`, `/yt-package`, `/yt-seo`...).
  `hookscore.py` y `title.py` funcionan bien con títulos en inglés.
