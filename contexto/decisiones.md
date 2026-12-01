# Decisiones tomadas

- **2026-11-30** Canal faceless, en inglés, para público de EE. UU.
- **2026-11-30** Tema paraguas: DINERO (alto RPM: finanzas, seguros, legal, negocios).
- **2026-11-30** Un solo canal con varias series fijas (ver `formatos.md`), no seis canales.
- **2026-11-30** Descartados: canal en español de simulaciones generales; historias "What If";
  contenido genérico de IA.
- **2026-11-30** Objetivo final: generar y subir automáticamente. Al principio se revisa cada
  vídeo antes de publicar.
- Repo: github.com/martiroldanmunoz0-cpu/canal-simulaciones (privado).
- **2026-11-30** Nombre propuesto: **Margin Notes** (margen de beneficio + billetes "notes" + notas al margen de documentos). Eslogan: "money, read between the lines". Marca en `marca/` (perfil 800x800, banner 2560x1440). Colores: verde #12261C, papel #F3EBDD, rojo #C8372D.
- **2026-11-30** Personajes: formas simples con personalidad (no muñecos tradicionales). Elenco en `marca/personajes/elenco.png`: narrador Margin (lápiz rojo), The Steady, The Panicker, The Lucky One, The Late Starter, The Fine-Print Reader, The Corporation, y objetos con cara (contrato, crash, compound interest, algoritmo, pila de cash). Animados con código e interactuando con las gráficas.
- **2026-11-30** Voz: la del audio del usuario (`marca/voz/voz_referencia.mp3`, generada por él con IA, no es una persona real). Plan: clonarla con Chatterbox (open source, licencia MIT, permite uso comercial). Pendiente de permiso para descargar el modelo.

## Shorts (30-nov-2026, aprobado por el usuario: "con los shorts nos conozcan")
- Objetivo de los Shorts: que nos descubran. Los vídeos largos siguen siendo el centro.
- 2-3 Shorts por vídeo largo, vertical 1080x1920 renderizado aposta (nunca recorte), 30-50 s, voz nueva con frases propias.
- Cierre fijo: "The full story is on the channel" + Margin señalando.
- En data/videos.json: `tipo: "short"`, `de: <id del largo>`, tema propio. La anti-repetición ignora la relación Short↔largo.
- Franjas Shorts (hipótesis): mié/vie/dom 12:00 ET (`franjas_shorts` en config.json). Un Short nunca sale antes que su largo.
- Código: videos/<largo>/shorts/render_shorts.py (escenas nuevas por Short, subtítulos de 3 palabras en zona segura).

## Límite diario de subidas (01-12-2026)
- Norma del usuario: al publicar, como máximo **1 vídeo largo y 2 Shorts al día** (día de EE. UU., hora del Este). Nada más.
- Aplicado en `pipeline/datos.py` (`limite_diario`, `cabe_ese_dia`; usado por `siguiente_franja`, `publicar.py` y `mover.py`),
  en `data/config.json` (`limite_diario`) y en el panel (`nextSlots`). Si un día está lleno, el vídeo pasa al siguiente día con hueco.

## Interacciones entre personajes (01-12-2026)
- Aprobado el estilo de la prueba `pruebas/interacciones/demo.py`: en los vídeos nuevos los personajes interactúan entre
  ellos (bocadillos, gritos, símbolos ! ? ♥ $, apretón de manos, reacciones en cadena del público, zoom hacia quien habla)
  con `herramientas/interacciones.py`. Se siguen creando personajes y escenas nuevos para cada guion.

## Publicar cada día (01-12-2026)
- Norma del usuario: sin días de separación. Franjas TODOS los días: vídeo largo a las 15:00 ET; Shorts a las 12:00 y
  19:00 ET. Se llena el primer día con hueco (1 largo + 2 Shorts); si está lleno, pasa al día siguiente, y así.

## Títulos con palabra clave (01-12-2026)
- Norma del usuario: cada título lleva la palabra clave que la gente BUSCA (p. ej. «trading», «stock market»,
  «401k», «credit score»), al principio si se puede, para salir en búsquedas. Además: <60 caracteres, una cifra
  concreta y que no repita el texto de la miniatura (comprobar con `.claude/skills/yt-package/title.py`).
- Aplicado al vídeo 03: «What Really Happens When You Press 'Buy'» → «How Stock Trading Works: Follow One $100 Order» (94/100).

## Temas que interesan a la gente (01-12-2026)
- Norma del usuario: los vídeos tratan dudas reales de la vida que la gente busca: comprar tu primera casa, dónde
  invertir tu primer sueldo, 401k, crédito desde cero, alquilar vs comprar, deudas de estudios... El análisis original con datos es
  CÓMO respondemos, no el tema en sí.
- MATIZ del usuario (mismo día): NO solo consejos. Se mantienen TODAS las series de `formatos.md` (Simulated, The Fine
  Print, Paper Trail, Run the Numbers, Future Patents, Algorithms Decoded y Why It Moved). Mezcla: más o menos la mitad
  dudas prácticas y la otra mitad las series de curiosidad, repartidas entre series distintas.
- `pipeline/ideas.py` lo pide así al generar ideas. Primeras 5 ideas prácticas añadidas al panel como «propuesta».

## Solo 3 series + temas que interesan (01-12-2026, sustituye al «mitad y mitad»)
- El usuario elige: solo **Paper Trail**, **Run the Numbers** y **Algorithms Decoded**, más dudas prácticas que la
  gente busca (en Run the Numbers). En pausa: Simulated, The Fine Print, Future Patents y Why It Moved.
- `pipeline/ideas.py` solo propone de esas tres. Las ideas «Simulated» del panel pasan a Run the Numbers.
- Las alertas de «noticia bomba» (`pipeline/alertas.py`) siguen mirando TODAS las series (bolsa, patentes, contratos...):
  el usuario lo confirma (01-12) para no perderse una noticia gorda.

## 4 series, no 3 (01-12-2026, corrige lo anterior)
- El usuario quería las series 3, 4 y 6 Y ADEMÁS una serie aparte para «cosas que interesan a la gente». Nueva serie
  **Real Life Money** (primera casa, primer sueldo, 401k, crédito...). Activas: Paper Trail, Run the Numbers, Algorithms Decoded
  y Real Life Money. Las 5 ideas prácticas del panel pasan a Real Life Money.

## Ideas solo de las 4 series activas (01-12-2026)
- El usuario pidió ideas en una conversación nueva y le salieron de las series 1, 2 y 3 (lista antigua numerada).
  Arreglo: formatos.md reordenado (activas arriba como A-D, pausadas aparte con «NO PROPONER») y regla en CLAUDE.md.
