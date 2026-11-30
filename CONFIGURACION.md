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
Puedes reutilizar la misma clave de Curiosidario.

## 3. YouTube
Puedes reutilizar el **mismo proyecto de Google Cloud** que Curiosidario (mismo ID y secreto de cliente), pero el **refresh token tiene que ser nuevo**, autorizando con la cuenta y el canal de **Margin Notes**:
1. <https://developers.google.com/oauthplayground> → ⚙️ → *Use your own OAuth credentials* → pega ID y secreto.
2. Scopes: `https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly`
3. **Authorize APIs** → elige el canal **Margin Notes** → **Exchange authorization code for tokens** → copia el *Refresh token*.
4. Secretos en GitHub: `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.

Si el proyecto de Google no está auditado, YouTube deja en privado lo subido por API: igual que con Curiosidario, se cambia a *Programado* en YouTube Studio.

## 4. En el panel
⚙︎ → pega una llave de GitHub (fine-grained, solo este repo, *Actions* y *Contents* = Read and write).

## Cómo se trabaja
1. **Crear vídeos → Proponer ideas** (Claude, ~0,05–0,15 $ por tanda).
2. **Crear** en las que te gusten → pasan a **En marcha**.
3. En Claude Code: «haz los vídeos en marcha». Claude diseña datos, simulación, escenas y personajes a medida, voz y montaje, y lo deja en **Revisar**.
4. **Publicar** → se comprueba que no se repite y se sube a YouTube en la siguiente franja (martes 15:00 y sábado 10:00, hora de Nueva York; se cambia en `data/config.json`).
5. **Comprobar YouTube** (también cada 6 h solo) marca como publicados los que ya han salido.
