# DIRECTIVA VIGENTE · redes de Neogest Lab
Fuente de verdad única (reescrita el 29/11/2026). Si otro archivo del repo la contradice, manda esta. Orden: dueño → esta directiva → `equipo/serie_jambo.md` (biblia) → `equipo/roles/*.md` (solo prompts de API). Lo demás son datos, no reglas. Español de España.

## 0. Principios
1. **Todo vive en GitHub Actions.** El PC del dueño puede estar apagado. Claude (sesiones, tareas programadas, Claude Code) no hace vídeos ni opera la cola.
2. **Nada de Base44 en producción.** El render va en Actions con HyperFrames y un motor propio del repo. Base44 solo aloja el enlace de prueba gratuita (§5).
3. **Autonomía total, sin avisos al dueño.** Solo se le pide lo que únicamente él puede dar (credenciales, decisiones): una línea en `equipo/pendiente_usuario.md`.
4. **Solo herramientas gratis**, salvo ElevenLabs (tope 30.000 caracteres/mes). Créditos de API de Anthropic (100 $): solo Calidad (`calidad_api.py`, Haiku) y arreglos de texto (`creador_api.py`). El resto, Gemini gratis o código determinista.
5. **Calidad antes que cantidad:** nada se publica con nota < 90.
6. **Solo funciones reales:** nunca se inventan funciones, clientes, reseñas, cifras ni precios.
7. **El vídeo se borra tras publicar.** Solo se guardan promos de app de mejor resultado.
8. Repo PÚBLICO: nunca claves, tokens, contraseñas ni datos personales en archivos, commits o registros. Secretos solo en GitHub Actions.

## 1. Mapa del sistema
Los cron de Actions llegan con retraso: importa el orden de la cadena, no la hora.
| Workflow | Qué hace | Cuándo | Modelo / coste |
|---|---|---|---|
| `reloj.yml` | Latido: lanza ciclo y demás pasadas | cron cada 30 min; pasada corta, sin bucle (no reintroducir jobs largos) | ninguno |
| `controlador.yml` | Controlador (`herramientas/controlador.py`, lee `atascos.py`): lanza render, calidad y ciclo; escribe `equipo/control/estado.json` y `ESTADO.md` | cron 15 min, push a `cola/`, `workflow_run` | ninguno |
| `guionista_gemini.yml` | Guiones de El Jambo → `equipo/guiones_gemini/pendientes/` | desde `reloj.yml` | Gemini (gratis) |
| `autocritica_gemini.yml`, `voces_gemini.yml` | Revisa cada borrador (aparta a `revisar/` el que no se entiende); voces de los personajes | tras el guionista / bajo pedido | Gemini |
| `render_piezas.yml` | Render de promos y reels de datos con `spec.json` | lo lanza el Controlador | HyperFrames + ElevenLabs (voz) |
| `render_episodios.yml` | Render de episodios en 3 jobs: `voces` (Gemini con rondas internas + Neo pre-generado) → `render` (matriz, 1 episodio por job, hasta 8 a la vez) → `guardar` (único) | lo lanza el Controlador (R7) y el Reloj | estudio (Chrome + Mediabunny), voces Gemini + Neo en ElevenLabs |
| `calidad_api.yml` | Evalúa cada render (aprobado ≥ 90) | Controlador y `reloj.yml`; en cuanto termina un render (`workflow_run`) | Haiku (créditos API) |
| `ciclo.yml` | Masteriza y publica en Instagram, YouTube y Facebook (`publicar_gh.py`); relevo de huecos (`relevo.py`); reserva (`equipo/reserva.md`) | `reloj.yml` cada 30 min y al terminar Calidad (`workflow_run`) | ninguno |
| `redes_zernio.yml` | TikTok en espejo vía Zernio | `reloj.yml` | ninguno |
| `comunidad.yml`, `respuestas_chat.yml` | Comentarios de Facebook y YouTube (`comunidad_api.py`); chat de Instagram por reglas | `reloj.yml` | Haiku (créditos API) / ninguno |
| `creador_api.yml` | Arregla solo textos de piezas rechazadas (no toca vídeo) | si hay rechazadas de texto | Sonnet (créditos API) |
| `render_recortes.yml` | Recortes de 15-25 s de episodios ya publicados (ffmpeg + Whisper local; §9 bis) | lo lanza el Controlador (R11) | 0: sin Gemini, ElevenLabs ni créditos de API |
| `guardia_marca.yml` | Comprueba el logo oficial 2026 | programado | ninguno |

## 2. Flujo de una pieza
1. **Guion.** El guionista (Gemini) escribe borradores de El Jambo con la biblia; la autocrítica aparta los que no se entienden.
2. **Voces.** Gemini por personaje (Neo con ElevenLabs); promos con ElevenLabs; edge-tts solo de respaldo (§6). Control de audio (`control_audio.py`): el audio debe entenderse.
3. **Pieza en `cola/<NNN_tema>/`:** `guion.json`, `post.json` (con `cuando`, textos por red, bloques `youtube`, `tiktok`, `facebook`, `monetizacion`) y `spec.json`. El vídeo va a la release «cola», nunca a git. `python3 herramientas/pre_entrega.py` debe dar 0 ERRORES.
4. **Render en Actions** (`render_piezas.yml` / render de episodios). El Controlador lo lanza solo; una pieza sin `spec.json` ni vídeo externo queda en `sin_solucion_auto` (se anota, no se avisa).
5. **Calidad** (`calidad_api.yml`) escribe `calidad.json`. Solo ≥ 90 pasa; el visto bueno expreso del dueño (`"aprobado_por": "dueño"`) no se reevalúa.
6. **Ciclo**: masteriza (−14 LUFS, pico −1 dB) y publica en su hueco de `equipo/plan.json` → `parrilla_diaria`. Si una pieza no tiene ≥ 90 a 60 min de su hueco, el relevo (`relevo.py`) pone la siguiente aprobada; nunca un hueco vacío habiendo aprobadas.
7. **Redes:** Instagram, Facebook y YouTube por el ciclo; TikTok en espejo por Zernio. Si una red falla, `publicar_gh.py` reintenta en pasadas siguientes (hasta 4 reintentos y 7 días).
8. **Borrado** (§7): cuando está en las redes, el vídeo se elimina.
`post.json` lleva `prueba_no_seguidores: false` (publicación directa). Sin textos repetidos entre piezas; nadie publica a mano para compensar un fallo.

## 3. Formatos y reglas por red
Detalle por red y bucle de monetización: `equipo/serie_jambo.md` (§6, §11, §12).
| Pieza | Duración | Reglas |
|---|---|---|
| Episodio de El Jambo | 45-70 s | Apertura en frío con `titulo_fijo` (≤ 10 palabras) desde el fotograma 0; remate de Neo + enseñanza (sin decir «moraleja»); promo de 3 s al final; silencios ≤ 0,6 s; −14 LUFS, pico −1 dB. Versión corta ≤ 25 s para TikTok y 1 de cada 5 en YouTube |
| Promo de app | 25-45 s (en TikTok ≤ 20 s) | ANTES/DESPUÉS con bucle de retención (problema real → pregunta → la app lo resuelve en pantalla con datos ficticios → resultado). Abre con lo que no hacen las demás (IA, cámara, lectura de documentos…). Silencios ≤ 1,5 s; cierre ≤ 3 s con logo 2026 y «By Neogest Lab»; «Enlace en el perfil», nunca la URL en pantalla |
| Reel de datos | corto | Cada cifra con fuente oficial abierta y `estado: "verificado"` (`equipo/FORMATO_DATOS.md`); misma voz, música y volumen que la promo |
**Cierre obligatorio en promos y posts de app:** «Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso», con el enlace `https://centro-de-contenido-apps-2f0a3cd6.base44.app/solicitar?app=<slug>&src=instagram|facebook|youtube|tiktok|linkedin|google`. Excepción: Factura7D «Pruébala gratis: 2 facturas al mes, sin permanencia». Prohibido «comenta X y te envío» y «palabra clave → DM». Nunca se escribe a quien no lo haya pedido (LSSI art. 21).
**Por red:**
- **Instagram:** reel; texto en 3 líneas (situación con colectivo = `titulo_fijo`; «Mándaselo a…»; pregunta que se contesta con una palabra o cifra), luego prueba gratuita y avisos de IA/ficción; 3-5 hashtags; nunca «Moraleja».
- **YouTube:** Short; título ≤ 45 caracteres + « #Shorts» (colectivo + situación + emoji; sin «IA», «app» ni «Neogest»); comentario fijado = pregunta, nunca enlace; descripción con `/solicitar?…&src=youtube`, «Web: neogestlab.com» y «By Neogest Lab»; ≤ 3 hashtags.
- **Facebook:** texto en 3 líneas («Compártelo con… 😂»), ≤ 3 hashtags; el enlace de prueba SOLO en el primer comentario (lo pone `facebook.py`); máx. 4 reels al día en total; un vídeo se sube una sola vez.
- **TikTok:** @neogestlab, espejo de Instagram vía Zernio (`herramientas/redes_zernio.py`, `equipo/zernio/config.json`); siempre la versión corta ≤ 25 s (`tiktok.video_corto`); primera línea = `titulo_fijo` con palabras de búsqueda; etiqueta oficial «Generado por IA».
**Cadencia:** 5 episodios nuevos de Neo al día cuando haya reserva (`equipo/reserva.md`); parrilla de `equipo/plan.json` (Madrid: 08:30, 11:30, 13:40, 16:30, 19:40, 21:30; el hueco de 13:40 es de la promo de app). Mín. 100 min entre piezas de un canal; máx. 6 por canal y día. Mezcla de promos: 70 % presupuestos y facturas para autónomos y pymes, 30 % trucos de IA. Una app por post; ninguna se presenta para un solo sector. Sin publicidad de pago salvo orden del dueño.

## 4. Calidad
- **Puerta dura:** `calidad.json` {aprobado, nota, motivos, como_arreglarlo}; el ciclo solo publica con `aprobado: true` y nota ≥ 90 (`equipo/estandar_calidad.md` v10: «parece hecho por humanos»; si suena a IA, máx. 89). Hay que dar nota a toda pieza renderizada (ninguna > 2 h sin nota).
- **Motivos de rechazo comunes:** promo sin ANTES/DESPUÉS o que abre con funciones básicas; función no incluida en `equipo/hechos_verificados.json`, cliente o cifra inventados; episodio sin giro, sin recuerdo dicho en una réplica o sin enseñanza final; «moraleja» en vídeo o post; sin atribución musical en el texto; voz ininteligible o palabra de `equipo/voz_palabras_dificiles.json`; silencios por encima del máximo; promo con edge-tts sin nota en `post.json`; logo NL neón o cierre sin isotipo 2026; voz del dueño; episodio de más de 70 s o menos de 40 s; cierre prohibido.
- **Expiración:** un `calidad.json` anterior al render, o marcado `caducado`, no vale y se reevalúa; un `video_externo` nuevo lo caduca. Una rechazada no bloquea: el relevo cubre su hueco con la siguiente aprobada; si el rechazo es solo de texto, `creador_api.yml` lo arregla; si es de vídeo o guion, se rehace la pieza.
- Lo técnico (volumen, pico, silencio final, isotipo) lo corrige la máquina.
- **Guion v7 vs antiguo (1/12/2026):** los bloques V1-V7 de la biblia v7 son bloqueantes SOLO para piezas con guion v7; los episodios con guion anterior al corte (`2026-11-30T16:00Z`, PR #58) se evalúan con el estándar v10 y conservan todo lo demás (audio, LUFS, 45-70 s, cold open, marca). Criterio único en `herramientas/version_guion.py` (campos v7, o fecha `_generado` ≥ corte, o fecha desconocida = v7): un guion nuevo sin campos v7 NO pasa por antiguo. Un rechazo previo por V1-V7 de una pieza antigua se reevalúa solo (`piezas_pendientes`; `python3 herramientas/version_guion.py reevaluar [--aplicar]`), sin tocar `cuando` ni el vídeo.

## 5. Marca y cuentas
- **Cuentas oficiales:** Instagram @neogestlab · YouTube NeogestLab (@neogestlab, ID `UCEDMuvCre43IhS0sR6aNEew`) · página de Facebook Neogestlab (ID `1437632859434095`) · TikTok @neogestlab (sin punto; «@neogest.lab» con punto es OTRA cuenta y nunca se publica ahí). Zernio, cuenta correcta de TikTok: account_id `6b01dae0a3545a8f6bb38ad6` (`6b00b30e062d3d918320d801` es de «neogest.lab» y NO se usa). @iafacil.trucos y @nosabesloquehasvisto son nombres antiguos de la misma cuenta.
- **Web propia:** www.neogestlab.com (escaparate de la empresa; el dueño la pega a mano en el perfil de cada red). El CTA de prueba gratuita en posts y vídeos sigue siendo el `/solicitar` del Centro de Contenido Apps (Base44).
- **Logo 2026:** isotipo «N» de circuitos + «NEOGEST LAB». Kit oficial (solo estos archivos, nunca redibujar): https://flashy-seven-flow-pro.base44.app/marca-2026/ · URL permanente: https://media.base44.com/images/public/6ae5244d4e2b32702f0a3cd6/711454aae_neogestlab-logo-2026.webp
- **PROHIBIDO** el logo «NL» neón (`c25965060_neogest-lab-logo.webp`) y su paleta azul/magenta/coral.
- **Paleta 2026:** #13305A, #12B8C8, #8DC63F, #404040, fondo negativo #071226. Tipografía Montserrat. Firma exacta «By Neogest Lab». Cada app conserva su nombre.
- **Apps:** solo funciones de `hechos_verificados` (nunca `prohibido_afirmar`); no decir «gratis para siempre». Demos solo con datos ficticios. AjReparacion Gestión original (`698ebd645b1870b1a0a9be3b`) y la web del taller son intocables; las demos, en AJ Sistema DEMO (`6ae702b32d473b8561ad5afb`). MEDICATOR: «consulta la base de datos oficial de la AEMPS» (nunca «avalada»), sin consejos médicos, sin decir «IA» en su lectura de papeles. Recepcionista 24h (asistente telefónico con IA): solo «desde 150 € al mes», cierre «Solicita información gratuita», sin nombrar al proveedor; si hay llamadas, rotuladas «Llamada real a un asistente en funcionamiento» o «Recreación». Planes gratis: Factura7D 2 facturas al mes; APPCC Fácil 2 puntos e informe de 1 día. Sin precios de Gestión Integral 7D ni medios de pago concretos hasta que el dueño decida.
- **Métrica que manda:** altas en prueba gratuita de Gestión Integral 7D, no seguidores.

## 6. Voces y música
- **ElevenLabs** (única herramienta de pago; tope 30.000 caracteres/mes, los créditos del mes se gastan enteros dentro de ese tope, nunca se compra saldo ni se sube de plan): narrador Martin Osborne (Polished and Energetic) `D7dkYvH17OKLgp4SLulf` para promos, reels de datos y vídeos de la empresa; **Johnny** `HMCmDsbKeaSZp5LMOYKR` solo para Neo, que debe sonar siempre igual. Ningún audio se genera dos veces: índice `equipo/voces_indice.json` (`eleven_<voz>_<hash>.mp3`); las frases fijas (cierre, «Enlace en el perfil», nombres de apps) se generan una vez.
- **Gemini** pone las voces diseñadas de los personajes (`equipo/voz_gemini.json`, `herramientas/voces_gemini.py`), frase a frase con la emoción (`emo`) del guion. Jambo: voz real de calle, del sur y con ceceo (bloque `jambo_voz_calle`, `voice_jsbas0g97111`), 1,7 palabras/s, sin acelerarle más de 1,2x; si el episodio pasa de 70 s se recorta texto.
- **edge-tts NO es respaldo de ninguna voz con nombre** (orden del dueño 29/11/2026): es una voz distinta y no se mezcla. Neo (Johnny), Martin (promos/datos) y Rosa, Felipe, Sindy, Jambo y Conchaquetón (voces Gemini diseñadas, `equipo/voz_gemini.json`) mantienen SIEMPRE su voz. Sin cuota la pieza ESPERA, no sale con otra voz (ver «Reparto de ElevenLabs y espera de voz»). `equipo/voz.json` solo queda para borradores y piezas antiguas ya publicadas.
- **Reparto de ElevenLabs (tope 30.000 caracteres/mes):** episodios de El Jambo (solo Neo, ≈138 caracteres por episodio) **23.000** · promos y reels de datos (Martin) **6.500** · reserva **500**. El gasto de cada tipo en el mes en curso lo cuenta `equipo/control/eleven_gasto.json` (`{mes, episodios, promos}`; lo actualizan `render.mjs` y `voz.mjs` al pagar cada frase y lo commitea el workflow; cambia el mes, vuelve a 0) y además nunca se supera el saldo real de `user_read` (límite − 500) cuando la clave lo permite. Las frases ya generadas se cachean por hash (voz+texto) con `actions/cache`: ni los reintentos ni la versión corta gastan dos veces.
- **Espera de voz (`_espera_voz`):** sin clave, con 401/429/sin saldo o sin cuota de Gemini, el episodio no se renderiza con otra voz: `post.json` lleva `_espera_voz: "<motivo>"` y `_espera_voz_desde`, `_intentos_render` no sube, la pasada sigue con el siguiente y el Controlador no dispara R7 ni lo expira antes de su hora + 12 h (ESTADO.md lista los motivos). Se reevalúa cuando cambia el mes, el saldo, la clave o la cuota (cada 30 min por el cron del workflow, sin gastar minutos si nada cambió). Gemini: 10 peticiones/día por modelo × 2 modelos y por clave (varias claves, ver arriba); un lote cuesta una por personaje (≈5), cuenta diaria por clave en `equipo/control/gemini_gasto.json` y voces guardadas por episodio y guion en la release «voces».
- **Varias claves de Gemini (30/11/2026):** secretos `GEMINI_API_KEY`, `GEMINI_API_KEY_2` … `GEMINI_API_KEY_10` (las ausentes se ignoran). Cada clave tiene su cuota (20/día de voz); al dar 429 se pasa a la siguiente con el mismo modelo y la misma voz (nunca otra voz ni edge-tts); clave rechazada = inválida hoy. `_espera_voz` por falta de cuota solo cuando TODAS están agotadas o inválidas; si el dueño añade o cambia una clave, se reevalúa sin esperar. Contador por clave en `gemini_gasto.json` (solo huecos y huella, nunca la clave). Cómo añadir una: `herramientas/LEEME_claves_gemini.md`.
- **Registro:** todos los personajes hablan vulgar y de barrio; Neo es el único culto y respetuoso.
- **Pronunciación:** «Aj» = «Ajota» de corrido; «Excel» = «Éxcel». Cifras en letra, sin palabras en inglés ni «IA» en la voz, nunca un nombre propio como primera palabra (whisper falla).
- **Voz limpia, sin eco ni reverb:** una frase por archivo, silenceremove −45 dB, 48 kHz, highpass 70 Hz, compresor 2,5:1; música a 0,6 con ducking; máster −14 LUFS, pico real −1 dB.
- **Música** en primer plano, sin tapar la voz: Kevin MacLeod («Música: "<título>" de Kevin MacLeod (incompetech.com), licencia CC BY 4.0») o biblioteca Pixabay; nada de licencia dudosa. No repetir pista en episodios seguidos.
- PROHIBIDA la voz del dueño y sus clones. Retirados Chatterbox, MeloTTS, Kokoro, Pocket TTS y Piper.

## 7. Retención y borrado
- Tras publicar en todas las redes (Instagram, Facebook, YouTube y TikTok por Zernio) el vídeo se borra de la release «cola» y de cualquier otro sitio. En `publicados/` solo quedan `guion.json`, `post.json`, `resultado.json` y `calidad.json`.
- **Única excepción:** las promos de app de mejor resultado (nota ≥ 90 y rendimiento sobre la media de promos) se guardan en la release «promos» con una línea en `equipo/promos_biblioteca.json` (app, fichero, nota, métricas, veces publicada, última vez). Se republican rotando (la que más tiempo lleve sin salir, con texto y título nuevos, sin repetir en 7 días en el mismo canal); si rinde peor que la media dos veces seguidas, sale de la biblioteca.
- No se borra de la release hasta que la pieza está en las redes. Vídeos y audios nunca en git. Audio, música y clips sin usar sí se reutilizan.

## 8. Autonomía y avisos
- **Sin avisos al dueño.** Atascos y errores los resuelve el sistema (Controlador, relevo, reintentos). Los agentes no piden a otros que lancen workflows.
- Solo se escribe al dueño una línea en `equipo/pendiente_usuario.md` cuando falta algo que solo él puede dar: renovar `PAGE_TOKEN` de Meta (código 190), credenciales de YouTube, claves, decisiones, web en los perfiles, crear LinkedIn/Google Business.
- `equipo/tablon.md` solo para lo que exige juicio de contenido.

## 9. Cuando algo falla
1. Abre `equipo/control/ESTADO.md` (semáforo, piezas paradas, acciones, `sin_solucion_auto`) y el panel `docs/index.html`.
2. Mira `equipo/atascos.md`: cada pieza parada, su motivo y qué la desbloquea.
3. Pestaña Actions: busca el último workflow en rojo y lee su log.
4. Sin render: ¿hay `spec.json`? Sí → `render_piezas.yml`; no → hay que escribir el `spec.json` de la pieza.
5. Sin nota: lanza `calidad_api.yml`. Rechazada: lee `motivos` y `como_arreglarlo` de su `calidad.json`.
6. Sin reserva (`equipo/reserva.md`): el relevo cubre con aprobadas; si no hay, corre el guionista y el render.
7. Error 401/403/190 en una red: secreto caducado → una línea en `pendiente_usuario.md` (único aviso permitido).
8. Fallo técnico repetido en 2 piezas, o un control que bloquea en falso: se arregla en el código, no pieza a pieza.

## Orden del dueño 29/11/2026 — todo trabaja en GitHub, en paralelo
Reglas cortas y vinculantes (render en paralelo, PR `render-paralelo`):
- Producir y publicar episodios corre SOLO en GitHub Actions: sin PC ni sesiones de Claude.
- Se reparte en paralelo para que salgan antes: voces en un solo job con rondas internas de reparación; render en matriz (1 episodio por job, `max-parallel: 8`, deja ≥ 12 jobs libres de los ~20 de la cuenta); guardado único; Calidad y ciclo encadenados con `workflow_run`.
- Gasto de ElevenLabs inalterado: tope 30.000/mes = 23.000 episodios + 6.500 promos + 500 reserva. Neo solo con Johnny. Caché por hash (voz+ajustes+texto). Neo se paga una vez, en el job `voces`; los jobs de render no pagan ni tocan el contador.
- El reparto va SIEMPRE con voces Gemini diseñadas, nunca edge-tts: si falta cuota o voz, el episodio espera (`_espera_voz`).
- Calidad ≥ 90 sin excepciones. El ciclo nunca renderiza. Ningún episodio sin `video_externo` se publica.
- Ningún agente de Claude entra en la ruta de producción: solo el reloj externo de Haiku lanza workflows y los comentarios de Instagram corren en el PC del dueño de 17 a 20 h.

### Render de episodios en paralelo (29/11/2026)
- `voces`: `voces_para_cola.py` repite tandas de «reparar» solo de lo que falta (hasta 12 tandas) hasta completar, agotar la cuota Gemini (20/día, 14/pasada, `gemini_gasto.json`) o llegar a 19 min; después `preparar_listos.py` genera a Neo (misma lógica que `render.mjs`, `eleven_neo.mjs`) y publica los ids completos. Sube el artefacto `listos`.
- `render`: matriz sobre esos ids, `orquestar_episodios.mjs` con `NEO_PREGENERADO=1` (solo caché, no paga). `guardar`: aplica las claves de todos los artefactos sobre main con `aplicar_claves_render.py`.
- Entre pasadas de reintento de voces el mínimo baja de 25 a 12 min mientras quede cuota Gemini (`episodios_pendientes.py`). R7 también lanza si un episodio en espera de Gemini ya tiene sus voces completas en la release «voces».
- Tiempo estimado (4 episodios): una pasada sin reintentos ~18 min antes y ~17 min ahora (el ahorro de render, ~4 min, lo compensa el segundo montaje de herramientas); con una ronda de reintento de voces ~57 min antes (18 + 25 de espera + ~14) y ~26 min ahora (rondas dentro del job). Con 8 episodios en una pasada: ~24 min antes, ~18 ahora. Son estimaciones, no medidas.

## 9 bis. Recortes de El Jambo (30/11/2026, orden del dueño: presencia activa 5-7 días además de los capítulos)
- **Qué son:** tramos de 15-25 s (vertical 9:16) de episodios ya publicados cuyo mp4 sigue en la release «render»: golpe con `risa: true`, pregunta existencial + respuesta de Neo, gancho o remate de Neo. 2-3 por episodio, sin solaparse ni repetir (registro `equipo/recortes/registro.json` por episodio + tramo). Corte en los silencios entre réplicas (Whisper local sobre la voz; si no alinea con garantías, no se recorta), gancho en pantalla en los primeros segundos, tarjeta corta de marca (logo oficial 2026, «By Neogest Lab», «Episodio completo en el perfil») y máster −14 LUFS / pico ≤ −1 dBFS. **Coste 0:** solo ffmpeg; no se cambia ninguna voz.
- **Cómo corre:** el Controlador (R11) lanza `render_recortes.yml` cuando quedan pocos recortes en cola; este crea `cola/rec<NNN>_<tramo>_<slug>/` (`post.json` con `tipo: "recorte"`, `video_externo`, `cuando` ya repartido, `recorte.json`). Desde ahí es una pieza más: el ciclo descarga y masteriza, Calidad la evalúa (≥ 90, con su apartado de recortes en `calidad_api.py`) y `publicar_gh.py` la publica en Instagram, YouTube y Facebook; TikTok la espeja `redes_zernio.py` (siempre el propio recorte).
- **Interruptor y topes:** `equipo/control/recortes.json` → `activo` (false = no se genera, no se descarga, no se evalúa ni se publica), `tope_dia` (por defecto 5, además de los capítulos), `fecha_fin`, `separacion_min` (≥ 2 h entre recortes), `separacion_capitulo_min` (nunca en la hora de un capítulo), `redes_max_dia` (YouTube, Facebook y TikTok; Instagram recibe todos). Franjas de mayor audiencia según `equipo/aprendizaje_semana.md`.
- **Los capítulos mandan:** en cada pasada del ciclo se miran antes los capítulos; un recorte que falla no corta la pasada ni se reintenta; en YouTube y Facebook un recorte solo sale si después caben los capítulos que faltan hoy dentro del tope del canal; el relevo, el montaje de episodios y el contador de reserva ignoran los recortes. Los ids de recorte no llevan «jambo» (no cuentan como episodios de Neo en R6).

## 10. Registro de cambios
- 1/12/2026 · Calidad por versión de guion (`herramientas/version_guion.py`, `calidad_api.py`, `test_version_guion.py`); el montaje v7 mete las escenas de la pregunta existencial en `eps.json` y el `caso_id` en `_fuentes` del post. Sin coste de Gemini ni ElevenLabs.
- 30/11/2026 · Varias claves de Gemini (`GEMINI_API_KEY`, `_2`…`_10`): `herramientas/gemini_claves.py`, rotación en voces y Guionista, contador por clave, workflows con los secretos, `herramientas/LEEME_claves_gemini.md`, `test_gemini_claves.py`. Voces y modelos sin cambios; sin coste de Gemini ni ElevenLabs.
- 30/11/2026 · Recortes de El Jambo (§9 bis): `herramientas/recortes.py`, `render_recortes.yml`, regla R11 del Controlador, `equipo/control/recortes.json`. Sin coste de Gemini ni ElevenLabs.
- 29/11/2026 · Render de episodios en paralelo (voces → render matriz → guardar), Calidad y ciclo encadenados por `workflow_run`; gasto de ElevenLabs y calidad sin cambios.
- 29/11/2026 · Reescritura total: todo en Actions, sin sesiones Claude ni Base44 en producción; versión anterior en el historial de git (commit pendiente de anotar por quien haga el commit).
