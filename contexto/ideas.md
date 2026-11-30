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
