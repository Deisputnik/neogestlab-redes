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
- **CADA DÍA, sin falta (orden del dueño 20-12-2026, «que no vuelva a pasar»):** 3 capítulos nuevos de El Jambo en formato sketch aprobado (16:30, 19:40 y 21:30; el guionista escribe 2 por la mañana y 1 por la tarde), 1 «¿Sabías que?» (11:30), 1 promo de app (13:40) y, aparte, **5 rehechos con nueva estrategia** (cuando se acaban los vídeos flojos nuevos, segunda vuelta con la otra fórmula a los rehechos de hace ≥ 7 días). Hora de Madrid. Se quita el hueco de las 08:30. Calidad no aplica a los sketches las reglas de la biblia v7 (caso real, avance, favorito, coletilla fija): tienen su propio validador.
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

### Personajes de El Jambo (revisión rol a rol del dueño, 19-12-2026)
Fuente para el guionista: `equipo/guionista_claude/reparto.md` (fichas cortas); versión larga en `equipo/personajes/<nombre>.md`. Ficción de humor sin víctimas reales, colectivos ni sustancias. No se inventa pasado: lo que falta lo pone el dueño.
- **Tono:** sitcom de verdad, humor NEGRO, realista y crítico con moraleja (hipocresía, trámites, consumo, vecindad, dinero), contra la situación y el poder, nunca contra colectivos ni víctimas. El más listo de todos es el que menos lo parece: el Nene.
- **El Nene** (antes «el Jambo»/«el Pintas»; id interno `jambo`): parece el tonto del barrio y es el más listo; el giro o el remate deja ver que iba un paso por delante. Entrada «¡Qué pasa, loco!» (≥2 por episodio; «¡Pero qué dices, loco!» máx. 1) y cierre de peticiones «Dame algo, por mis hijos». Dos modos (negocio / apuro), un oficio absurdo por capítulo (lo asigna el código), nunca le quita a quien no tiene, no sabe mentirle a Rosa, siempre devuelve algo y se pone colorado. Su único amor es Rosa; el padre se entromete. El padre de Rosa y él se llaman «nene» («¿Qué pasa, nene?»). Concha es solo la vecina que le fio un café.
- **Rosa:** muy guapa, un poco pija, sin madurar, complejos inexistentes; su padre la tiene a su servicio (chacha, chófer, paga). Le gusta el Nene y lo niega por complacer al padre; guarda sus regalos en el bolso; canta bajito y dibuja en servilletas. «¡Cómeme los huevos!» máx. 2 por episodio. Hasta 3 réplicas si no protagoniza.
- **Padre de Rosa:** ~60 años, caprichoso, dos caras, «Eso es del corasón» (seseo solo suyo). Compra todo el día en «Papazon» cosas que abandona a los 2 días (canoa, máquina de rayos UVA, una moto y otra moto…) y cursos de todo (hipnosis…) que no aplica. Rival de negocios del Nene, le pone precio a todo, aparta a Rosa con frases-escudo («Rosa, el bolso»), dicho de dinero con seseo («Lo barato sale caro, hijo»). 2 réplicas (3-4 si protagoniza).
- **Felipe Lotas:** barba, bermudas, despeinado, muy buena persona. Sentencia («Lo vi en Tok Tok») y dice que sí a lo contrario; desastre con la tecnología; saca de la basura cosas que sirven al desenlace. Un gag principal por episodio (lo asigna el código); gases solo 1 de cada 3. Su novia nunca sale: se cita su grito («¡Felipe, tengo hambre!», «¡Tú vas a comprar ahora!») y él responde «Te pido disculpas». Sin copa abollada ni rivalidad con Sindy.
- **Sindy Entes:** dice lo que nadie se atreve; su verdad desencadena el lío. Bolsa de pipas como objeto propio, «llega tarde» como gag, una réplica tierna con Neo, un secreto pequeño (le gusta alguien del portal, nunca dice quién).
- **Concha Quetón** (mujer): siempre tiene frío, habla con Ramón (bolsa de agua caliente, reacciona sin hablar), «la semana que viene» con plazo que crece; paga a tiempo 1 de cada 10 capítulos; hilo del café con el Nene.
- **Neo:** IA culta, seca y literal. Su remate es la moraleja crítica con un dato frío; batería al 14 % como gag; «Sin créditos de uso.» solo tras una pregunta del Nene de verdad absurda; con el padre, datos brutales; con Sindy, una réplica sin ironía; un fallo humano cada diez capítulos.
- **La cabra:** cruza el fondo sola; nunca se escribe ni se nombra.
- **Personajes nuevos aceptados (19-12-2026), aún sin voz ni dibujo (solo se citan):** amigos del Nene: el Ruskis (contacto de «importación» con papeles que no cuadran), el Anfeta (hiperactivo) y el Ojo Pollo (lo ve todo y habla una vez al final); el vecino «inspector» (administrador/portero), el niño del bloque y la madre de Felipe (solo por teléfono). Orden de alta con voz y dibujo: vecino inspector, Ojo Pollo, Anfeta, Ruskis.
- **Protagonista rotatorio y continuidad** (desde el 14-12-2026): un lío por episodio, el del protagonista; salen y hablan todos; cada capítulo retoma un hilo del anterior y deja colgado al protagonista del siguiente (`herramientas/protagonista.py`).

### Guionista y fórmula viral (19-12-2026)
- **Formato SKETCH v11 (19-12-2026, manda sobre lo de abajo para el guionista de Claude):** un capítulo = un sketch con UN juego absurdo en una situación cotidiana que escala tres veces entre 2-3 personajes; giro que sale del juego; remate y cierre de Neo; pregunta final del Nene como coletazo del mismo juego; un solo decorado y sin plano de la casa por fuera a mitad; 70-105 palabras de voz (≈ 55 s); quien habla se ve (Rosa no queda tapada por el padre) y el cierre sale con el protagonista. Ya no salen todos, ni hay guiño de país, hilo del capítulo anterior ni gags asignados por código. Validador `herramientas/sketch_v11.py`; crítico con aprobado ≥ 90; Concha habla más rápido (×1,12).
- **Remates (19-12-2026):** el vídeo acaba en el golpe: giro (revelación o inversión) y remate de Neo como última frase, concreto y corto; sin moraleja hablada ni pregunta final (la moraleja va de rótulo). Prohibidos los remates de pregunta absurda, juego de palabras flojo o resumen. El guionista escribe 5 remates y elige; el crítico exige REMATE ≥ 15. Se estudia la mecánica de lo que hace reír (sketches más compartidos, teoría del chiste), sin copiar chistes ajenos.
- **Coherencia ante todo (19-12-2026, orden del dueño: «menos personajes y que se entienda»):** rótulo con el titular real de la noticia desde el segundo 0; **el Inspector** (vecino administrador/portero; voz ElevenLabs «Toribio»; calvo, gafas, bigote y corbata) es el único personaje nuevo con voz y dibujo, ideal para noticias de normas, multas, trámites y alquileres; los demás nuevos siguen solo citados. Cada día: 3 sketches de noticias + 1 capítulo antiguo rehecho como sketch (de peor a mejor resultado: primero los de 0 vistas, luego menor % que se queda).
- **Sketches desde noticias reales (19-12-2026):** cada sketch parte de una noticia real de los últimos 45 días que la gente conoce (vivienda, comida, sueldos, trámites, consumo, leyes, tecnología), del país que sea; ficha `noticia` con titular, medio, fecha y enlace, y el remate de Neo dice la cifra real. Prohibidos los sucesos con víctimas (delitos sexuales, violencia, muertes, menores, cárcel), aunque el titular suene gracioso. 1 de cada 3, el Nene cierra con un «¿Sabías que…?» de una chorrada real o de una obviedad contada como misterio («la piscina del Titanic sigue llena de agua»). El banco de «¿Sabías que?» tiene 7 curiosidades nuevas verificadas (famosos, millonarios, ciencia absurda).
- Hasta el 1-1-2027 escribe la tarea programada «Guionista de Claude» (Sonnet, 08:37 y 14:37 de Madrid) con `herramientas/guionista_claude.py` (preparar → validador → crítico con contexto limpio → guardar). El guionista de Gemini está en pausa (`equipo/control/GUIONISTA_GEMINI_PAUSADO`).
- **Crítico** (`equipo/guionista_claude/critico.md`): 6 criterios de 20 puntos; PASA con ≥96/120, ninguno por debajo de 13 y ENGANCHE ≥15. Un guion que no pasa tras 2 vueltas no se guarda.
- **Mejoras aceptadas por el dueño:** primer segundo con la frase más fuerte y el protagonista en primer plano; el remate de Neo invita a discrepar o contar el propio caso; no se inventan coletillas nuevas para el Nene; 2 de cada 10 episodios «relámpago» (voz 80-92 palabras); cada episodio avanza un hilo (café, secreto de Sindy, el Nene y Rosa) y deja una pregunta pendiente; el crítico se calibra con datos reales (`herramientas/calibrar_critico.py`).
- **Calibración del 19-12-2026:** en 44 episodios, la nota de Calidad no predice ni la retención (correlación −0,01) ni las vistas (0,08). Los umbrales se ajustan con los datos de las próximas tandas.

### Rehechos anti-duplicado (orden del dueño, 19-12-2026)
- Además de los que no retienen, se rehacen los episodios con **cero o pocas vistas** (≤50; lista en `datos/sin_vistas.json`, sacada de las analíticas de Zernio/TikTok) y van primero. El 19-12 había 18 episodios con 0 vistas en TikTok tras más de 3 días.
- Todo rehecho sale con una **variante anti-duplicado** para que las redes no lo detecten como el mismo vídeo: zoom 3,5-6,4 % con recorte desplazado, color distinto, ritmo 2-4 % más rápido y sin metadatos (`herramientas/rehechos.py` → `variar_video`), además de título distinto.

### YouTube: lectura de Studio y ajustes (19-12-2026)
Fuente: YouTube Studio (capturas del dueño, 28 días hasta el 17-12-2026) y `claude/redes/youtube-studio-metricas-2026-12-19.md` del proyecto «Neogest Lab Corporativo».
- Audiencia mensual 21,7 mil, en subida fuerte desde mediados de diciembre; +55 suscriptores en 28 días (Studio marca +358 %). El 98,0 % son usuarios nuevos, el 2,0 % ocasionales y menos del 0,1 % habituales; los suscriptores aportan el 0,3 % del tiempo de visualización.
- Quién ve: México 29,2 %, Argentina 11,8 %, Colombia 6,6 % (España no entra entre los tres primeros; el 08-12 era 5,5 %). 25-34 años 39,4 %, 35-44 25,7 %, 18-24 12,1 %, 13-17 4,5 %. Mujeres 59,7 %. Móvil 59,0 %, televisión 30,7 % (covisionado 1,48), tableta 8,4 %. El 98,9 % de las visualizaciones es sin subtítulos.
- Qué funciona: 4 de los 5 más vistos entre usuarios nuevos empiezan por «Cuando…» (el primero, 3,2 mil; el mejor de la lectura del 08-12 era 1,2 mil). Los canales que más ve esta audiencia son de humor de sketches: Ale&Key (1,2 mil suscriptores) y Jurado Popular (55).
- Ajustes aplicados (reversibles; se miden hasta el 02-01-2027), en `DIRECTIVA_VIGENTE.md`: (1) YouTube no recibe promos de apps que dependen de España (Factura7D/Verifactu, Gestoría7D, Patinete al Día, SaniFacil/APPCC, GPS Andaluz, MEDICATOR; se marcan con `youtube.omitir: true`); ese hueco lo ocupa el siguiente Jambo o «¿Sabías que?» aprobado; Gestión Integral 7D, Secretario y Neogest Taller sí; (2) títulos «Cuando…» con situación universal, ≤ 45 caracteres + « #Shorts» y la palabra clave en los primeros 16; (3) descripción con «Suscríbete y mañana, el siguiente episodio.» y el avance del siguiente; (4) subtítulos en zona segura y humor apto para ver en familia.
- No se hace por falta de evidencia: pista de subtítulos aparte ni mover horarios (el 97 % del tráfico es del feed de Shorts; sin muestra para decidir).
- Medición: sin API de analytics (falta el alcance `yt-analytics.readonly` y Buzzfy no tiene YouTube): se lee Studio a mano cada ~7 días y se guarda en `datos/youtube_studio/` (foto del 19-12: `2026-12-19.{json,md}`).

### Voces y música (§6, §10)
- **Velocidad de la voz del Jambo (14-12-2026, orden del dueño: «es demasiado lenta»):** factor de velocidad 0,86 → 1,05 (tope 1,12) y pausa de «por mis hijos» 0,6 → 0,4 s (`herramientas/reparto_eleven.py`).
- Neo: Johnny `HMCmDsbKeaSZp5LMOYKR`. Promos, datos y empresa: Martin Osborne `D7dkYvH17OKLgp4SLulf`.
- El Nene (Jambo): voz clonada del dueño `xHfmrlMkHQXHx8NGLGLE` (10-12-2026). **19-12-2026: se mantiene su voz pero se entiende mejor** (más estabilidad y menos estilo en `AJUSTES_JAMBO`; velocidad ×1,05, tope 1,08). Rosa: Engracia `CAUZuxZlJAKTgeXNvW7T`; Felipe: Anselmo `9ZO1spxvhrxOOrY16KSJ`; Sindy: Candela `lK0ONLTrmcFYJ2Of0rej`; Concha: Granny `M9RTtrzRACmbUzsEMq8p`.
- Reparto ElevenLabs hasta el 4-1-2027; Gemini es la reserva; un capítulo nunca mezcla motores; sin saldo la pieza espera. edge-tts NO es respaldo. Prohibida la voz del dueño y sus clones, salvo la voz clonada del Nene que eligió él mismo el 10-12-2026.
- **Voz del Jambo/Pintas:** está en darbishf (cuenta de la clave del repo), con el resto del reparto, y copiada en ajreparcion con el id `zv9GnY3XtGDzE2hCSzyw` (verificado el 13-12-2026). Cambiarla es solo cambiar el `id` en `equipo/voz_gemini.json` (`eleven_principal.voces.jambo`); los IDs son por cuenta. Antes de producción: prueba de `control_audio.py`, acento de España/andaluz y tildes.
- **Padre de Rosa: Gaspar · Raspy Grumpy Spanish Man** `nMvZRihyU408YNgNXHuX` (biblioteca compartida; `pilotos_voces.py` la añade a la cuenta del flujo; Concha, mujer: Granny).
- **Decorados 3D (10-12-2026):** `salon3d`, `cocina3d`, `dormitorio3d`, `bano3d`, `pasillo3d` y `portal3d`, día y noche, con luz, texturas y atrezo (`render/estudio/scripts/decorados3d.mjs`); los vectoriales `salon2`/`cocina2`/`portal` quedan de reserva.
- **Decorados fotorrealistas (19-12-2026, orden del dueño: «se hacen una vez y se guardan para siempre»):** `salonreal`, `cocinareal`, `dormitorioreal` y `banoreal` (día y noche) hechos con vidIQ (créditos gratuitos) y el acabado común `herramientas/acabado_decorado.py`; guardados en JPG en `render/estudio/public/decorados3d/`. Faltan `pasilloreal_noche` y `portalreal` (con los créditos diarios gratuitos). Biblioteca y reglas: `equipo/decorados_biblioteca.md`. Los 3D de dibujo quedan de reserva.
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

Fuentes: `equipo/DIRECTIVA_VIGENTE.md` y órdenes del dueño registradas hasta el 19-12-2026.
