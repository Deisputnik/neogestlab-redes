# Lo que solo puede hacer el dueño de la cuenta

Reducido el 13/11/2026 por el Estratega (la versión larga está en git). Aquí solo queda lo que necesita tu identidad, tus datos o el móvil; el equipo hace todo lo demás.

## Web propia en todos los perfiles (25/11/2026): 1 minuto por red, pegar y guardar
Pediste poner **www.neogestlab.com** como web en todos los perfiles. Ningún conector (Buzzfy, Zernio ni Meta Business) puede editar el campo «sitio web»/«enlace» del perfil: solo se puede desde la propia red, con tu sesión iniciada. El enlace `/solicitar` de Base44 no se toca (sigue siendo el CTA de prueba gratuita dentro de los posts); esto es solo el campo de «web» del perfil.
1. **Instagram** (@neogestlab): app móvil o web → Editar perfil → Sitio web → pega `https://www.neogestlab.com` (sustituye lo que haya ahora).
2. **Facebook** (página Neogestlab): Configuración de la página → Información de la página → Sitio web → pega `https://www.neogestlab.com` → Guardar.
3. **YouTube** (canal NeogestLab, @neogestlab): YouTube Studio → Personalización → Información básica → Enlaces → añade `www.neogestlab.com` (o edítalo si ya hay uno de Base44).
4. **TikTok** (@neogestlab): solo la app móvil deja añadir enlace de sitio web en el perfil (cuenta de empresa/creador) → Editar perfil → Sitio web.
5. **LinkedIn / Google Business Profile**: en cuanto las crees (siguen pendientes más abajo), pon ahí `www.neogestlab.com` como web directamente al darlas de alta.

## Publicación a su hora (22/11/2026 noche): 2 cosas tuyas, 1 minuto cada una
1. **Pulsa «Ejecutar ahora» en el Creador** para no esperar a su pasada de las 09:51: https://claude.ai/code/routines/trig_017GNtAYqjjfjrUsyDvPVWGW (un agente no puede lanzar tareas creadas por ti). Sus órdenes ya están en el tablón.
2. **Reloj externo: CREADO el 22/11 a las 23:42** (tarea de Claude «Redes · Reloj externo», Haiku, cada hora de 07:07 a 23:07 Madrid; lanza `reloj.yml`). Sin probar todavía: un agente no puede ejecutarla a mano. Si quieres comprobarla ya, pulsa «Ejecutar ahora» en https://claude.ai/code/routines/trig_01FFvnujD8FDCpMR5pzahDk3 ; debe terminar con «Reloj lanzado». Si responde con un error 403/404, hay que conectarle el repo Deisputnik/neogestlab-redes desde esa misma página.

## Auditoría de agentes 22/11/2026 (Coordinación): solo lo que puede hacer el dueño
- **Renovar PAGE_TOKEN de Meta** (código 190: «Session has expired» el 22/11 05:00 PST). El contestador del chat de Instagram falla hasta entonces; el workflow ya no se marca como fallido, pero no contesta.
- **Decidir cómo se renderiza El Jambo sin sesión manual** (cuello de botella n.º 1, ver `equipo/auditoria_agentes_2026-11-22.md`): activar la sincronización de GitHub de Neogest Studio en Base44 (o exportar su código a un repo) para poder montar el render en Actions. Sin eso, el ritmo de 5 episodios al día depende de la tarea del Creador.
- **Crear los 3 secretos de Metricool** (`METRICOOL_TOKEN`, `METRICOOL_USER_ID`, `METRICOOL_BLOG_ID`) solo si quieres esa vía: su cron está desactivado hasta entonces (no falla ni gasta).
- **Pegar `BUFFER_API_KEY`** para que LinkedIn y Google publiquen solos. (`ZERNIO_API_KEY` ya está puesta: `redes_zernio.yml` publica TikTok en espejo desde el 23/11; comprobado el 28/11.)
- ~~Editar a mano 4 tareas programadas con prompts viejos (repo `ajreparacion/instagram`)~~ — **resuelto el 26/11/2026**: «IG nube · Calidad (repo)», «IG nube · Calidad (noche) (repo)» y «Ventas · Prospección (repo)» reescritas a la plantilla corta (repo `Deisputnik/neogestlab-redes` + lectura de `equipo/DIRECTIVA_VIGENTE.md` y su `equipo/roles/<rol>.md`), vía Claude in Chrome (el agente no puede editarlas por API, solo son suyas las que él creó). «IG nube · Analista de monetización (repo)» ya citaba el repo correcto; sigue en pausa porque está fusionada en Analista. Todas siguen desactivadas: actívalas tú si las quieres de nuevo en marcha.

## Acceso al repo (22/11/2026, Calidad de respaldo 18:41)
- La sesión de la tarea «Calidad API» (respaldo) solo tiene acceso a Deisputnik/neogestlab-redes: `ajreparacion/instagram` devuelve 403 (`gh run list`, `gh workflow run calidad_api.yml`, descarga de la release «cola»). Sin eso Calidad no puede evaluar mp4 ni lanzar el ciclo. Pide conectar `ajreparacion/instagram` a esa tarea (o que la tarea corra en el repo correcto). Piezas bloqueadas por esto: 351, 353 (renderizadas el 21/11 sin nota), 601 (nota caducada del 12/11), 349h/350h (sin material).

## Tres acciones prioritarias (por orden de efecto)
1. **Reconectar Buzzfy con permiso de mensajes** (buzzfy.co/connect/instagram?feature=messaging). Sin él no se pueden contar ni responder los DMs con intención, y hoy es la única señal de interés que no se mide.
2. **En /panel/solicitudes, marcar la solicitud del 8/11** como contactada o descartada (o decir que fue una prueba) **y decir si alguna app tiene plan de pago o precio**. Sin eso el embudo no puede medir euros.
3. **Archivar desde el móvil los duplicados** (la API no archiva): carruseles del 8/11 «Deja de pedirle así las cosas a la IA» ×3, «¿Pasas los presupuestos al Excel por la noche?» ×3, «5 tareas pesadas…» ×2 y el reel de AJ Web del 10/11 ×2; dejar uno de cada. Quitar de paso lo que aún diga «Escríbeme IDEA».

## ~~Zernio (21/11/2026): 1 paso tuyo~~ — HECHO (la clave está puesta y el workflow publica; comprobado el 28/11). La cuenta correcta es @neogestlab (sin punto); @neogest.lab es OTRA cuenta y no se usa (DIRECTIVA §4).
Conectaste TikTok (@neogest.lab) e Instagram (@neogestlab) en Zernio por MCP. Falta solo la clave para que el robot (workflow automático) también pueda usarla:
1. Entra en https://zernio.com/dashboard/api-keys (misma cuenta que conectó TikTok/IG) → «Create API key» → cópiala (empieza por `sk_`, no se vuelve a mostrar).
2. Pégala como secreto `ZERNIO_API_KEY` en https://github.com/Deisputnik/neogestlab-redes/settings/secrets/actions/new .
En cuanto esté el secreto, `redes_zernio.yml` empieza a programar en TikTok dos veces al día (ver `equipo/zernio/LEEME.md`), sin depender de que Buffer vuelva. Mientras no la pegues, Coordinación puede publicar en TikTok a mano desde una sesión de Claude con MCP de Zernio (ya conectado, sin clave) — hecho hoy (21/11) con 2 reels de producto (Gestión Integral 7D, MEDICATOR) — pero no es automático: solo pasa cuando alguien lo pide expresamente.

## Fijar publicaciones en el perfil (21/11/2026): solo se puede desde el móvil, 1 minuto
Comprobado: Instagram **no** deja fijar publicaciones desde el navegador/ordenador, solo desde la app del móvil (los destacados y el resto sí se hicieron ya desde Chrome). Desde tu móvil, con la app de Instagram:
1. Abre https://www.instagram.com/p/DfwoHBzk9fg/ (reel «¿Tu cliente te paga a 90 días?», el mejor reel corto de Gestión Integral 7D) → ⋮ (arriba a la derecha) → **Fijar en el perfil**.
2. Cuando apruebes y se publique el piloto de El Jambo, fíjalo también (es el más viral).
Detalle completo en `equipo/destacadas_propuestas.md`.

## Historias destacadas (21/11/2026): hechas 3 de 6, faltan 4 historias nuevas
Ya están en el perfil: **Neogest Lab**, **MEDICATOR** y **Gestión 7D**. Para las 4 que faltan (GH PLUS, AjReparacion DEMO, El Jambo, Centro de Contenido Apps) hace falta publicar antes una Historia de cada uno — Instagram solo deja crear destacadas a partir de Historias ya archivadas, no se puede subir vídeo nuevo directamente. Comunidad las irá publicando; no hace falta que hagas nada salvo si quieres subir tú alguna Historia para acelerarlo.

## Guionista Gemini (17/11/2026): 1 paso tuyo, 2 minutos; después todo es automático
Pediste automatizar que los guiones de El Jambo se pidan a Gemini porque no engachaban; ya está montado (`.github/workflows/guionista_gemini.yml` + `herramientas/guionista_gemini.py`), pero necesita una clave que solo tú puedes crear:
1. Entra en https://aistudio.google.com/app/apikey con la cuenta de Google **darbish** (la misma que usas para Flow/Gemini) y pulsa «Create API key» (capa gratis, sin tarjeta).
2. Copia la clave y pégala como secreto `GEMINI_API_KEY` en https://github.com/Deisputnik/neogestlab-redes/settings/secrets/actions/new .
En cuanto esté el secreto, el workflow empieza a dejar borradores de guion en `equipo/guiones_gemini/pendientes/` antes de cada pasada del Creador (09:51 y 15:51); si tarda en llegar, lánzalo tú con «Run workflow» en la pestaña Actions del repo para probarlo antes.

## TikTok (21/11/2026): cuenta creada y conectada — solo falta que Buffer vuelva (su caída, no tuya)
Pasos 1 y 2 ya hechos (cuenta de empresa @neogestlab creada y conectada). Buffer está caído ahora mismo (caída del propio servicio, no de la cuenta): en cuanto vuelva, confirma que @neogestlab sigue apareciendo en Buffer → Channels y pega la clave de API:
- **Clave de Buffer**: https://support.buffer.com/en-us/articles/how-to-create-your-buffer-api-key-ShIgYVwM6j , copia la clave → pégala como secreto `BUFFER_API_KEY` en https://github.com/Deisputnik/neogestlab-redes/settings/secrets/actions/new . Ese mismo día salen programadas las 8 primeras piezas.
- Mientras Buffer esté caído, hay dos vías de reserva que no dependen de él: **Zernio** (ver sección propia arriba, publica de verdad) y **Metricool** (`redes_metricool.yml`, solo deja los posts en BORRADOR hasta confirmar los campos exactos que pide TikTok) — los 3 secretos son `METRICOOL_TOKEN`, `METRICOOL_USER_ID`, `METRICOOL_BLOG_ID`, según `equipo/metricool/LEEME.md`.

## Recepcionista 24h (16/11/2026): grabar 3 llamadas reales con el móvil, unos 5 minutos
Llama desde el móvil al número directo del asistente (contesta al momento; el fijo de la web tarda 5 tonos y en horario de taller puede cogerlo una persona), pon el altavoz y graba el sonido (grabadora de voz o grabación de pantalla con micrófono). Una pregunta por llamada: (1) «¿Qué horario tenéis?» · (2) «Quería pedir cita para esta semana» · (3) «¿Me puedes pasar con una persona?». Sin dar nombres ni teléfonos de nadie. Sube los 3 vídeos a la Biblioteca de Neogest Studio o adjúntalos en el chat.

## LinkedIn y Google (16/11/2026): cuando tengas el portátil; la clave de Buffer es la misma de TikTok
1. **LinkedIn:** con tu perfil personal abierto, crea la página en https://www.linkedin.com/company/setup/new/ → «Empresa» → nombre «Neogest Lab», URL `neogestlab`, sector «Desarrollo de software», tamaño 1-10. Logo y textos: doc «Estrategia LinkedIn y Google». Luego en Buffer: Channels → Connect → LinkedIn → elegir la **página** (no tu perfil).
2. **Google:** crea la ficha en https://business.google.com/create → nombre «Neogest Lab», categoría «Empresa de software», sin tienda física (zona de servicio: España), web y teléfono. **Verifícala** como te pida Google (suele ser un vídeo corto o un código). Cuando salga «Verificada», en Buffer: Channels → Connect → Google Business Profile.
No hay que tocar GitHub: en la siguiente pasada (07:23 o 16:23) el sistema detecta cada canal nuevo y empieza a programar.

## Con fecha
- **Bio de Instagram** (Analista, 14/11): la bio en vivo aún dice «Comenta APP», un cierre prohibido; cámbiala por la oferta de prueba gratuita (propuesta en equipo/perfil_propuesto.md). Analista (15/11): confirmar si quitar «Comenta APP» de la bio fue voluntario.
- **Vídeos del Centro en «revision»** (Centro, 14-15/11): esperan tu visto bueno en el editor del Centro (VideoMezcla); sin él no salen.
- **Nombre visible** «Neogest Lab · Apps a medida»: Instagram lo bloquea hasta ~25/11 (hay recordatorio). Es lo único que falta del perfil.
- **Token de Meta:** el 12/11 a las 21:10 caducó (código 190) y volvió a funcionar a las 21:39. Si se repite, renovarlo; el equipo anotará aquí la hora.

## Decisiones tuyas (cuando puedas, no bloquean nada)
- Medios de pago en las piezas de Gestión Integral 7D: ¿nombrar Stripe, Redsys y Bizum o decir «tarjeta», «TPV» y «transferencia»? Mientras no digas nada va en genérico.
- Tu vídeo de referencia (reel DfXjcjiNW8k): no se puede abrir desde el equipo; súbelo como vídeo o cuéntalo en 3 frases.
- Fijar el comentario del reel y elegir el inicio de la canción de Instagram: la API no lo permite; si no quieres hacerlo a mano, se prueba el comentario como respuesta automática.
- Facebook: confirmar qué se publica en la página (hoy sale lo mismo que en Instagram) y, desde una cuenta que no sea administradora, que se ve una pieza.
- Buzzfy: el plan actual da ~10 búsquedas al día y el Cazador lo agota; ampliar el plan (p. ej. 100/día) es decisión tuya porque tiene coste (Cazador, 15/11).
- Precios: la auditoría del Centro (14/11) ve un plan de 19 €/usuario/mes en Gestión Integral 7D; ¿se puede decir en los posts? Hasta que lo digas, no se publican precios.
- Afiliados de Amazon.es y panel de Monetización de Instagram (anotar herramientas disponibles): solo si quieres abrir esas vías; hoy no hay umbrales cumplidos.

## Hecho (no hace falta nada)
- Cadencia y mezcla de contenidos (orden del dueño, 19/11): resuelta; 2 reels al día, 70 % de presupuestos y facturas para autónomos y pymes y 30 % trucos de IA. No requiere otra acción del dueño.
- Bio nueva y enlace /solicitar?src=instagram (verificado con Buzzfy 11/11); categoría puesta (dicho por el dueño); usuario @neogestlab.
- Voz del dueño retirada: voz genérica de España (9/11). Voz clonada y prototipos 017-024: ya no dependen de validar θ/seseo.
- Token PAGE_TOKEN renovado (8/11); ice breakers del chat configuradas y verificadas (7/11); repositorio público y reels por release.
- Facebook: app de Meta, token de página y secreto FACEBOOK_PAGE_TOKEN creados (12/11); registro.log del 13/11 ya muestra publicaciones en Facebook.
- YouTube: canal NeogestLab con publicación de Shorts por OAuth (registro.log del 13/11 muestra Shorts publicados).
- Studio Beats PRO: licencia de muestras confirmada (11/11). Proxy de sesiones ya deja entrar a *.base44.app (11/11).
- Anulados: Matías y sus nombres, tema taller, material de anécdotas del taller, «Escríbeme IDEA» como cierre.

## Pendiente del equipo (no del dueño; se deja aquí para no perderlo)
- Modo `/demo` público (datos de ejemplo, que guarde en memoria de la pestaña) en GH PLUS, MEDICATOR, Studio Beats PRO y Gestión Integral 7D para grabar las novedades con la app real: Mejora, con el MCP de Base44 si la sesión lo tiene.
- Editor del canal: destacadas y fijados del perfil necesitan una sesión con Chrome (la tarea en la nube no lo tiene); no es una acción tuya salvo que actives «Requerir este ordenador».
- YouTube: responder comentarios exige el alcance youtube.force-ssl en el token de refresco; si falta, quedan en comunidad/sin_publicar.json (lo revisa Comunidad).

## Ventas · Prospección: red de la sesión (14/11/2026)
La tarea no puede leer workana.com ni ajreparacion.com (ENOTFOUND: fuera de los dominios permitidos de la sesión) y WebSearch (solo EE. UU.) no da anuncios fechados. Para que haya propuestas y maquetas: permitir en la red del entorno workana.com, malt.es, freelancer.es, fiverr.com, ajreparacion.com y los directorios públicos de empresas (paginasamarillas.es, einforma.com); o que el dueño pegue 3-5 enlaces de anuncios y 3 negocios de Palma.

## Requiere PC
- 14/11/2026: por orden del dueño nada se ejecuta en su ordenador. Los agentes anotan aquí lo que solo se pueda hacer en él (no se hace solo).

## Facebook · invitaciones
- 2026-11-16 · Comunidad: sin lista de candidatos para invitar (no hay en el repo a quién invitar hoy; la API no permite invitar). Si quieres invitar, usa el botón «Invitar» de la página con quienes ya comentan o reaccionan en los reels de Neogest Lab.
- 2026-11-16 · Calidad · Subir vídeos corregidos a la release «cola»: desde las sesiones en la nube no se puede (subida binaria bloqueada) y el sandbox del estudio da 401. 308 y 323 tienen el máster corregido en Neogest Studio (public/_render/fix-308.mp4 y fix-323.mp4) pero no pueden publicarse. Hace falta que Mejora habilite una vía en Actions (p. ej. que el ciclo descargue un video_externo con URL pública de media.base44.com) o que el dueño dé permiso de subida.
- 2026-11-22 · Comunidad: sin candidatos nuevos para invitar hoy (el repo no tiene a quién invitar y la API no permite invitar). Si quieres invitar, usa el botón «Invitar» de la página con quienes ya comentan o reaccionan en los reels de esta semana.
- 2026-11-23 · Comunidad: sin candidatos nuevos para invitar hoy (el repo no tiene a quién invitar y la API no permite invitar). Si quieres invitar, usa el botón «Invitar» de la página con quienes ya comentan o reaccionan en los reels de esta semana.
- 2026-11-26 · Comunidad: sin candidatos nuevos para invitar hoy (el repo no tiene a quién invitar y la API no permite invitar). Si quieres invitar, usa el botón «Invitar» de la página con quienes ya comentan o reaccionan en los reels de esta semana.
- 2026-11-28 · Comunidad: sin candidatos nuevos para invitar hoy (el repo no tiene a quién invitar y la API no permite invitar). Si quieres invitar, usa el botón «Invitar» de la página con quienes ya comentan o reaccionan en los reels de esta semana.

- 2026-11-24 · Comunidad: Facebook no deja ocultar comentarios por API (permiso `ages_manage_engagement` no disponible; falta aprobación de App Review de Meta). Lo que haga falta ocultar, hazlo a mano desde la página (menú ⋯ del comentario). Sin urgencia.

## Migración de cuenta de GitHub (21/11/2026)
- La cuenta ajreparacion quedó suspendida por GitHub; el repo se migró a Deisputnik/neogestlab-redes (todo el contenido, historia incluida). Secretos PAGE_TOKEN y FACEBOOK_PAGE_TOKEN reconfigurados. Causa más probable de la suspensión: reloj.yml mantenía un job de Actions corriendo casi 24h con auto-relanzado infinito; reescrito para que cada pasada sea corta (minuto 13/43, sin bucle).
- Pendientes que solo puede resolver el dueño: secretos YOUTUBE_CLIENT_ID/SECRET/REFRESH_TOKEN no están en el repo nuevo (hace falta la consola de Google Cloud del proyecto OAuth original). El token de Facebook/Instagram usado es de corta duración (generado desde Graph API Explorer); si en unas horas falla la publicación, hay que regenerarlo o conseguir el App Secret para hacerlo de larga duración.
- 316_ias_oficina_ep20_pedido se publicó en Instagram justo antes de la suspensión (20:59) con los nombres de personaje antiguos (Trámites, Jupillo, antes del reparto nuevo del 16/11: Rosa, Felipe, Sindy, Neo); el post.json no llegó a marcarse como publicado y el ciclo lo reintentaba sin éxito en el repo nuevo. Movido a publicados/ manualmente. El vídeo sigue en Instagram (https://www.instagram.com/reel/DgBCVsMlSLC/): decidir si se borra a mano.
- 327_jambo_black_friday_70 (programado 28/11) también usa el nombre antiguo «Jupillo»: revisar o retirar antes de esa fecha para que no salga con personajes derogados.


## Auditoria 21/11/2026 noche: por que 349-350 seguian sin publicarse pese al fix de ayer

Encontrado al revisar a fondo (el usuario pidio dejar de dar por arreglado algo sin comprobarlo del todo):

1. El fix de control_audio.py (3 bugs de esquema) era correcto y ya estaba en main. Pero publicar_gh.py tiene un candado aparte: cuando un episodio falla el control de audio, guarda el hash MD5 del guion.json en post.json["_control_audio_fallo"]["guion_md5"] y nunca vuelve a intentar renderizarlo mientras ese guion no cambie (linea ~1476 de publicar_gh.py). O sea: arreglar control_audio.py no desbloquea solo los episodios que ya habian fallado con el bug viejo. 349 y 350 ya se re-renderizaron el 21/11 (21:28-21:29 UTC) y salieron bien (revisado a ojo: logo 2026 correcto, nombres de personaje correctos), pero su control_audio.json seguia mostrando el resultado viejo porque ese ciclo concreto corrio sin faster-whisper instalado, y el codigo, cuando no hay whisper, no toca control_audio.json. Aprobados manualmente (calidad.json) el 21/11 22:10 UTC: 349, 350 y 352, revisados por fotogramas uno a uno.
2. 2. No encontre otro bug activo igual en otros scripts (control_datos.py, pre_entrega.py, sketch.py, hacer_reel.py, datos.py usan "estilo"/"voz" pero son del modo datos/dibujo, un formato distinto y correcto para ese modo). pre_entrega.py si tiene un limite de duracion de la v4 (15-25s) para "serie" que ya no aplica a la v5.2 (45-70s), pero ese script no lo llama ningun workflow: es solo un chequeo manual, no bloquea publicacion.
   3. 3. El conector de GitHub en claude.ai (api.githubcopilot.com) no puede leer/escribir en este repo porque es privado y la cuenta Deisputnik tiene Copilot Free (sin acceso de API a repos privados). Repos publicos si funcionan por ese conector. Mientras no se actualice el plan de Copilot (decision del dueno, tiene coste), los cambios al repo desde Claude se hacen por el navegador (editor web de GitHub, ya autenticado) o habria que configurar "gh auth login" en el ordenador del usuario (no usa terminal, pendiente de resolver mejor via la propia conexion de GitHub si se paga Copilot).
      4. 


## Pendiente para mañana (22/11/2026): 3 cosas tuyas, el resto lo hace el equipo
1. **Facebook por Zapier** (para no depender del permiso `pages_manage_posts` que Meta no deja añadir sin verificación de empresa): entra en zapier.com → Zap nuevo → Trigger "Webhooks by Zapier → Catch Hook" → Acción "Facebook Pages → Create Page Video Post" (conecta ahí tu página Neogestlab, login normal) → copia la URL del webhook (tipo `https://hooks.zapier.com/hooks/catch/.../`) y pásasela a Claude. En cuanto la tengas, el equipo mete el secreto y conecta `ciclo.yml` para que publique en Facebook por ahí.
2. **YouTube no publica nada desde la migración de cuenta**: a este repo (`Deisputnik/neogestlab-redes`) nunca se le añadieron los 4 secretos de YouTube (`YOUTUBE_API_KEY`, `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`) — por eso el error "sin_credenciales" en todas las pasadas. Hace falta que generes credenciales nuevas en Google Cloud Console (OAuth, con tu cuenta de Google del canal) y se las pases a Claude para meterlas como secretos en https://github.com/Deisputnik/neogestlab-redes/settings/secrets/actions .
3. **TikTok con publicaciones atascadas**: varios episodios del Jambo llevan desde la tarde del 21/11 en estado "publishing" en Zernio sin pasar a "publicado" (cuenta sana, token válido). Revisar mañana si han salido o si hay que reintentarlos a mano.
4. **2 reels de Instagram atascados como "reel de prueba" (24/11, 08:30 y 11:00)**: 520_jambo_iva_del_iva y 522_jambo_factura_luz salieron como reel de prueba (Instagram los enseña solo a no seguidores) y pueden tardar horas en graduar solos; 517_jambo_concha_cobro (ayer 16:33) lleva ya 19 h sin graduar. Ninguna API (ni Buzzfy) puede forzar la graduación ni editarlo después de publicado. Si quieres que se vean ya para tus seguidores y en el perfil, en la app de Instagram: abre cada reel → el aviso de "Reel de prueba" en la parte de arriba → "Compartir con seguidores ahora". Desde hoy los nuevos ya no saldrán como reel de prueba (directiva corregida).
