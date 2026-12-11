# Cómo dar a YouTube el permiso de «Analytics» (solo lectura) al token del canal

**Para qué:** hoy el token de YouTube del repo (`YOUTUBE_REFRESH_TOKEN`) puede subir vídeos y comentar, pero NO puede leer las estadísticas de retención. Sin ese permiso, `herramientas/retencion.py` solo ve la foto manual de Studio (`datos/youtube_studio/`). Con el permiso, cada día lee solo la curva de retención de cada Short (a los 3 s, a la mitad, al final y dónde se cae más la gente) y los guiones aprenden de ello, sin Claude y sin pagar nada.

**Qué se pide:** un permiso nuevo, de solo lectura: `https://www.googleapis.com/auth/yt-analytics.readonly`. No permite cambiar nada del canal ni ver ingresos.

**Permisos que ya tiene el token** (leídos de `equipo/aprendizaje_semana.md`, no hay que quitar ninguno; al crear el token nuevo hay que volver a marcarlos TODOS, o el ciclo dejaría de subir vídeos):
- `https://www.googleapis.com/auth/youtube`
- `https://www.googleapis.com/auth/youtube.upload`
- `https://www.googleapis.com/auth/youtube.force-ssl`
- **nuevo:** `https://www.googleapis.com/auth/yt-analytics.readonly`

## Paso 0 · Activar la «YouTube Analytics API» en Google Cloud (una sola vez)
Sí hay que activarla en el mismo proyecto de Google Cloud donde están `YOUTUBE_CLIENT_ID` y `YOUTUBE_CLIENT_SECRET` (la documentación oficial de YouTube pide activar «YouTube Analytics API»; la «Data API v3» ya está activada porque el ciclo sube vídeos).
1. Entra en <https://console.cloud.google.com/apis/library> con la cuenta dueña del canal y elige arriba el proyecto de Neogest Lab (el del cliente OAuth de YouTube).
2. Busca **YouTube Analytics API** → **Habilitar**. Si pone «Gestionar», ya estaba activa.

## Paso 1 · Que el permiso no caduque a los 7 días
En <https://console.cloud.google.com/apis/credentials/consent> mira el «Estado de publicación»: si pone **Pruebas**, Google caduca el token a los 7 días (lo dice su documentación OAuth); pulsa **Publicar aplicación** para dejarla «En producción». Si ya está en producción, no hagas nada.

## Paso 2 · Crear el token nuevo con el Playground de Google (mismo método que `equipo/respaldo/LEEME.md`)
1. Abre <https://developers.google.com/oauthplayground> con la cuenta del canal NeogestLab.
2. Rueda de ajustes (arriba a la derecha) → marca **Use your own OAuth credentials** → pega el `YOUTUBE_CLIENT_ID` y el `YOUTUBE_CLIENT_SECRET` (están en Google Cloud → Credenciales; los mismos que usa GitHub).
   - Si luego sale el error `redirect_uri_mismatch`: en Google Cloud → Credenciales → ese cliente OAuth → «URI de redireccionamiento autorizados» añade `https://developers.google.com/oauthplayground` y vuelve a intentarlo.
3. En el cuadro de la izquierda («Input your own scopes») escribe los cuatro permisos de arriba separados por un espacio:
   `https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/yt-analytics.readonly`
   y pulsa **Authorize APIs**.
4. Elige la cuenta/canal NeogestLab, y en la pantalla de permisos **marca todas las casillas** (si Google avisa de «aplicación no verificada»: Avanzado → Continuar).
5. Pulsa **Exchange authorization code for tokens** y copia el **Refresh token**.

## Paso 3 · Qué secreto de GitHub se actualiza
Solo **uno**: `YOUTUBE_REFRESH_TOKEN` (repo → Settings → Secrets and variables → Actions → `YOUTUBE_REFRESH_TOKEN` → Update secret; pega el Refresh token nuevo). `YOUTUBE_CLIENT_ID` y `YOUTUBE_CLIENT_SECRET` no cambian. Nunca pegues el token en un fichero, en un commit ni en un chat.

## Paso 4 · Cómo comprobar que funcionó
1. GitHub → Actions → **Aprendizaje y actualidad** → *Run workflow* (deja `solo_probar` en `false`).
2. Cuando termine (unos minutos), abre `equipo/aprendizaje_semana.md`: en la línea «Fuentes» debe poner `youtube_analytics: ok (N vídeos con retención)` en lugar de «FALTA el alcance…».
3. Abre `equipo/retencion_semana.md`: la línea 2 debe decir «fuente: YouTube Analytics API» (antes decía «foto de YouTube Studio … (respaldo)») y las lecciones hablarán de «retención a los 3 s».
4. Que el canal sigue funcionando: la siguiente publicación de YouTube del ciclo debe salir igual que siempre (el token nuevo mantiene los permisos de subida y comentarios).
Si algo falla, la línea `youtube_analytics:` de `equipo/retencion_semana.md` dice exactamente qué (p. ej. «FALTA el alcance…» = no se marcó el permiso nuevo; «HTTP 403 … has not been used in project» = falta el Paso 0).

## Qué está verificado y qué no
- Verificado en la documentación oficial de Google: el nombre de la API a activar, la URL del permiso y que en modo «Pruebas» el token caduca a los 7 días.
- Verificado en el repo: los permisos que tiene hoy el token y que `aprendizaje.py` y `retencion.py` comprueban el permiso nuevo antes de pedir datos.
- No verificado (solo lo puede hacer el dueño en su cuenta): las pantallas concretas de Google Cloud y del Playground, que Google cambia de vez en cuando.
