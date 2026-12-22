# Respaldo del Reloj y operación sin Claude

**Estado: PREPARADO Y DESACTIVADO (11/12/2026).** Nada de esta carpeta funciona solo: ni se instala ni se lanza hasta que tú sigas los pasos de abajo. Con todo en marcha normal no hace falta tocar nada.

## 1. Qué es esto y para qué sirve

La fábrica de vídeos (render, calidad, publicar) la arranca un «Reloj» que corre en GitHub cada 30 minutos (`.github/workflows/reloj.yml`). Si ese cron de GitHub se retrasa horas o se para (GitHub puede pausar los cron de un repositorio que lleva mucho tiempo sin actividad), la fábrica se queda quieta aunque todo lo demás esté bien.

Este respaldo es **otro reloj que vive fuera de GitHub** y que solo hace una cosa: pedir a GitHub que ejecute el mismo workflow «Reloj». Hay dos formas, elige UNA:

1. **El servidor de casa** (Ubuntu Server), con un temporizador del sistema (`systemd`).
2. **Un cron gratuito en internet** (cron-job.org), sin servidor.

Si coinciden los dos relojes (el de GitHub y el de respaldo) no pasa nada: el Reloj de GitHub no se solapa consigo mismo (`concurrency` en `reloj.yml`, `cancel-in-progress: false`: la segunda ejecución espera a que acabe la primera, y GitHub guarda como mucho una en espera).

## 2. Cuándo activarlo

Actívalo si ocurre alguna de estas cosas:

- En GitHub → repositorio `Deisputnik/neogestlab-redes` → pestaña **Actions** → «Reloj (dispara el ciclo cada 30 min)» **no tiene ninguna ejecución nueva en las últimas 2 horas**.
- El panel (`equipo/control/ESTADO.md`) lleva horas sin actualizarse y no sale ningún vídeo.
- Sabes que el repositorio ha estado parado mucho tiempo (GitHub avisa por correo de que pausa las tareas programadas).

Si el Reloj sí corre pero no se publica nada, el problema es otro (token caducado, saldo, cuota…): mira `registro.log` y `equipo/control/ESTADO.md`, y la sección 6 de este documento.

## 3. El token de GitHub (lo necesitan las dos vías) — lo pegas tú

El respaldo necesita un permiso para «lanzar workflows». Se crea un **token de grano fino**, limitado a este repositorio:

1. Entra en GitHub con la cuenta **Deisputnik** → tu foto (arriba a la derecha) → **Settings** → abajo del todo **Developer settings** → **Personal access tokens** → **Fine-grained tokens** → **Generate new token**.
2. Nombre: `reloj-respaldo`. Caducidad: la que prefieras (por ejemplo 1 año; apunta la fecha para renovarlo).
3. **Repository access** → *Only select repositories* → elige **neogestlab-redes**.
4. **Permissions** → *Repository permissions* → **Actions: Read and write**. (Lo demás, sin permiso; «Metadata: Read-only» se añade solo.)
5. **Generate token** y copia el texto que empieza por `github_pat_…` (solo se enseña una vez).

Ese token **lo pegas tú** en el sitio que toque (sección 4 o 5). **Nunca se guarda en el repositorio** (es público) ni se manda por chat ni por correo.

## 4. Vía 1 · Servidor de casa (Ubuntu Server)

Una sola vez, en el servidor (necesitas los ficheros de esta carpeta; lo más fácil es descargar el repositorio: `git clone https://github.com/Deisputnik/neogestlab-redes` y entrar en `equipo/respaldo`):

1. Instalar: `sudo bash instalar_reloj_servidor.sh`
   Deja todo copiado y **el temporizador sigue desactivado** porque aún falta el token. Crea el fichero `/etc/neogest/reloj.env` (solo lo puede leer root).
2. Pegar el token: `sudo nano /etc/neogest/reloj.env` → sustituye `PEGA_AQUI_EL_TOKEN` por tu token (sin comillas) → guardar con Ctrl+O, Intro, y salir con Ctrl+X.
3. Activar: `sudo bash instalar_reloj_servidor.sh` otra vez. Comprueba el token sin llamar a GitHub y, si va bien, **activa el temporizador** (cada 30 min, en los minutos :08 y :38, para no pisar al cron de GitHub que corre en el :13 y el :43).

Probar sin riesgo: `sudo /usr/local/bin/neogest-reloj-servidor --dry-run` (enseña qué haría, **sin** llamar a GitHub y sin mostrar el token).
Disparar uno a mano: `sudo /usr/local/bin/neogest-reloj-servidor` (debe decir «OK: Reloj lanzado»).

Desactivarlo: `sudo bash instalar_reloj_servidor.sh --desinstalar`.

## 5. Vía 2 · cron-job.org (sin servidor)

1. Crea una cuenta gratuita en <https://cron-job.org> y entra → **Create cronjob**.
2. **Title**: `Reloj Neogest`. **URL**: `https://api.github.com/repos/Deisputnik/neogestlab-redes/actions/workflows/reloj.yml/dispatches`
3. **Execution schedule**: *Every 30 minutes* (si te deja elegir minutos, el 08 y el 38).
4. Pestaña **Advanced**:
   - **Request method**: `POST`
   - **Request body**: `{"ref":"main"}`
   - **Headers** (añade estas cuatro):
     - `Accept` = `application/vnd.github+json`
     - `Authorization` = `Bearer ` y, pegado detrás, tu token `github_pat_…` (hay un espacio entre `Bearer` y el token)
     - `X-GitHub-Api-Version` = `2022-11-28`
     - `Content-Type` = `application/json`
   - **Treat redirects with HTTP 3xx status code as success**: sin marcar.
   - Respuesta correcta: **HTTP 204** (sin contenido). Si cron-job.org solo da por buenos los 2xx, el 204 vale.
5. Marca **Notify me when the execution fails** (te avisa por correo si el token caduca).
6. **Create**. Usa **Test run** una vez: debe salir `204`.

Ojo: en esta vía el token se queda guardado en cron-job.org (un tercero). Por eso es de grano fino, de un solo repositorio y con un solo permiso (lanzar Actions): lo peor que podría hacer quien lo robase es lanzar workflows de este repo; bórralo en GitHub si dudas.

## 6. Cómo comprobar que funciona

- GitHub → **Actions** → «Reloj (dispara el ciclo cada 30 min)»: deben aparecer ejecuciones con el texto **«Run workflow»/`workflow_dispatch`** cada 30 minutos (las del cron propio de GitHub dicen `schedule`).
- Servidor: `systemctl list-timers neogest-reloj.timer` (muestra la próxima hora) y `journalctl -u neogest-reloj.service -n 20` (últimas ejecuciones: «OK: Reloj lanzado»).
- cron-job.org: en el historial del trabajo, cada ejecución con estado `204`.

Errores frecuentes (los dos métodos): **401** = token mal pegado o caducado; **403/404** = el token no tiene «Actions: Read and write» o no es de este repositorio; **422** = el workflow no admite lanzamiento manual (no debería pasar: `reloj.yml` lo permite sin datos extra, `on: workflow_dispatch:`).

### Renovar el token del reloj
Repite la sección 3 (crea uno nuevo, borra el viejo en la misma pantalla) y pégalo: en el servidor, `sudo nano /etc/neogest/reloj.env`; en cron-job.org, edita la cabecera `Authorization`.

## 7. Operación sin Claude (si todo lo hace una persona a mano)

La fábrica corre sola en GitHub Actions; Claude no está en la ruta de producción (`equipo/DIRECTIVA_VIGENTE.md`, §0). Lo único que caduca o se agota es esto:

### Secretos de GitHub Actions que usa el pipeline (solo NOMBRES; los valores no están en ningún fichero)
Se ven y se cambian en: repositorio → **Settings** → **Secrets and variables** → **Actions**.

| Secreto | Para qué |
|---|---|
| `ANTHROPIC_API_KEY` | Calidad (`calidad_api.yml`), arreglos de texto, rescate de guiones y comentarios (créditos de API de Anthropic) |
| `GEMINI_API_KEY`, `GEMINI_API_KEY_2` … `GEMINI_API_KEY_10` | Guionista, voces de los personajes y Calidad de respaldo (Gemini gratis; cada clave es de otra cuenta de Google) |
| `ELEVENLABS_API_KEY`, `ELEVENLABS_API_KEY_2` | Voces con ElevenLabs (cuentas darbishf y ajreparcion) |
| `PAGE_TOKEN` | Meta: publicar en Instagram y Facebook y el chat de Instagram |
| `FACEBOOK_PAGE_TOKEN` | Meta: leer estadísticas y comentarios de la página de Facebook |
| `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN` | Subir vídeos a YouTube (OAuth) |
| `YOUTUBE_API_KEY` | Leer datos públicos de YouTube (estadísticas, comentarios) |
| `ZERNIO_API_KEY` | TikTok en espejo vía Zernio |
| `GITHUB_TOKEN` | Lo pone GitHub solo en cada ejecución; no se crea ni se renueva |

(Lista sacada de `.github/workflows/*.yml`; si se añade un secreto nuevo, hay que añadirlo aquí.)

### Renovar `PAGE_TOKEN` de Meta (Instagram/Facebook)
1. Entra en <https://developers.facebook.com/tools/explorer/> con la cuenta que administra la página y la cuenta de Instagram profesional.
2. Elige la aplicación de Neogest Lab, genera un **token de usuario** con los permisos de publicar en Instagram y administrar la página (los que ya tenía el token anterior) y alárgalo a **larga duración** (unos 60 días) con la herramienta «Depurador de tokens» → «Ampliar token de acceso».
   **Generar siempre desde la app de Meta «NeogestLab» (id 1115594928129027)**, con estos permisos marcados: `read_insights`, `pages_show_list`, `pages_read_engagement`, `pages_read_user_content`, `pages_manage_posts`, `pages_manage_engagement`, `business_management`, `instagram_basic`, `instagram_content_publish`, `instagram_manage_comments`, `instagram_manage_insights`, `instagram_manage_messages`. Sin los `instagram_*` Instagram falla con el código 10 (pasó el 21/12/2026). La app antigua «Publicador NSLQHV» ya no se usa.
3. Pega el resultado en el secreto `PAGE_TOKEN` (y en `FACEBOOK_PAGE_TOKEN` si también ha caducado). `herramientas/token_pagina.py` convierte solo un token de usuario en el token de la página.
   Mientras está caído (desde 22/12/2026), las piezas esperan en `cola/` hasta 4 días sin gastar intentos, salen ya en YouTube y lo que cayó en `errores/` solo por esto vuelve solo.
4. Cómo saber que caducó: `registro.log` muestra líneas **«AVISO TOKEN»** y no sale nada en Instagram/Facebook. Después de renovarlo, lanza a mano el workflow `ciclo.yml` (Actions → Run workflow).

### Renovar las credenciales de YouTube
- `registro.log` muestra **«AVISO TOKEN YouTube: invalid_grant»** cuando `YOUTUBE_REFRESH_TOKEN` caduca o se revoca.
- Se obtiene uno nuevo con el **OAuth 2.0 Playground** de Google (<https://developers.google.com/oauthplayground>): en la rueda de ajustes marca «Use your own OAuth credentials» y pega `YOUTUBE_CLIENT_ID` y `YOUTUBE_CLIENT_SECRET`; autoriza el alcance `https://www.googleapis.com/auth/youtube` (y el de subida, `youtube.upload`) con la cuenta del canal; pulsa «Exchange authorization code for tokens» y copia el **Refresh token** al secreto `YOUTUBE_REFRESH_TOKEN`.
- Si la aplicación de Google Cloud está en modo «Pruebas», Google caduca el token a los 7 días: ponla en «En producción» en Google Cloud → Pantalla de consentimiento de OAuth.

### Renovar `ANTHROPIC_API_KEY` o su saldo
- Si el saldo o la clave fallan, **Calidad pasa sola al respaldo de Gemini** (sin hacer nada; `equipo/DIRECTIVA_VIGENTE.md` §4) y deja una línea al día en `equipo/pendiente_usuario.md` («Calidad en respaldo Gemini: revisar saldo/clave de Anthropic»). Para volver a lo normal: recarga saldo en <https://console.anthropic.com> o crea una clave nueva y pégala en el secreto `ANTHROPIC_API_KEY`.
- Interruptor del respaldo: `equipo/control/calidad_respaldo.json` → `"modo"`: `"auto"` (normal), `"off"` (nunca usar Gemini) o `"forzar"` (siempre Gemini, solo para pruebas).

### ElevenLabs y Gemini
- ElevenLabs: se renueva el plan en cada cuenta; la clave nueva va en `ELEVENLABS_API_KEY` o `ELEVENLABS_API_KEY_2`. Los créditos se ven en el panel (`equipo/control/eleven_ciclo.json`).
- Gemini: las claves son gratis en <https://aistudio.google.com/apikey>; guía en `herramientas/LEEME_claves_gemini.md`.

### Dónde mirar si algo no sale
`equipo/control/ESTADO.md` (qué está atascado y por qué), `registro.log` (últimas publicaciones y avisos), `equipo/tablon.md`, y Actions (ejecuciones en rojo).
