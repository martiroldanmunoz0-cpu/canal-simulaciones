# Ideas del usuario (todas, para no perder ninguna)

## Canal
- Canal faceless en inglés para EE. UU., tema dinero, monetizable. Nombre: Margin Notes.
- Seis series: Simulated, The Fine Print, Paper Trail, Run the Numbers, Future Patents, Algorithms Decoded.
- Ideas de vídeo pendientes: ver `formatos.md`.

## Personajes y animación
- Personajes con forma simple y cara (judías, bolas, cajas, triángulos, objetos con cara), NO muñecos tradicionales.
- Mucha variedad. Que interactúen con el escenario y las gráficas (andar sobre la línea, caerse en un crash,
  esconderse en una pila de billetes, el lápiz Margin dibujando las notas rojas).
- Animaciones de emoción: The Panicker suda, el que llega tarde se duerme, el afortunado celebra con chistera…
- NADA de escenas ni personajes reutilizados: cada guion crea sus escenas y su reparto. El motor
  (`herramientas/personajes.py`) combina piezas; `marca/personajes/` es solo guía de estilo.

## Voz
- La del audio del usuario (generada por él con IA). Clonada con Chatterbox. Aprobada ("me parece perfecta").

## Automatización y panel web
- El usuario quiere un panel IGUAL que el de su otro canal Curiosidario (repo martiroldanmunoz0-cpu/Youtube-auto,
  GitHub Pages + GitHub Actions). Hecho: `web/index.html` + workflows. Repo pasa a público para Pages gratis.
- Pestañas: Revisar, Calendario (semana/mes, hora US + ES), Programados, En marcha, Crear vídeos, Historial, Problemas,
  saldo de Claude, botón Comprobar YouTube.
- (El primer panel hecho como artifact de Claude, https://claude.ai/artifact/QNeDFrQu1b7jkPHoqyiwdD, queda obsoleto.)
- Secciones:
  1. **Calendario**: fecha y hora (ET + hora local) de cada vídeo programado/publicado.
  2. **En marcha**: vídeos que Claude está creando, con su paso actual.
  3. **Revisar**: vídeos terminados. El usuario pulsa **Publicar** (estado -> `aprobado`) o **Pedir cambios**
     (estado -> `cambios` + `nota_usuario`).
  4. **Publicados**: historial.
- Flujo: el usuario pide N vídeos en el chat -> Claude propone ideas -> se eligen -> Claude los crea (aparecen
  en "En marcha") -> al terminar pasan a "Revisar" -> el usuario aprueba -> Claude los sube a YouTube en la
  siguiente franja libre y los marca `programado`/`publicado` con `youtube_url`.
- Horario: al principio hipótesis (mar 15:00 ET y sáb 10:00 ET). Cuando haya datos, usar la gráfica
  "Cuándo están conectados tus espectadores" de YouTube Analytics y actualizar `config/horario`.
- ANTI-REPETICIÓN: antes de proponer, crear o subir un vídeo, Claude revisa el panel (colección `videos`,
  campo `tema` y títulos) y la lista de vídeos del canal de YouTube. Si el tema ya está, no se hace.

## Más animación (30-11, tras ver el vídeo 1)
- El vídeo 1 se ve "plano". Quiere más animación e interacciones para retener: cámara, personajes que actúan,
  sincronía con la voz, efectos, música, subtítulos palabra a palabra. Prueba v2 en `videos/01-invest-100-a-month/v2/`.

## Historias de mercado y ACTUALIDAD (30-11)
- Vídeos-historia: el crack de 1929, el Lunes Negro (1987), por qué una empresa se disparó en bolsa, por qué
  de repente caen todas las acciones…
- MUY IMPORTANTE: contenido al día (noticias de bolsa/economía recientes). Lo ve como gran ventaja.
- Encaja como serie nueva (ver formatos.md: "Why It Moved") y como prioridad del buscador de ideas.

## Estilo de animación aprobado (30-11)
- La prueba v2 le gusta mucho más: cámara, personajes que actúan, sincronía con la voz, efectos, música,
  subtítulos palabra a palabra.
- LE ENCANTA: frases clave que aparecen GRANDES de golpe y luego desaparecen ("ALMOST HALF of your retirement").
  Usarlas en todos los vídeos en los momentos importantes del guion.
- Pidió probar fondos distintos por escena (v3 en `v2/render_v3.py`); pendiente de que elija v2 o v3.

## Noticias bomba (30-11)
- Si sale una noticia MUY grande (p. ej. Nvidia +80 %), Claude avisa ANTES de nada: «noticia bomba», la noticia,
  y el usuario decide si se hace vídeo. Hecho: vigía `alertas.yml` (lun-vie 14:45 y 21:15 UTC) + pestaña
  «🚨 Noticias bomba» en el panel + issue de GitHub (aviso al móvil) + regla en CLAUDE.md de avisar al empezar.
- NO solo mercado: el vigía cubre TODAS las series (Why It Moved, Paper Trail, The Fine Print, Algorithms Decoded,
  Future Patents, Simulated/Run the Numbers). Cada alerta indica su serie.
- Usuario eligió la prueba 2 (decorado distinto por escena) para rehacer el vídeo 1 entero.

- 30-11: rechazó las 3 primeras alertas (mejor semana del S&P en 19 meses, CrowdStrike-Zscaler 44.000 M$, Anthropic +11 %). Listón más alto: intensidad >= 8 y solo noticias históricas o impactantes.

- 30-11: YouTube se configura DESDE CERO (proyecto de Google propio `margin-notes`), sin reutilizar nada de Curiosidario. Pasos en CONFIGURACION.md.

## Shorts (propuesta del usuario, 30-nov-2026)
- El usuario propone hacer también Shorts. Plan propuesto por Claude:
  - 2-3 Shorts por cada vídeo largo, en vertical 1080x1920 RE-RENDERIZADO (no recortar el horizontal), 30-50 s.
  - Cada Short se entiende solo: gancho en el primer segundo + un único dato fuerte + final que lleva al vídeo largo (enlace "vídeo relacionado").
  - Mismo estilo: personajes, frases grandes que aparecen y desaparecen, subtítulos palabra a palabra, voz clonada (frases nuevas, no cortadas del largo).
  - Shorts propios para noticias bomba (rápidos de producir, llegan antes).
  - Panel: tipo "short" en videos.json, franjas propias (mismo día que el largo o el día siguiente).

## Vídeo largo: cómo funciona el trading (idea del usuario, 30-nov-2026)
- Propuesta: "What Really Happens When You Press 'Buy'" (serie Algorithms Decoded).
- Seguir UNA orden de $100 como personaje: app del bróker → mayorista/market maker (pago por flujo de órdenes) → bolsa/NBBO y spread → liquidación T+1.
- Cierre con datos verificados sobre day traders (Barber et al. Taiwán; Chague et al. Brasil 2019). Comprobar todas las cifras antes del guion.
- Está en data/ideas.json (idea-usuario-trading). APROBADA por el usuario: empezar en cuanto acaben el Lunes Negro y sus 2 Shorts.

## Personajes que interactúan entre ellos (01-12)
- Idea del usuario: que los personajes de cada vídeo interactúen ENTRE ELLOS (no solo con gráficas y decorado).
- Referencia: el motor de su otro canal (repo Youtube-auto, `renderer/lib/gente.mjs` y `escenario.mjs`, regla del 24-11):
  2-5 personajes por plano que reaccionan entre sí (se dan la mano, se señalan, se persiguen, discuten con globos,
  público que reacciona), símbolos sobre la cabeza (! ? ♥, mareo), cámara que se acerca a quien habla, plano por
  encima del hombro, pantalla partida «mientras tanto…», objetos con cara que también hablan.
- Se adapta a nuestro motor Python (`herramientas/personajes.py`), con nuestro estilo (formas simples, colores de marca).
- 01-12: títulos con palabras clave de búsqueda (ej. «trading» en el de trading) para salir cuando alguien busca.
- 01-12: vídeos sobre cosas que interesan a la gente: cómo comprar tu primera casa, dónde invertir tu primer sueldo, etc.
- 01-12: no solo consejos: mantener las series (quiebras, patentes, contratos, historia del mercado, algoritmos), mitad y mitad con los temas prácticos.
- 01-12: solo series 3 (Paper Trail), 4 (Run the Numbers) y 6 (Algorithms Decoded) + cosas que interesan a la gente.
- 01-12: corrección: 4 series: Paper Trail, Run the Numbers, Algorithms Decoded + Real Life Money (cosas que interesan a la gente).
- 01-12: en otra conversación las ideas salieron de las series 1,2,3; quiere que salgan de las 4 activas.
