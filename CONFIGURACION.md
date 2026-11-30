# Puesta en marcha del panel y la automatización (una sola vez)

Igual que en Curiosidario. Necesitas: el repositorio **público**, una clave de **Claude** y acceso a tu canal de **YouTube**.

## 1. GitHub
1. **Settings → General → Danger Zone → Change visibility → Public.**
2. **Settings → Actions → General → Workflow permissions → Read and write permissions** → Save.
3. **Settings → Pages → Build and deployment → Source: GitHub Actions.**
4. **Actions → «Actualizar panel» → Run workflow.** El panel queda en
   `https://martiroldanmunoz0-cpu.github.io/canal-simulaciones/`.

## 2. Clave de Claude (ideas y guiones)
<https://console.anthropic.com> → API Keys → Create key. En GitHub: **Settings → Secrets and variables → Actions → New repository secret** → `ANTHROPIC_API_KEY`.


## 3. YouTube (desde cero, proyecto propio de Margin Notes; NO se reutiliza nada de Curiosidario)
Todo con la cuenta de Google dueña del canal Margin Notes.
1. <https://console.cloud.google.com> → Nuevo proyecto `margin-notes` (y dejarlo seleccionado).
2. <https://console.cloud.google.com/apis/library/youtube.googleapis.com> → **Habilitar**.
3. <https://console.cloud.google.com/auth/overview> → Get started: nombre `Margin Notes Publisher`, email, público **Externo**.
   - Branding: home `https://martiroldanmunoz0-cpu.github.io/canal-simulaciones/`, privacidad `PRIVACIDAD.md`, términos `TERMINOS.md` (enlaces de GitHub).
   - Audience → **Publish app** (En producción). Si se queda en Prueba, el permiso caduca cada 7 días.
4. <https://console.cloud.google.com/auth/clients> → Create client → **Aplicación web**, redirect URI `https://developers.google.com/oauthplayground` → copiar ID y secreto.
5. <https://developers.google.com/oauthplayground> → ⚙️ Use your own OAuth credentials → scopes
   `https://www.googleapis.com/auth/youtube`
   (permiso completo: subir, cambiar fecha, eliminar y leer el canal) → Authorize APIs →
   canal **Margin Notes** → (Avanzado → Ir a…) → Exchange authorization code for tokens → copiar **Refresh token**.
6. Secretos en GitHub (Settings → Secrets and variables → Actions): `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.
7. Probar: panel → ↻ Comprobar YouTube. Sin nada en Problemas = funciona.
8. Auditoría de la API (para que lo subido no quede privado): <https://support.google.com/youtube/contact/yt_api_form>.
   Mientras tanto, cambiar cada vídeo a *Programado* en YouTube Studio. Cuota: 10.000 unidades/día (subir un vídeo ≈ 1.600).

## 4. En el panel
⚙︎ → pega una llave de GitHub (fine-grained, solo este repo, *Actions* y *Contents* = Read and write).

## Cómo se trabaja
1. **Crear vídeos → Proponer ideas** (Claude, ~0,05–0,15 $ por tanda).
2. **Crear** en las que te gusten → pasan a **En marcha**.
3. En Claude Code: «haz los vídeos en marcha». Claude diseña datos, simulación, escenas y personajes a medida, voz y montaje, y lo deja en **Revisar**.
4. **Publicar** → se comprueba que no se repite y se sube a YouTube en la siguiente franja (martes 15:00 y sábado 10:00, hora de Nueva York; se cambia en `data/config.json`).
5. **Comprobar YouTube** (también cada 6 h solo) marca como publicados los que ya han salido.
