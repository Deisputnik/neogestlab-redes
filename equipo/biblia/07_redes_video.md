<!-- Categoría de la Biblia de Neogest Lab. Índice: BIBLIA_NEOGEST_LAB.md -->
## 7. Comunicación, redes y vídeo

Esta sección es un resumen. Para producir o publicar contenido manda siempre el texto completo de `equipo/DIRECTIVA_VIGENTE.md` del repo `Deisputnik/neogestlab-redes`.

### Cuentas (§5)
- Instagram @neogestlab · YouTube NeogestLab (@neogestlab, ID `UCEDMuvCre43IhS0sR6aNEew`) · Facebook página «Neogestlab» (ID `1437632859434095`) · TikTok @neogestlab (sin punto).
- **YouTube, perfil (25/12/2026):** el canal se llama «Neogest Lab | Apps e IA» y su banner es de vídeo: la bola del mundo girando, sola y en bucle de 12 s (`herramientas/banner_bola.py`). Un banner de vídeo no lleva letras ni logo: en ordenador YouTube enseña solo la franja de arriba con el nombre del canal encima a la izquierda, y en móvil el centro con la foto de perfil encima. Se elige en Studio entre los vídeos horizontales del canal (vale uno oculto). En televisores se sigue viendo el banner de imagen. Facebook solo admite foto de portada; Instagram y TikTok no tienen banner.
- «@neogest.lab» (con punto) es OTRA cuenta: nunca se publica ahí. LinkedIn y Google Business los crea el dueño (§8).
- Las lleva el equipo de agentes del repo `Deisputnik/neogestlab-redes`.
- Todo el sistema de redes vive en GitHub (Actions) y funciona con el PC del dueño apagado; los vídeos no se hacen a mano con Claude (orden del 29-11-2026).
- Las cuentas antiguas ya no existen: no se publica en ellas, no se mencionan ni se enlazan.

### Cadencia (§3, orden del 22-12-2026, hasta nueva orden)
- **CADA DÍA, sin falta (orden del dueño 22-12-2026 por la tarde, en todas las redes hasta que diga lo contrario):** 5 capítulos de El Jambo: **1 nuevo** en formato sketch (21:30) y **4 rehechos** de los que peor funcionaron (repartidos entre las 08:30 y las 23:30), más 1 «¿Sabías que?» (11:30) y 1 promo de app (13:40). Hora de Madrid. El guionista solo escribe hasta tener 3 capítulos nuevos en reserva. Los rehechos no gastan voces ni créditos.
- **Lo que no funciona se rehace y se republica, y cuenta como publicación nueva.**
- **«¿Sabías que?»**: historia curiosa y real que engancha, para variar la serie. Gancho «¿Sabías que…?» en menos de 3 s, 42-58 s (antes 45-70), Neo da el dato verificado (fuente anotada en `post.json`), Felipe y Sindy reaccionan, moraleja de bar. Cero invención. **Formato aprobado por el dueño el 10-12-2026.** Su generador (`guionista_gemini.py --formato sabias_que`, solo con datos verificados del banco `equipo/sabias_que_hechos.json`): si el hueco no tiene pieza aprobada, lo sigue ocupando el siguiente Jambo aprobado. El generador se lanza solo 1 vez al día, y solo si hay hechos libres en el banco (sin hechos no gasta API). Ficha del formato: `equipo/serie_jambo.md` §19.
- Mínimo 100 min entre piezas de un canal.
- **Rehechos (carril propio, `equipo/control/rehechos.json`):** pieza extra hecha con ffmpeg y Whisper local sobre el vídeo ya publicado (sin Gemini ni ElevenLabs, coste 0). Van primero los de cero o pocas vistas (≤ 50), luego los de peor retención (por debajo de la mediana del canal) y, cuando se acaban, segunda vuelta con la otra fórmula a los rehechos de hace ≥ 7 días. Fórmulas alternadas: **golpe_primero** (abre con el golpe del giro y sigue con el episodio íntegro) y **expres_directo** (gancho → golpe → remate en 15-25 s). Gana una fórmula con ≥ 4 piezas y +3 puntos (`equipo/rehechos/veredicto.md`). 5 al día, 09:30-23:30, separación 60 min; un reel normal y un rehecho por pasada; solo ceden en YouTube/Facebook para dejar cuota a los capítulos. Calidad ≥ 90. Detalle: DIRECTIVA §9 quater.
- **Coherencia del guion:** un solo conflicto de principio a fin, lo sembrado se cobra y el humor nace de la situación; Calidad rechaza con motivo «HILO» (`equipo/manual_humor.md` §9).
- Promos: 70 % presupuestos y facturas para autónomos y pymes, 30 % trucos de IA.
- LinkedIn y Google Business: sin dato.
- Menos API: Calidad evalúa 4 piezas por pasada como máximo; Comunidad, 10 comentarios.

### Historias: norma para todas las publicaciones (orden del dueño, 22-12-2026)
- **Toda publicación nueva sale también en la historia (story) de su red**, en todas las cuentas y proyectos.
- Instagram y Facebook: automático (`historia_de_publicacion` en `publicar_gh.py`; `historia_video` e `historia_foto` en `herramientas/facebook.py`). Máximo 60 s: si el vídeo dura más, la historia lleva los primeros 59 s. Un fallo de la historia no frena la publicación; queda en `resultado.json`.
- En páginas publicadas a mano: opción «Compartir siempre reels en historia».
- YouTube no tiene historias. TikTok: Zernio no documenta historias de TikTok; pendiente de vía automática.

### Reglas de contenido y marca (§0, §5)
- Solo funciones de `equipo/hechos_verificados.json`; nada de clientes, reseñas, cifras ni precios inventados. Demos con datos ficticios.
- La promo abre con lo que no hacen las demás (IA, cámara) y sigue ANTES/DESPUÉS.
- **Promos del hueco de 13:40 (órdenes del 21-12-2026):** rotación de formatos, uno al día, marcado en `post.json` → `formato_promo`: `personajes` (la presentan los personajes con sus voces), `mezcla_dibujo_real`, `formula_copiada` (gancho de las 3 mejores piezas), `clasica` (grupo de control), `realista_flow` (tomas realistas de Flow/Gemini unidas) y `mezcla_centro` (remezcla del material ya acumulado). Se quedan los que más retengan (`equipo/retencion_semana.md`). Detalle: DIRECTIVA §10.
- Pastillero al Día (antes MEDICATOR): «consulta la base de datos oficial de la AEMPS» (nunca «avalada»), sin consejos médicos ni «IA».
- Logo 2026: isotipo «N» de circuitos + «NEOGEST LAB»; Montserrat; «By Neogest Lab». PROHIBIDO el logo «NL» neón.
- Métrica: altas en prueba gratuita de Gestión Integral 7D. Enlaces con `src=<red>`.
- **SaniFacil:** se está rehaciendo; no se promociona ni se prometen sus funciones hasta actualizar `hechos_verificados.json`.

### Formatos (§3)
- **Episodio de El Jambo, 40-50 s (desde el 24/12/2026; antes 45-65):** formato sketch (ver abajo); silencios ≤ 0,6 s; promo de 3 s al final. Todo plano de la casa por fuera dura 0,7 s (nunca dos seguidos). Versión corta ≤ 25 s para TikTok y 1 de cada 5 en YouTube.
- **Promo de app, 25-45 s** (TikTok ≤ 20 s): silencios ≤ 1,5 s; cierre ≤ 3 s con logo 2026 y «By Neogest Lab»; «Enlace en el perfil», nunca la URL. (La firma en el cierre está en duda: ver «Cierres» y categoría 10.)
- **Reel de datos, corto:** cifra con fuente oficial verificada.
  - En cola: `819_te_afecta_mascotas` para el 26-12-2026 a las 13:40 (Real Decreto 986/2026, BOE-A-2026-23763; datos comprobados en el texto consolidado). Es la primera pieza de modo «datos».
- **Serie «Te afecta» (reels de datos, hueco de las 13:40):** un cambio legal o de plazos que afecta a negocios o familias. Dato comprobado en fuente oficial (BOE, AEAT, CNMC, MITECO, EUR-Lex), con la fuente escrita en pantalla. Segunda comprobación independiente antes de enseñarlo. Cada vídeo se enseña al dueño antes de encolarlo. Primero en cola: 819 (mascotas, 26-12). Estado (25-12): 819 sale el 26-12; 820 a 824, encolados del 27 al 31-12 a las 13:40 con el sí del dueño del 25-12.
- **Promos de apps: capturas reales** de la app publicada (entorno de pruebas, datos ficticios), nunca tarjetas dibujadas que la imiten.
- Todo: −14 LUFS, pico −1 dB.
- Instagram: 3-5 hashtags. YouTube: título ≤ 45 caracteres + « #Shorts». Facebook: enlace solo en el primer comentario. TikTok: etiqueta «Generado por IA».

### Plantillas de vídeo (24-12-2026)
- **Norma visual:** desde el commit `372a82b`, todas las plantillas (estudio de episodios, HyperFrames de promos y datos, recortes y modos antiguos en Python) siguen «oscuro pero propio»: fondo #071226, placas marino #13305A, turquesa #12B8C8, verde #8DC63F, Montserrat, placas planas, sin degradados ni brillos. Paleta común de los modos en Python: `herramientas/marca.py`. Primer episodio hecho en producción con ellas: 678 (25-12-2026), aprobado por Calidad con 92; en las primeras horas, 5 renders de episodios y 7 de piezas sin fallos.
- **Decorados 3D sin cartel:** los 12 ya no llevan «NEOGEST LAB» en la pared; la marca va solo en el logotipo de esquina y en el cierre.
- **Probar un cambio de plantillas sin publicar:** rama + petición de cambios (corren solas las pruebas y la guardia de marca) y render en borrador con `laboratorio_episodio.yml` y `laboratorio_render.yml`, sobre la rama y con `definitivo: false`. No gasta ElevenLabs, no toca la cola ni publica; el resultado queda en la versión «laboratorio». Se fusiona solo si los dos salen bien y se han visto los fotogramas.
- **Cambiar el vídeo de una pieza ya encolada:** antes, guardar en la versión «render» una copia del vídeo aprobado con otro nombre (el ciclo sobrescribe el archivo con el nombre de la pieza). Subir el mp4 nuevo con OTRO nombre, poner su dirección en `video_externo` de `post.json` y quitar `renderizado`, `asset` y `_video_externo_usado`. El ciclo lo descarga, lo masteriza y caduca la nota de Calidad, que vuelve a evaluar.
- **Control de audio ANTES de enseñar o subir un vídeo con voz:** `herramientas/control_audio.py` transcribe la locución y la compara con el guion. ElevenLabs a veces mete palabras o sílabas de más que no se ven en pantalla: una toma solo vale sin bloqueos y sin avisos de «voz distinta del guion». Si una frase tropieza en varias tomas seguidas, se propone al dueño otra redacción en vez de gastar más tomas.
- **Subir vídeos a la versión «render»:** las sesiones no pueden (ni con la herramienta de GitHub ni por la API); solo con el Chrome del ordenador del dueño. Cambiar el vídeo de una pieza encolada exige su ordenador encendido con Chrome abierto.
- **El ciclo con vídeos externos:** procesa dos por pasada. Al subir el vídeo masterizado caduca la nota anterior de Calidad, que vuelve a evaluar; si Calidad evalúa antes del máster, esa nota también caduca. Una pasada a mano no publica nada que no tenga ya la hora cumplida.

### Cierres (§3)
- **Tarjeta de cierre de los vídeos (norma del 22-12-2026, la que aplican el código y Calidad):** logo oficial y lema «Todo un mundo de apps, hecho para ti.», sin «By Neogest Lab» debajo y sin subtítulo encima (el lema se lee una sola vez). La firma «By Neogest Lab» va como marca pequeña abajo a la derecha durante el contenido, no en el cierre. Referencias: `herramientas/datos.py`, `herramientas/recortes_video.py` y `render/build.mjs`. Calidad rechazó el 824 por llevar la firma y el subtítulo en el cierre.
- Obligatorio: «Todo un mundo de apps, hecho para ti.» y enlace `https://neogestlab.com/?src=instagram|facebook|youtube|tiktok|linkedin|google`; sin «By Neogest Lab» debajo en el cierre de vídeo. (22-12-2026, orden del dueño: se retira "Pide tu prueba gratuita" de todos los sitios)
- Excepciones (Factura7D ya NO: usa el cierre de marca; «dos facturas al mes» retirado el 22-12-2026): Neogest Recepcionista 24h (antes Recepcionista 24h) (sin precio fijado: no se cita precio; sin nombrar al proveedor), Neogest Secretario (decidido el 7-12-2026), Neogest a Medida (antes AJ Sistema) y servicios a medida «Quiero conocerla» (neogestlab.com).
- Prohibido: «comenta X y te envío», «palabra clave → DM». Nunca escribir a quien no lo pidió (LSSI art. 21).

### Retirada de «Pide tu prueba gratuita» en lo publicado (aprobada el 22-12-2026, activa)
- **Textos:** YouTube 40 y Facebook 25 al día (descripciones y comentarios propios), sin quitar cupo a las publicaciones.
- **Vídeos:** se rehacen por orden de vistas dentro de los 4 rehechos diarios (primero estos); las promos de app, de una en una. El antiguo se borra solo con el sustituto publicado y comprobado en esa misma red; cada borrado queda en `equipo/retirada_frase/borrados.csv`.
- **Factura7D:** ya no dice «dos facturas al mes»; cierra con «Todo un mundo de apps, hecho para ti.».
- **Automatismo:** `herramientas/retirada_frase.py`, workflow `retirada_frase.yml` (11:20); apagar con `activo: false` en `equipo/control/retirada_frase.json`.

### Personajes de El Jambo
Fuente para el guionista: `equipo/guionista_claude/reparto.md` (fichas cortas); versión larga en `equipo/personajes/<nombre>.md`. Ficción de humor sin víctimas reales, colectivos ni sustancias. No se inventa pasado: lo que falta lo pone el dueño.
- **Tono:** sitcom de verdad, humor NEGRO, realista y crítico con moraleja (hipocresía, trámites, consumo, vecindad, dinero), contra la situación y el poder, nunca contra colectivos ni víctimas. El más listo de todos es el que menos lo parece: el Nene.
- **El Nene** (id interno `jambo`): parece el tonto del barrio y es el más listo; el giro o el remate deja ver que iba un paso por delante. «¡Qué pasa, loco!» al menos una vez; «Dame algo, por mis hijos» como mucho una. Dos modos (negocio / apuro); nunca le quita a quien no tiene, no sabe mentirle a Rosa, siempre devuelve algo y se pone colorado. Su único amor es Rosa; el padre se entromete. El padre de Rosa y él se llaman «nene». Concha es solo la vecina que le fio un café.
- **Rosa:** muy guapa, un poco pija, sin madurar, complejos inexistentes; su padre la tiene a su servicio. Le gusta el Nene y lo niega por complacer al padre; guarda sus regalos en el bolso; canta bajito y dibuja en servilletas.
- **Padre de Rosa:** ~60 años, caprichoso, dos caras, «Eso es del corasón» (seseo solo suyo). Compra en «Papazon» cosas que abandona a los 2 días y hace cursos que no aplica. Rival de negocios del Nene, le pone precio a todo, aparta a Rosa con frases-escudo («Rosa, el bolso»), dichos de dinero con seseo.
- **Felipe Lotas:** barba, bermudas, despeinado, muy buena persona. Sentencia («Lo vi en Tok Tok») y dice que sí a lo contrario; desastre con la tecnología; saca de la basura cosas que sirven al desenlace. Su novia nunca sale: se cita su grito y él responde «Te pido disculpas».
- **Sindy Entes:** dice lo que nadie se atreve; su verdad desencadena el lío. Bolsa de pipas, «llega tarde» como gag, ternura con Neo, un secreto pequeño que nunca dice.
- **Concha Quetón** (mujer): siempre tiene frío, habla con Ramón (bolsa de agua caliente, reacciona sin hablar), «la semana que viene» con plazo que crece.
- **Neo:** IA culta, seca y literal. Dice la moraleja crítica con un dato frío; batería al 14 % como gag.
- **El Inspector:** vecino administrador/portero; calvo, gafas, bigote y corbata; voz ElevenLabs «Toribio». Ideal en noticias de normas, multas, trámites y alquileres.
- **La cabra:** cruza el fondo sola; nunca se escribe ni se nombra.
- **Invitados (alta 25/12/2026, `herramientas/invitados.py`):** apoyos puntuales, uno cada 3 capítulos como mucho: el Ojo Pollo desde el 221 (una frase al final), el Anfeta desde el 230, el Ruskis (chándal y riñonera) desde el 239 y el niño del bloque, mudo, desde el 242. Voz propia de Gemini (claves 2/3); si falla, su frase la dice otro y el capítulo sale igual.
- **Aún sin voz en la serie (solo se cita):** la madre de Felipe (por teléfono).
- **Trama de fondo: el Nene, Rosa y su padre (orden del dueño 23-12-2026).** Se gustan los dos, ninguno lo dice y el padre se entromete siempre: critica al Nene delante de Rosa para que no se vaya con él, porque su miedo es quedarse solo (¿quién se va a ocupar de él?). Medida: sutil y poco a poco, pero que se note. Obligatoria desde el capítulo 220: uno de cada tres capítulos va de eso (hablan solo los tres, más Neo) y en los demás hay un guiño. El Nene se va arreglando por ella y a la larga deja de ser un pintas: cinco etapas de aspecto, en los capítulos 221, 233, 248, 268 y 293 (25/12/2026). Desde el 221 habla con más educación, sobre todo con Rosa (se le escapa el barrio de vez en cuando), y siempre que coinciden los tres el padre se mete en medio. **Final: acaban juntos, poco a poco.** Antes Rosa tiene que madurar (desde el 285) y escapar de su padre enfrentándose a él (desde el 340); el capítulo del final lo decide el dueño. Más adelante grabará una voz normal para el Nene, que se irá convirtiendo en un chico atractivo; hasta entonces no se cambia su voz (la cambiará él por una suya en ElevenLabs). Reglas y ritmo: `herramientas/trama_nene.py` y `equipo/guionista_claude/trama_rosa.json`; el validador rechaza el guion que no la lleve.
- **Protagonista rotatorio** (`herramientas/protagonista.py`): Nene, Felipe, Sindy y Concha 2 de cada 10; Rosa y el padre 1 de cada 10; nunca el mismo dos seguidos.

### Formato sketch de El Jambo (aprobado el 19-12-2026, «La bombilla fundida»)
Ejemplo: `equipo/guionista_claude/ejemplo_v11.json`; validador `herramientas/sketch_v11.py`; encargo en `herramientas/guionista_claude.py`. Calidad no aplica la biblia v7 a los sketches.
- **Noticia real** de los últimos 45 días como chispa (vivienda, comida, sueldos, trámites, consumo, leyes, tecnología; de cualquier país), con rótulo del titular desde el segundo 0. Prohibidos los sucesos con víctimas y nombrar personas, partidos o empresas reales.
- **UN juego** absurdo entre 2-3 personajes que escala tres veces, con giro (revelación o inversión) en el último tercio; Neo solo habla en la moraleja. Título «CUANDO…».
- **Final en tres golpes:** remate (≤ 16 palabras, idealmente una inversión) → moraleja de Neo con la cifra real → «¿Sabías que…?» absurdo pero cierto del Nene, en susurro y sin coletilla.
- 65-90 palabras de voz (24/12/2026: lo que dura menos de 45 s es lo que más se ve en YouTube, Facebook y TikTok); 1-2 cambios de estancia a mitad, con el plano de la casa (nunca al principio).
- Todos hablan de calle, con tacos (Neo es el único fino); cuando discuten, gritan; en el fondo todos se quieren y acaba bien; trama Nene-Rosa con el padre en medio en todos los capítulos (ver Personajes); «¡Cómeme los huevos!» solo de Rosa al Nene, muy de vez en cuando.
- **Guionista:** hasta el 1-1-2027 escribe la tarea programada «Guionista de Claude» (Sonnet, 08:37 y 14:37 de Madrid): 3 guiones por la mañana y 2 por la tarde. Desde el 1-1-2027 lo releva solo `guionista_claude_api.yml`, con la API de Anthropic, a las mismas horas; Calidad vuelve también a esa API, con Gemini de respaldo. El guionista de Gemini está en pausa para los capítulos (`equipo/control/GUIONISTA_GEMINI_PAUSADO`).
- **Crítico** (`equipo/guionista_claude/critico.md`): 6 criterios de 20 puntos; PASA con ≥ 90/120, ninguno por debajo de 13, SE ENTIENDE ≥ 15 y REMATE ≥ 15; máximo 2 vueltas.
- La nota de Calidad no predice la retención ni las vistas (medido en 44 episodios): los umbrales se ajustan con datos.

### Rehechos anti-duplicado (orden del dueño, 19-12-2026)
- Todo rehecho sale con una **variante anti-duplicado** para que las redes no lo detecten como el mismo vídeo: zoom 3,5-6,4 % con recorte desplazado, color distinto, ritmo 2-4 % más rápido y sin metadatos (`herramientas/rehechos.py` → `variar_video`), además de título distinto.

### YouTube: lectura de Studio y ajustes (19-12-2026)
Fuente: YouTube Studio (capturas del dueño, 28 días hasta el 17-12-2026) y `claude/redes/youtube-studio-metricas-2026-12-19.md` del proyecto «Neogest Lab Corporativo».
- Audiencia mensual 21,7 mil, en subida fuerte desde mediados de diciembre; +55 suscriptores en 28 días (Studio marca +358 %). El 98,0 % son usuarios nuevos, el 2,0 % ocasionales y menos del 0,1 % habituales; los suscriptores aportan el 0,3 % del tiempo de visualización.
- Quién ve: México 29,2 %, Argentina 11,8 %, Colombia 6,6 % (España no entra entre los tres primeros). 25-34 años 39,4 %, 35-44 25,7 %, 18-24 12,1 %, 13-17 4,5 %. Mujeres 59,7 %. Móvil 59,0 %, televisión 30,7 % (covisionado 1,48), tableta 8,4 %. El 98,9 % de las visualizaciones es sin subtítulos.
- Qué funciona: 4 de los 5 más vistos entre usuarios nuevos empiezan por «Cuando…» (el primero, 3,2 mil). Los canales que más ve esta audiencia son de humor de sketches: Ale&Key (1,2 mil suscriptores) y Jurado Popular (55).
- Ajustes aplicados (reversibles; se miden hasta el 02-01-2027), en `DIRECTIVA_VIGENTE.md`: (1) YouTube no recibe promos de apps que dependen de España (Factura7D/Verifactu, Gestoría7D, Patinete al Día, SaniFacil, Copiloto Pro GPS (antes GPS Andaluz / GPS Libre; 24-12-2026), Pastillero al Día; se marcan con `youtube.omitir: true`); ese hueco lo ocupa el siguiente Jambo o «¿Sabías que?» aprobado; Gestión Integral 7D, Secretario y Neogest Oficios (antes Neogest Taller) sí; (2) títulos «Cuando…» con situación universal, ≤ 45 caracteres + « #Shorts» y la palabra clave en los primeros 16; (3) descripción con «Suscríbete y mañana, el siguiente episodio.» y el avance del siguiente; (4) subtítulos en zona segura y humor apto para ver en familia.
- No se hace por falta de evidencia: pista de subtítulos aparte ni mover horarios (el 97 % del tráfico es del feed de Shorts; sin muestra para decidir).
- Medición: `retencion.py` lee la YouTube Analytics API (desde el 21-12-2026) → `equipo/retencion_semana.md` y `datos/retencion.json`; `datos/youtube_studio/` queda de respaldo.

### Voces y música (§6, §10)
- **Neo:** Johnny `HMCmDsbKeaSZp5LMOYKR`. Promos, datos y empresa: Martin Osborne `D7dkYvH17OKLgp4SLulf` (en las promos de 13:40 también las voces de la rotación de formatos).
- **El Nene:** voz clonada del dueño `xHfmrlMkHQXHx8NGLGLE`, elegida por él; velocidad ×1,05 (tope 1,08), pausa de 0,4 s antes de «por mis hijos» y ajustes estables para que se entienda (`herramientas/reparto_eleven.py`). Rosa: Engracia `CAUZuxZlJAKTgeXNvW7T`; Felipe: Anselmo `9ZO1spxvhrxOOrY16KSJ`; Sindy: Candela `lK0ONLTrmcFYJ2Of0rej`; Concha: Granny `M9RTtrzRACmbUzsEMq8p` (×1,12).
- Reparto ElevenLabs hasta el 4-1-2027; Gemini es la reserva; un capítulo nunca mezcla motores; sin saldo la pieza espera. edge-tts NO es respaldo. Prohibida la voz del dueño y sus clones, salvo la voz clonada del Nene que eligió él mismo.
- **Voz del Nene:** está en darbishf, con el resto del reparto, y copiada en ajreparcion con el id `zv9GnY3XtGDzE2hCSzyw`. Cambiarla es cambiar el `id` en `equipo/voz_gemini.json` (`eleven_principal.voces.jambo`); los IDs son por cuenta. Antes de producción: prueba de `control_audio.py`, acento de España/andaluz y tildes.
- **Padre de Rosa: Gaspar · Raspy Grumpy Spanish Man** `nMvZRihyU408YNgNXHuX` (biblioteca compartida; `pilotos_voces.py` la añade a la cuenta del flujo; Concha, mujer: Granny).
- **Decorados 3D (10-12-2026):** `salon3d`, `cocina3d`, `dormitorio3d`, `bano3d`, `pasillo3d` y `portal3d`, día y noche, con luz, texturas y atrezo (`render/estudio/scripts/decorados3d.mjs`); los vectoriales `salon2`/`cocina2`/`portal` quedan de reserva.
- **Decorados fotorrealistas (19-12-2026, orden del dueño: «se hacen una vez y se guardan para siempre»):** `salonreal`, `cocinareal`, `dormitorioreal` y `banoreal` (día y noche) hechos con vidIQ (créditos gratuitos) y el acabado común `herramientas/acabado_decorado.py`; guardados en JPG en `render/estudio/public/decorados3d/`. Faltan `pasilloreal_noche` y `portalreal` (con los créditos diarios gratuitos). Biblioteca y reglas: `equipo/decorados_biblioteca.md`. Los 3D de dibujo quedan de reserva.
- **«Neogest Lab» se pronuncia «Neojést Lab»** (corrección de código en `reparto_eleven.pronunciar_marca`, `gen_episodios.py` y `gen_promos.py`; los subtítulos no cambian). El control de audio rechaza «Neo Guest Lab».
- **Tildes y acentos:** español de España con todas las tildes y los signos ¿?¡! de apertura y cierre; el acento andaluz lo pone la voz, nunca el texto (no se escribe ceceo ni «illo»/«pa» nuevos).
- Voz: «Ajota» por AJ, «Éxcel»; cifras en letra, sin inglés ni «IA».
- Música: Kevin MacLeod («Música: "<título>" de Kevin MacLeod (incompetech.com), licencia CC BY 4.0») o Pixabay. Prohibidas `comedia:2` y `comedia:4`.

### ElevenLabs y gasto (§0.4, §6)
- Única herramienta de pago de las redes. Nunca saldo extra ni pago por uso.
- **Dos cuentas de ElevenLabs:** darbishf (`ELEVENLABS_API_KEY`, 40.000 créditos, reinicia el 8-1-2027) y ajreparcion (`ELEVENLABS_API_KEY_2`, plan Creator, 121.002, reinicia el 13-1-2027). Se gasta primero lo que caduca; el saldo lo da la API. La clave 2 responde 401 desde la noche del 20-12 (sección 10).
- **El conector de ElevenLabs de las sesiones de Claude está en ajreparcion:** no vale para saber el saldo de la cuenta darbishf, y los `voice_id` son por cuenta. `herramientas/elegir_eleven.py` elige la cuenta que ve todas las voces y tiene más saldo; toda voz del reparto debe existir en ambas.
- Prioridad: Neo, luego promos y datos, luego respaldos. Ningún audio se genera dos veces.
- Banco de voz (9-12-2026): el sobrante que se perdería se guarda como locuciones de futuras promos (`equipo/banco_voz/`), solo en los últimos 3 días del ciclo y tras reservar la parrilla y 3.000 caracteres.
- Sin publicidad de pago salvo orden del dueño.

### Calidad y atascos (§4, §8, §9)
- Solo se publica con `calidad.json` aprobado y nota ≥ 90 (si suena a IA, máximo 89); el visto bueno expreso del dueño manda.
- La revisión de Calidad se hace nada más crear cada vídeo, y todo lo programado se publica a su hora (orden del 15-11-2026).
- **Copyright (orden del 9-12-2026):** antes de publicar nada se comprueba la licencia de la música y del resto del material. Alguien revisa YouTube Studio cada día: las reclamaciones de audio de Content ID bloquean vídeos y ponen en riesgo la cuenta. `youtube_guardia.yml` vigila 3 veces al día; Suno gratis no vale.

- **API de Anthropic sin acceso (desde el 14-12-2026, hasta el 1-1-2027):** Calidad, Rescate de guion, Creador y Comunidad usan Gemini; no se reintenta contra Anthropic.
- **Rescate de guion.** Toda pieza del Jambo rechazada por GUION o AUDIO (gancho que anuncia el chiste, remate débil, muletillas, voz que no coincide) la reescribe `rescate_guion_api.yml` (el reloj lo lanza 5 veces al día; sin candidatas no gasta API) con `herramientas/rescate_guion.py` (aplica a `guion.json` y `eps.json`, valida y reinicia el render) y el rol `equipo/roles/rescate_guion.md`. El Creador solo toca el texto del post y el Guionista solo genera episodios nuevos. Tope: 3 piezas por pasada y 3 rescates por pieza. `atascos.py` las asigna al rol «Rescate de guion».
- **Duración de las escenas de promo (`render/build.mjs`):** cada escena dura lo que su voz real + 0,3 s; `hold: true` conserva la duración del spec. Así no hay silencios mayores de 1,5 s.
- El validador de rescate valida el guion sin las escenas `pregunta` y sin los avisos «capítulo usado» / «pregunta repetida» / «coletilla reciente» que la pieza se provoca a sí misma.

### Apps: prioridad
Orden vigente (estrategia del 6-12-2026): Gestión Integral 7D (vender) + Factura7D (gancho Verifactu) + Gestoría7D → Patinete al Día (hasta el 22-1-2027) → Copiloto Pro GPS → Pastillero al Día y Casa al Día (antes GH PLUS) → Neogest a Medida y webs a medida → Neogest Bandeja (antes Bandeja Autónoma), Secretario y Neogest Oficios (Oficios solo con demo y ficha, sin precio) → resto. La directiva no fija otro orden.

### Qué se le pide al dueño
Sin avisos (§8). Solo una línea en `equipo/pendiente_usuario.md` si falta algo que solo él puede dar: claves, `PAGE_TOKEN` de Meta, credenciales de YouTube, decisiones, crear LinkedIn y Google Business.

### Pendiente de decidir
Medios de pago concretos; enlace nuevo de SaniFacil.

- **MÚSICA (21/12/2026, orden del dueño «quita la música de todos»):** solo Kevin MacLeod con crédito CC BY en el post; prohibida toda la biblioteca Pixabay del estudio (Content ID). Los rehechos quitan la música original con Demucs. Detalle en DIRECTIVA_VIGENTE.md.
Fuentes: `equipo/DIRECTIVA_VIGENTE.md` y órdenes del dueño registradas hasta el 21-12-2026.
