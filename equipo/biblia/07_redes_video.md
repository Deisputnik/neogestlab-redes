<!-- Categoría de la Biblia de Neogest Lab. Índice: BIBLIA_NEOGEST_LAB.md -->
## 7. Comunicación, redes y vídeo

Esta sección es un resumen. Para producir o publicar contenido manda siempre el texto completo de `equipo/DIRECTIVA_VIGENTE.md` del repo `Deisputnik/neogestlab-redes`.

### Cuentas (§5)
- Instagram @neogestlab · YouTube NeogestLab (@neogestlab, ID `UCEDMuvCre43IhS0sR6aNEew`) · Facebook página «Neogestlab» (ID `1437632859434095`) · TikTok @neogestlab (sin punto).
- «@neogest.lab» (con punto) es OTRA cuenta: nunca se publica ahí. LinkedIn y Google Business los crea el dueño (§8).
- Las lleva el equipo de agentes del repo `Deisputnik/neogestlab-redes`.
- Todo el sistema de redes vive en GitHub (Actions) y funciona con el PC del dueño apagado; los vídeos no se hacen a mano con Claude (orden del 29-11-2026).
- Las cuentas antiguas ya no existen: no se publica en ellas, no se mencionan ni se enlazan.

### Cadencia (§3, orden del 10-12-2026, hasta nueva orden)
- **6 publicaciones al día por canal**: 4 de El Jambo (08:30, 16:30, 19:40 y 21:30), 1 promo de app (13:40) y 1 «¿Sabías que?» (11:30), hora de Madrid.
- **Lo que no funciona se rehace y se republica, y cuenta como publicación nueva.**
- **«¿Sabías que?»**: historia curiosa y real que engancha, para variar la serie. Gancho «¿Sabías que…?» en menos de 3 s, 45-70 s, Neo da el dato verificado (fuente anotada en `post.json`), Felipe y Sindy reaccionan, moraleja de bar. Cero invención. **Formato aprobado por el dueño el 10-12-2026.** Su generador (`guionista_gemini.py --formato sabias_que`, solo con datos verificados del banco `equipo/sabias_que_hechos.json`): si el hueco no tiene pieza aprobada, lo sigue ocupando el siguiente Jambo aprobado. El generador se lanza solo 1 vez al día, y solo si hay hechos libres en el banco (sin hechos no gasta API). Ficha del formato: `equipo/serie_jambo.md` §19.
- Mínimo 100 min entre piezas de un canal.
- **Rehechos (orden del 12-12-2026): lo que no funciona se rehace con fórmula nueva y se publica ~5 más al día, sin quitar ni mover nada de lo establecido.** Se reaprovecha el vídeo original (solo ffmpeg y Whisper local; sin Gemini ni ElevenLabs, coste 0): los episodios con peor retención (por debajo de la mediana del canal, el peor primero, una sola vez cada uno) vuelven como pieza extra con una fórmula distinta, alternadas para compararlas: **golpe_primero** (abre con el golpe del giro y sigue con el episodio íntegro; solo si su hilo es coherente) y **expres_directo** (gancho → golpe → remate en 15-25 s, también TikTok). Calidad ≥ 90 como siempre. Cuando una fórmula gane con datos (≥ 4 piezas, +3 puntos sobre la mediana y sobre las demás: `equipo/rehechos/veredicto.md`), se aplica al guion y al montaje de todo el proyecto. Interruptor y topes: `equipo/control/rehechos.json`; **Van independientes del flujo normal (orden del 12-12-2026):** carril propio en cada pasada (un reel normal y, además, un rehecho), sin contar en el máximo de 6 por canal, sin mover huecos y con su propio horario y tope (5 al día, 09:30-23:30, separación 60 min); solo ceden en YouTube/Facebook para dejar cuota a los capítulos. Detalle en `DIRECTIVA_VIGENTE.md` §9 quater.
- **Coherencia y humor del guion (orden del 12-12-2026):** la historia debe tener coherencia general: se resume en una frase causal sin «y luego», un solo conflicto de principio a fin, lo sembrado se cobra en el giro o el remate, el humor nace de la situación y el remate de Neo cierra esa misma historia. Va en el prompt del Guionista (apartado P2) y en Calidad (nota < 90 con motivo «HILO»); `equipo/manual_humor.md` §9.
- Promos: 70 % presupuestos y facturas para autónomos y pymes, 30 % trucos de IA.
- LinkedIn y Google Business: sin dato.
- Menos API: Calidad evalúa 4 piezas por pasada como máximo; Comunidad, 10 comentarios.

### Reglas de contenido y marca (§0, §5)
- Solo funciones de `equipo/hechos_verificados.json`; nada de clientes, reseñas, cifras ni precios inventados. Demos con datos ficticios.
- La promo abre con lo que no hacen las demás (IA, cámara) y sigue ANTES/DESPUÉS; su gancho copia las 3 mejores piezas de la semana.
- MEDICATOR: «consulta la base de datos oficial de la AEMPS» (nunca «avalada»), sin consejos médicos ni «IA».
- Logo 2026: isotipo «N» de circuitos + «NEOGEST LAB»; Montserrat; «By Neogest Lab». PROHIBIDO el logo «NL» neón.
- Métrica: altas en prueba gratuita de Gestión Integral 7D. Enlaces con `src=<red>`.
- **SaniFacil** (nuevo nombre de APPCC Fácil, 9-12-2026): se está rehaciendo; no se promociona ni se prometen sus funciones hasta actualizar `hechos_verificados.json`.

### Formatos (§3)
- **Episodio de El Jambo, 45-70 s:** apertura en frío con `titulo_fijo` (≤ 10 palabras) desde el fotograma 0; **todo plano de la casa por fuera dura 0,7 s** (orden del 10-12-2026, la gente abandonaba ahí; nunca dos seguidos); remate de Neo + enseñanza (nunca «moraleja»); **final: el Jambo hace una pregunta absurda pero original y Neo responde «Sin créditos de uso.»** (como una IA que se queda sin sesión); promo de 3 s al final; silencios ≤ 0,6 s. Versión corta ≤ 25 s para TikTok y 1 de cada 5 en YouTube.
- **Promo de app, 25-45 s** (TikTok ≤ 20 s): silencios ≤ 1,5 s; cierre ≤ 3 s con logo 2026 y «By Neogest Lab»; «Enlace en el perfil», nunca la URL.
- **Reel de datos, corto:** cifra con fuente oficial verificada.
- Todo: −14 LUFS, pico −1 dB.
- Instagram: 3-5 hashtags. YouTube: título ≤ 45 caracteres + « #Shorts». Facebook: enlace solo en el primer comentario. TikTok: etiqueta «Generado por IA».

### Cierres (§3)
- Obligatorio: «Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso», con `/solicitar?app=<slug>&src=instagram|facebook|youtube|tiktok|linkedin|google`.
- Excepciones: Factura7D «Pruébala gratis: 2 facturas al mes, sin permanencia»; Recepcionista 24h (sin precio fijado: no se cita precio; sin nombrar al proveedor), Neogest Secretario (decidido el 7-12-2026), AJ Sistema y servicios a medida «Solicita información gratuita».
- Prohibido: «comenta X y te envío», «palabra clave → DM». Nunca escribir a quien no lo pidió (LSSI art. 21).

### Personajes de El Jambo (identidad dada por el dueño; se completa personaje a personaje)
Ficha completa de cada uno: `equipo/personajes/<nombre>.md`; manda sobre cualquier origen anterior. Ficción de humor, sin víctimas reales. No se inventan hechos de su pasado: lo que falta lo pone el dueño.
- **Rosa Melano** (10-12-2026). Mujer muy guapa, sin madurar emocionalmente y llena de complejos inexistentes. Coletilla fija: «¡Cómeme los huevos!». Las parejas que ha tenido no le han funcionado: para ella el amor es una tara mental. Su padre abandonó a sus hijos para vivir mejor sin ellos y, aun así, la acompaña a todas partes porque a ella le da seguridad. La tiene manipulada emocionalmente para que no madure: si madura se irá y lo dejará solo, y él no sabe estar solo (le tiene miedo a la soledad). Ella tampoco se mueve por comodidad: con la vivienda como está, ahora no puede permitirse irse. Le compra hasta la ropa interior a su padre. El padre no tiene nombre propio; su personalidad y voz están más abajo y en `equipo/personajes/padre.md`. **Lo que quiere de verdad (aclarado por el dueño el 12/12/2026):** en el fondo querría ser más feliz y vivir su vida; su padre la frena y la coarta porque la quiere de chacha para él (le hace de asistenta para todo) y le tiene miedo a quedarse solo en la vida. Con él al lado es valiente y suelta «¡Cómeme los huevos!»; cuando él se aparta, se encoge. Es ternura, nunca burla: el público debe querer que se libere, y el padre es quien queda en evidencia sin explicarlo.
- **El Pintas:** ver «Voces y música» (estafador total, pero con gracia).
- **Padre de Rosa** (10-12-2026, pilotos aprobados; ficha `equipo/personajes/padre.md`). Unos 60 años, algo subido de peso, pelo corto y blanco; caprichoso, aficionado al dinero, no predica con el ejemplo. **Ante cualquier problema ajeno dice «eso es del corasón»** (nunca «mi corasón», orden del 14/12/2026), aunque sea de dinero; es muy caprichoso (compra cosas que no usa o usa tres días). Voz Gaspar `nMvZRihyU408YNgNXHuX` y seseo escrito solo en sus réplicas (resibía, corasón, vesino). Rosa habla escondida detrás de él. 1 réplica por episodio (2 si protagoniza Rosa, 3-4 si protagoniza él): la serie no gira en torno a ellos. Sin nombre propio. **Desde el 13-12-2026 salía en todos los episodios nuevos; desde el 15-12-2026 sigue saliendo (todos hablan), pero con 1 réplica y sin arco de Rosa salvo en los capítulos que protagonizan ella o él.** La cabra se reparte sola en todos; los episodios escritos antes no lo llevan.
- **Concha Quetón es una mujer:** moño, pestañas, blusa, sin corbata.
- **Felipe:** coletilla «Lo vi en Tok Tok» (10-12-2026). **Personalidad (13-12-2026, ficha `equipo/personajes/felipe.md`):** no sabe decir que no (a todo dice que sí), buena persona a la que siempre toman el pelo, novia asiática que le grita delante de la gente (nunca burla de su origen), se tira gases todo el rato, encuentra en la basura cosas inútiles que para él sirven (algo de Diógenes).
- **La cabra (10-12-2026):** cruza el fondo sin motivo, con un pase fugaz de 0,5 s (orden del 11-12-2026: «casi ni se vea, pero se vea»), por delante de los personajes y siempre con un adorno bizarro distinto; nadie la comenta; 1-3 cruces por episodio.
- **Personalidad de todo el reparto (14-12-2026, auditada tras la pregunta del dueño):** ya tienen sección «Personalidad» en `equipo/personajes/` Felipe, Padre, Rosa («Quién es» y «Lo que quiere de verdad»), Jambo («Actitud»), Sindy (dice lo que nadie dice), Concha (frío, «la semana que viene», Ramón) y Neo (IA culta, seca y literal; cierra con «Sin créditos de uso.»). Las de Sindy, Concha y Neo son un resumen de sus fichas de origen, sin rasgos inventados; el dueño puede añadir o cambiar lo que quiera.

- **Protagonista rotatorio, todos en escena y continuidad (14-12-2026, orden del dueño: «los guiones siguen sin entenderse, cada personaje va a lo suyo, no hay nexo entre ellos»).** Cada episodio nuevo se centra en UN personaje y los demás aportan; salen todos (Rosa, Felipe, Sindy, Jambo, el padre, Concha y Neo hablan) y el protagonista rota (lo decide el código por número de capítulo, `herramientas/protagonista.py`). **Orden del 15-12-2026: «estáis poniendo demasiado protagonista a Rosa y su padre, hay que ir rotando»:** rotación de 10 en la que Jambo, Felipe, Sindy y Concha protagonizan 2 de cada 10 y Rosa y el padre 1 de cada 10 (antes 2 de cada 6), nunca el mismo dos seguidos; fuera de su capítulo el padre dice 1 réplica (2 si protagoniza Rosa) y Rosa 2 como mucho: salen, pero no mandan. Un solo lío, el del protagonista (`lio_del_protagonista`); cada uno pone una pieza distinta (`aporta`); cada réplica contesta a la anterior; situación real y cotidiana; cada capítulo retoma un hilo del anterior (`continuidad`) y su `avance_siguiente` deja colgado al protagonista del siguiente. Solo guiones `_guion_v10` (los anteriores no se tocan). Calidad: bloque V10 de `estandar_calidad.md`.

### Voces y música (§6, §10)
- **Velocidad de la voz del Jambo (14-12-2026, orden del dueño: «es demasiado lenta»):** factor de velocidad 0,86 → 1,05 (tope 1,12) y pausa de «por mis hijos» 0,6 → 0,4 s (`herramientas/reparto_eleven.py`).
- Neo: Johnny `HMCmDsbKeaSZp5LMOYKR`. Promos, datos y empresa: Martin Osborne `D7dkYvH17OKLgp4SLulf`.
- Jambo (el Pintas): voz clonada elegida por el dueño `xHfmrlMkHQXHx8NGLGLE` (10-12-2026), más ágil desde el 14-12-2026 (velocidad ×1,05, tope 1,12 en `reparto_eleven.py`). Rosa: Engracia `CAUZuxZlJAKTgeXNvW7T`; Felipe: Anselmo `9ZO1spxvhrxOOrY16KSJ`; Sindy: Candela `lK0ONLTrmcFYJ2Of0rej`; Concha: Granny `M9RTtrzRACmbUzsEMq8p`.
- Reparto ElevenLabs hasta el 4-1-2027; Gemini es la reserva; un capítulo nunca mezcla motores; sin saldo la pieza espera. edge-tts NO es respaldo. Prohibida la voz del dueño y sus clones.
- **El Pintas (orden del dueño, 10-12-2026): estafador total, pero con gracia.** Timador de barrio con labia, aplomo y sonrisa («negocio», «precio de amigo», «solo hoy»); si lo pillan, no pierde el aire. Estafas de cartón, sin víctimas reales ni métodos replicables. Repite «¡Qué pasa, loco!» y «¡Pero qué dices, loco!» **al menos 3 veces por episodio** (el validador lo exige) y cierra sus peticiones con «Dame algo, [pausa de 0,6 s] por mis hijos» (silencio SSML antes de «por mis hijos», `reparto_eleven.pausa_coletilla`). Réplicas de hasta 14 palabras; emociones `chulea`, `ironia`, `susurra`, `grita`, nunca `cansado`. Voz más expresiva y fluida (`AJUSTES_JAMBO` en `herramientas/reparto_eleven.py`). Ficha: `equipo/personajes/jambo.md` y `equipo/serie_jambo.md` §5.
- **Voz del Jambo/Pintas:** está en darbishf (cuenta de la clave del repo), con el resto del reparto, y copiada en ajreparcion con el id `zv9GnY3XtGDzE2hCSzyw` (verificado el 13-12-2026). Cambiarla es solo cambiar el `id` en `equipo/voz_gemini.json` (`eleven_principal.voces.jambo`); los IDs son por cuenta. Antes de producción: prueba de `control_audio.py`, acento de España/andaluz y tildes.
- **Padre de Rosa: Gaspar · Raspy Grumpy Spanish Man** `nMvZRihyU408YNgNXHuX` (biblioteca compartida; `pilotos_voces.py` la añade a la cuenta del flujo; Concha, mujer: Granny).
- **Decorados 3D (10-12-2026):** `salon3d`, `cocina3d`, `dormitorio3d`, `bano3d`, `pasillo3d` y `portal3d`, día y noche, con luz, texturas y atrezo (`render/estudio/scripts/decorados3d.mjs`); los vectoriales `salon2`/`cocina2`/`portal` quedan de reserva.
- **«Neogest Lab» se pronuncia «Neojést Lab»** (corrección de código en `reparto_eleven.pronunciar_marca`, `gen_episodios.py` y `gen_promos.py`; los subtítulos no cambian). El control de audio rechaza «Neo Guest Lab».
- **Tildes y acentos:** español de España con todas las tildes y los signos ¿?¡! de apertura y cierre; el acento andaluz lo pone la voz, nunca el texto (no se escribe ceceo ni «illo»/«pa» nuevos).
- Voz: «Ajota» por AJ, «Éxcel»; cifras en letra, sin inglés ni «IA».
- Música: Kevin MacLeod («Música: "<título>" de Kevin MacLeod (incompetech.com), licencia CC BY 4.0») o Pixabay. Prohibidas `comedia:2` y `comedia:4`.

### ElevenLabs y gasto (§0.4, §6)
- Única herramienta de pago de las redes. Nunca saldo extra ni pago por uso.
- **Dos cuentas de ElevenLabs y créditos de sobra (orden del dueño, 10-12-2026, la tercera vez que lo dice):** darbishf tenía unos 20.000 créditos el 10-12 y su clave está en el repo (`ELEVENLABS_API_KEY`); ajreparcion se renovó el 12-12 con 30.000 y su clave es `ELEVENLABS_API_KEY_2` (que el dueño la haya puesto: sin dato; consta como pendiente en `equipo/pendiente_usuario.md`). Se gasta primero lo que caduca; manda la API.
- **El conector de ElevenLabs de las sesiones de Claude está en ajreparcion, no en la cuenta del repo:** no vale para saber el saldo del pipeline ni para generar voces de la serie mientras esté agotada, y los `voice_id` son por cuenta (la voz del Jambo tiene un id distinto en cada cuenta). Hay que convivir con las dos: `herramientas/elegir_eleven.py` elige la de más saldo y toda voz del reparto debe existir en ambas.
- Prioridad: Neo, luego promos y datos, luego respaldos. Ningún audio se genera dos veces.
- Banco de voz (9-12-2026): el sobrante que se perdería se guarda como locuciones de futuras promos (`equipo/banco_voz/`), solo en los últimos 3 días del ciclo y tras reservar la parrilla y 3.000 caracteres.
- Sin publicidad de pago salvo orden del dueño.

### Calidad y atascos (§4, §8, §9)
- Solo se publica con `calidad.json` aprobado y nota ≥ 90 (si suena a IA, máximo 89); el visto bueno expreso del dueño manda.
- La revisión de Calidad se hace nada más crear cada vídeo, y todo lo programado se publica a su hora (orden del 15-11-2026).
- **Copyright (orden del 9-12-2026):** antes de publicar nada se comprueba la licencia de la música y del resto del material. Alguien revisa YouTube Studio cada día: las reclamaciones de audio de Content ID bloquean vídeos y ponen en riesgo la cuenta. `youtube_guardia.yml` vigila 3 veces al día; Suno gratis no vale.

- **Rescate de guion (10-12-2026).** Toda pieza del Jambo rechazada por GUION o AUDIO (gancho que anuncia el chiste, remate débil, muletillas, voz que no coincide) la reescribe `rescate_guion_api.yml` (Sonnet; el reloj lo lanza 5 veces al día; sin candidatas no gasta API) con `herramientas/rescate_guion.py` (aplica a `guion.json` y `eps.json`, valida y reinicia el render) y el rol `equipo/roles/rescate_guion.md`. El Creador solo toca el texto del post y el Guionista solo genera episodios nuevos. Tope: 3 piezas por pasada y 3 rescates por pieza. `atascos.py` las asigna al rol «Rescate de guion».
- **Duración de las escenas de promo (`render/build.mjs`):** cada escena dura lo que su voz real + 0,3 s; `hold: true` conserva la duración del spec. Así no hay silencios mayores de 1,5 s.
- El validador de rescate valida el guion sin las escenas `pregunta` y sin los avisos «capítulo usado» / «pregunta repetida» / «coletilla reciente» que la pieza se provoca a sí misma.

### Apps: prioridad
Orden vigente (estrategia del 6-12-2026): Gestión Integral 7D (vender) + Factura7D (gancho Verifactu) + Gestoría7D → Patinete al Día (hasta el 22-1-2027) → GPS Andaluz (cuando haya voces) → MEDICATOR y GH PLUS → AJ Sistema y webs a medida → Bandeja Autónoma, Secretario y Neogest Taller (Taller solo con demo y ficha, sin precio) → resto. La directiva no fija otro orden.

### Qué se le pide al dueño
Sin avisos (§8). Solo una línea en `equipo/pendiente_usuario.md` si falta algo que solo él puede dar: claves, `PAGE_TOKEN` de Meta, credenciales de YouTube, decisiones, crear LinkedIn y Google Business.

### Pendiente de decidir
Precios de Gestión Integral 7D y medios de pago concretos; clave de ajreparcion en los secretos y su saldo real tras la renovación (se comprueba por API); enlace nuevo de SaniFacil.

Fuentes: `equipo/DIRECTIVA_VIGENTE.md` (revisada el 14-12-2026) y órdenes del dueño registradas hasta el 13-12-2026.
