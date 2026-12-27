# Estándar de calidad de @neogestlab

Lo mantiene el agente de CALIDAD (lo revisa cada lunes estudiando reels virales de IA y trucos). Creador lee esto antes de producir. Ningún reel se publica si no pasa este estándar.

## LO QUE MANDA HOY (27/12/2026; si algo de abajo dice otra cosa, está DEROGADO)
- **Formato HISTORIA** (guiones con `_historia`, capítulos nuevos de El Jambo): una sola historia, 2-3 personajes, 9-11 escenas, 65-78 palabras, remate que da la vuelta a la primera frase. No se exige noticia, cifra, moraleja, remate de Neo, «¿Sabías que…?», casa por fuera, estancias, invitados, trama, guiño de Rosa o de país, reparto completo, coletillas, nombre y apellido ni recuerdo. No aplican V1-V7, V10 ni las estructuras de v11.
- Primer segundo: habla al espectador de tú, sin saludo ni rótulos sobre la cara (`equipo/roles/calidad.md`).
- **Todo vídeo nuevo dura menos de 45 s** (un capítulo de 30-44 s es correcto).
- Cierre: «Todo un mundo de apps, hecho para ti.».

## DIRECTRICES DEL 19/12/2026 (orden del dueño; mandan sobre lo de abajo)
- Tono: sitcom de verdad, humor NEGRO, realista y crítico con moraleja; contra la situación y el poder, nunca contra colectivos ni víctimas. Humor blanco o suave baja nota.
- El Jambo se llama «el Nene» (también «el Pintas» en piezas antiguas: no es fallo en vídeos ya hechos). Es el más listo aunque no lo parezca. «¡Qué pasa, loco!» ≥2 y «Dame algo, por mis hijos» son suyos y no bajan nota.
- [DEROGADO 27/12 en formato HISTORIA] Roles (fichas: equipo/guionista_claude/reparto.md): padre de Rosa y el Nene se llaman «nene»; padre con «Papazon» y caprichos; Felipe con novia citada y «Te pido disculpas»; Sindy con pipas; Concha con Ramón; Neo remata con moraleja crítica y dato frío. Los personajes nuevos (Ruskis, Anfeta, Ojo Pollo, vecino inspector, niño, madre de Felipe) solo se citan: si hablan o salen, rechazo.
- Viralidad: la primera frase es la más fuerte y el protagonista sale en primer plano; el remate invita a comentar; una frase corta repetible.
- Rehechos: llevan una variante visual (zoom, color, ritmo un 2-4 % más rápido); es intencionada y NO baja nota técnica.
- [DEROGADO 27/12 en formato HISTORIA] **Formato SKETCH v11** (episodios cuyo guion trae "juego"; orden del dueño 19/12/2026): un solo juego absurdo que escala tres veces entre 2-3 personajes. Desde 19/12 (aprobado): plano de casa a mitad, tacos (Neo no), gritos en discusiones, final golpe → moraleja de Neo → «¿Sabías que…?» del Nene (correcto). NO es fallo que no salgan todos, que no haya guiño de país, hilo del capítulo anterior ni coletillas de cada personaje (el bloque V10 de «salen todos» no se aplica). SÍ es fallo grave: que no se entienda a la primera qué pasa, que una réplica no conteste a la anterior, que haya dos historias o que el giro no salga del juego.
- Calidad mínima para publicar: 90. Ninguna pieza se aprueba solo por cumplir casillas: tiene que hacer gracia y enganchar.

Versión 12 (04/12/2026, bloque V8 «Risa y enganche» de El Jambo: ver la sección siguiente). Versión 10 (19/11/2026, bloqueo del logo antiguo y pie con el isotipo 2026). Versión 9 (15/11/2026, «parece hecho por humanos», ver sección v9). Versión 8 (10/11/2026, retención y envíos; ver sección v8). Versión 6 (7/11/2026, serie de apps). Versión 5 (6/11/2026 20:35, Estratega, por la NUEVA ESTRATEGIA del usuario: IA fácil en dibujos animados doodle). Sustituye a la v4 (misterios reales con fotos y vídeo real). Base: algoritmo de Instagram 2026 (compartidos por mensaje, guardados y retención pesan más que los likes; contenido original) e informe Buzzfy «AI & tech» de 6/11 (en cuentas pequeñas funcionan los ganchos de pregunta, número o mini historia / antes-después en los primeros 2 s).

## V10 (14/12/2026): PROTAGONISTA, REPARTO COMPLETO Y CONTINUIDAD en «El Jambo que sabe» (solo guiones con `_guion_v10: true`; se SUMA a V8 y no cambia la nota mínima de 90)
> **DEROGADO 27/12** para guiones con `_historia` (solo vale para piezas anteriores).
Orden del dueño (14/12/2026): «los guiones siguen sin entenderse, cada personaje va a lo suyo, no hay nexo entre ellos; cada episodio debe centrarse en un personaje y el resto aportan, deben salir todos, rotar los protagonistas, enganchar, tener continuidad entre episodios, situaciones reales de humor». Qué se comprueba en el GUION (Autocrítica) y en el VÍDEO (Calidad), además de lo mecánico que ya valida `herramientas/protagonista.py`:
- P1. **Un lío con dueño**: el episodio trata del problema del protagonista (`protagonista`, `lio_del_protagonista`); un espectador que no conoce la serie lo resume en una frase y sabe de quién es el problema.
- P2. **Se contestan**: cada réplica responde, contradice o empeora la anterior y nombra a quien se dirige. Una ocurrencia suelta (aunque tenga gracia) que podría estar en otro capítulo, o una frase que un niño de doce años no entiende a la primera, cuenta como réplica rota.
- P3. **Aportan, no compiten**: todos hablan y cada uno pone una pieza distinta del mismo lío desde su carácter (`aporta`); las coletillas y el humor negro van DENTRO de esa respuesta.
- P4. **Situación real y continuidad**: el lío es algo que cualquiera ha vivido y el capítulo retoma un hilo del anterior que se oye en las primeras réplicas (`continuidad`); el `avance_siguiente` deja colgado al protagonista del siguiente.
- P5. **El padre**: nunca dice «mi corasón»; ante el problema de OTRO dice «eso es del corasón». Es caprichoso (compra cosas que no usa o usa tres días).
**Tope:** si hay tres o más réplicas rotas (P2) o no se entiende de quién es el lío (P1), la nota máxima es 89 aunque cumpla todo lo demás.

## V8 (04/12/2026): RISA Y ENGANCHE en «El Jambo que sabe» (manda sobre todo lo de abajo en CÓMO se puntúa un episodio; la nota mínima sigue en 90)
Orden del dueño (04/12/2026): «no me parecen graciosos ni con enganche». Calidad aprobó con un 94 un episodio sin un solo chiste (Felipe: «¡Rosa, ha tocado el décimo de lotería!» · Rosa: «¡Manda huevos! Yo mando, tú lo piensas. ¡Enséñame el papel!» · el Pintas: «Illo, dame algo, por mis hijos.» · Neo: «Procedo con calma. La captura bancaria demuestra que el Pintas no pagó el décimo.» · «Firmar las participaciones evita perder los premios compartidos.») porque este estándar puntuaba una lista de casillas (campos, coletillas, formato). Desde hoy un episodio se aprueba porque **hace gracia y engancha en el segundo cero**. Criterio completo: `equipo/manual_humor.md` (fórmula §2, prueba de la risa §4). No confundir con la sección «v8 (10/11/2026)» de retención, que sigue más abajo.
Qué se comprueba (Autocrítica en el GUION, antes de gastar voz y render; Calidad en el VÍDEO terminado):
- R1. **Gancho en el segundo cero**: la primera frase (4-7 palabras, en mitad del lío, con dinero, culpa o plazo) plantea una pregunta que solo se contesta al final. Una queja suelta, un saludo o anunciar lo que pasa («¡Ha tocado el décimo!») no es gancho.
- R2. **Risas**: al menos DOS frases que de verdad hacen gracia a quien no conoce la serie, cada una con un mecanismo reconocible (manual §2.3: lógica absurda defendida en serio, desvergüenza con nombre de estrategia, verdad que nadie quería oír, el que saca tajada, literalidad y cifra exacta, regla de tres, comparación imposible, eufemismo traducido, recuperación). Una frase enfadada, un taco o una coletilla suelta no cuentan. En el guion, Autocrítica exige además cuatro golpes con mecanismo.
- R3. **Sin relleno**: ninguna réplica es solo una coletilla ni solo «¡Que lo resuelva el Neo!». Las coletillas ya no son una por personaje (biblia §5 v8): la única obligatoria es «Dame algo, por mis hijos» en voz del Pintas; además, como mucho dos más y solo si son el chiste. Nadie rechaza ni baja nota por «falta la coletilla de X».
- R7. **Casillas que ya no bloquean (04/12/2026):** que una réplica recuerde un episodio anterior y que se diga el nombre y apellido de un personaje se valoran si están, pero no se exigen, no son motivo de rechazo y no bajan de 90 a ningún episodio (quitaban sitio al chiste). Esto manda sobre «recuerdo de un episodio anterior» y «alguien recuerda un episodio anterior» del formato v11 de más abajo.
- R4. **Remate de Neo**: dato que deja a alguien en evidencia, con el golpe al final. Si solo informa o aconseja, falla.
- R5. **Enseñanza**: refrán de bar con mala leche, de 6 a 9 palabras. «Consultar/Guardar/Firmar X evita/asegura Y» es folleto y falla.
- R6. **Un solo juego cómico**: cada golpe sube el mismo juego; no se abren temas nuevos.
**Peso en la nota (episodios de El Jambo; sustituye en ellos a los repartos de puntos de más abajo):** risa (R2, R3) 30 · gancho en el segundo cero (R1) 20 · juego único, giro y remate (R4, R6) 15 · enseñanza y ganas de mandarlo (R5) 10 · técnica, formato, marca y pie del post 25. Los bloqueos técnicos, de marca y las líneas rojas siguen bloqueando igual.
**Tope:** sin dos risas claras (R2) o sin gancho en el segundo cero (R1), el episodio no llega a 90 (nota máxima 89) aunque cumpla todas las casillas. Lo aplica también el código (`herramientas/calidad_api.py`, `politica_risa`).
**Ámbito de V8 (para no parar la cola):** el tope de 89 solo se aplica a guiones generados desde el 2026-12-04T14:00Z (`generado`/`_generado`, mismo mecanismo que el corte v7; `calidad_api.es_v8`). En los guiones anteriores, cuya voz ya está grabada, V8 solo baja nota: como mucho 5 puntos, nunca por debajo de 90 por sí solo y nunca como único motivo de rechazo. En Autocrítica (guion sin voz ni render gastados) la prueba de la risa se aplica a todo borrador que aún no tenga autocrítica.
**Salida:** el `calidad.json` de cada episodio lleva `risas_detectadas` (lista de `{"frase", "mecanismo"}`; vacía si no hay ninguna) y `gancho_segundo_cero` (`{"cumple": true/false, "por_que": "..."}`). Cada pieza llega a Calidad con una línea «RISA Y ENGANCHE…» que dice si V8 bloquea o solo baja nota.

## v11 (22/11/2026): FORMATO VIGENTE DE EL JAMBO (manda sobre cualquier duración, gancho o ritmo anteriores en piezas de la serie; la nota mínima sigue en 90)
> **DEROGADO 27/12** para guiones con `_historia` (solo vale para piezas anteriores).
Para episodios de El Jambo que sabe (biblia v5.3, DIRECTIVA §5) NO se aplican: «20 s / 25 s / 30 s / 35 s» (órdenes del 13/11 y 15/11, derogadas), «B5 gancho ≤ 3 s» sobre la foto de la casa, ni la estructura de 5 tiempos de oficina. Se aplica:
- Duración 38-70 s (objetivo 40-50 desde el 24/12/2026), 1080x1920, −14 LUFS, pico ≤ −1 dB, silencios ≤ 0,6 s dentro de la voz.
- Apertura en frío (orden del dueño 27/11 noche; vale para lo producido desde el 28/11): el primer fotograma es la escena del lío con el título grande de la situación (≤ 10 palabras) y la frase más fuerte se oye en los 2 primeros segundos; la casa por fuera, con el título del capítulo, va después del primer golpe (desde el 04/12/2026; antes iba justo tras el gancho y también vale); el vídeo termina con el remate de Neo y la promo de 3 s, sin plano de casa al cierre. Abrir con la casa o con un texto que no sea la situación es motivo de rechazo.
- Escalada en 3 golpes, giro de Neo, enseñanza final de 6-9 palabras (campo interno `moraleja`; la palabra «moraleja» no se dice ni se escribe nunca, ni en el vídeo ni en el texto del post), recuerdo de un episodio anterior. **Sin créditos de reparto desde el 27/11** (orden final del dueño 27/11 noche: «quita el final donde salen los nombres de los personajes, para hacer el efecto bucle»): que no haya créditos NO es un defecto; los nombres y apellidos se dicen en el diálogo.
- **Retención v12 (orden del dueño 23/11 22:11: «ganchos potentes, giros inesperados, máxima retención y conclusión satisfactoria; que detenga el scroll»):** (1) el gancho arranca en mitad del lío, con algo en juego que se entiende en el primer segundo (nunca saludo ni explicación); (2) abre una pregunta concreta que solo se responde en el remate; (3) cada golpe da un dato nuevo o sube la apuesta, sin dos réplicas seguidas del mismo personaje; (4) hay UN giro inesperado a mitad (campo `giro` del guion), sembrado antes y distinto del remate de Neo; (5) el remate responde a la pregunta del gancho con algo concreto y recoge una palabra u objeto suyo; (6) el cierre empalma con el gancho. Un episodio sin giro a mitad o cuyo final no responde al gancho no pasa de 89. La escalada vigente es de 5 a 8 golpes (formato v11), no de 3.
- **Guion que se entiende (orden del dueño 27/11: «el guionista que adapte chistes modernos, no se entiende mucho el sentido de los guiones, tienen que mejorar»):** se comprueba en el GUION, antes del render (autocrítica): una sola idea, quién quiere qué claro en el gancho, golpes encadenados, remate que se pilla a la primera y un chiste o situación de humor actual reconocible (`chiste_base`, `resumen`). En episodios cuyo guion ya trae `resumen`, Calidad puntúa a la baja el que no se entienda; no bloquea por esto las piezas renderizadas antes del 27/11.
- **Formato del orden final del dueño 27/11 noche (vale para episodios producidos desde el 28/11; no bloquea lo renderizado antes):** (1) el episodio pasa por 2 o 3 estancias con grupos y conversaciones distintos, y entre estancias hay un plano corto de la casa por fuera con encuadres distintos: es A PROPÓSITO (comedia americana), no un plano repetido ni un silencio; (2) Rosa, Felipe, Sindy, Jambo y Neo aportan algo cada uno y alguien recuerda un episodio anterior; (3) la palabra «moraleja» no se dice ni se escribe: la enseñanza va en una frase natural; (4) la marca Neogest Lab puede verse discreta en el decorado o en una prenda y nombrarse UNA vez como mucho en 1 de cada 3 episodios, sin sonar a anuncio; (5) temas de casa y vida cotidiana, humor negro frío dentro de las líneas rojas.
- **Promo de empresa (orden del dueño 23/11 22:44):** tras el remate de Neo van 3 s de tarjeta de marca, que son el último plano (DEROGADO 27/11/2026: ya no hay plano de casa al cierre ni bucle, biblia §6) (logo 2026, «Apps con IA para tu negocio», «Todo un mundo de apps, hecho para ti.» (22-12-2026, orden del dueño: se retira "Pide tu prueba gratuita" de todos los sitios)). No es un defecto: es el cierre vigente. La música del episodio se oye bajo las voces (orden 22:42); que se oiga no es un fallo de mezcla mientras la voz se entienda.
- **Voces (orden del dueño 23/11 22:57, en vigor desde ese día):** El Jambo lleva una voz por personaje: o las voces diseñadas de Gemini (`"motor_voz": "voz_disenada"`) o, desde el 04/12/2026 (orden del dueño: «pasamos todo a Eleven durante un mes», hasta el 04/01/2027), el reparto entero de ElevenLabs (`"motor_voz": "voz_eleven"`, voces de `equipo/voz_gemini.json` → `eleven_principal`; Neo siempre Johnny). Las dos son válidas y un capítulo va entero con una sola; no se rechaza por llevar voces distintas de las de Gemini. El Pintas con ElevenLabs lleva ceceo y alargue en el audio, igual que con Gemini. Jambo Reseco habla muy lento y arrastrado a propósito y va muy desaliñado: no es un defecto de voz ni de dibujo. Un episodio con `"motor_voz": "edge"` solo vale si `_voz_nota` explica que el workflow de voces falló o no quedaba cuota.
- Registro (orden del dueño 22/11): todos los personajes con vocabulario vulgar/choni de barrio y tacos comunes sin perder el mensaje; Neo es el ÚNICO culto y habla con respeto; los demás MUY mal hablados y muy vulgares (no un taco suelto), Felipe Lotas como cuñado enterado y Jambo Reseco como gorrón caradura (orden del dueño 22/11 noche); humor negro real (frialdad, no sarcasmo blanco); Jambo Reseco presente cuando toque. Faltar a esto resta nota; no es bloqueo salvo que el episodio no tenga humor negro ni giro.
- La jerga que Whisper no entiende («illo», «pa», tacos) no es error de voz.
Duración de promos de app: 25-45 s; trucos: 20-35 s (sin cambios).

## v9 (15/11/2026 00:55): «PARECE HECHO POR HUMANOS» (NUEVA ERA NEOGEST LAB, orden del dueño 15/11 00:39; se SUMA a v8 y a las series, no baja ningún criterio; nota mínima de publicación sigue en 90)
Bloqueos H (si falla uno, nota máxima 89 = no sale):
H1. **Guion sin conflicto o de folleto**: no hay una situación con tensión (problema, error, discusión, giro) o suena a anuncio. Lenguaje natural de la calle de España; prohibidos «descubre», «revoluciona», «potencia», «sumérgete», «solución integral», «de la mano de», «en el mundo actual» y cualquier frase que no diría una persona a un amigo.
H2. **Muletillas de IA**: «¡Increíble!», «Sin duda», «Es importante destacar», estructuras de tres adjetivos, cierres moralizantes, voz plana de locutor.
H3. **Ritmo**: cambio de plano o de frase cada 1,5-2 s (más de 2,5 s sin cambio = fallo).
H4. **Sin imagen real en algún momento**: en todo momento hay un clip real (Flow/Gemini de la Biblioteca) o una toma real de la app; nada de pantallas vacías, fondos planos con solo texto ni plantillas genéricas.
H5. **Voz con errores**: faster-whisper no coincide con el guion, palabras mal pronunciadas, cortes o silencios de más de 0,6 s.
H6. **Una idea por pieza**: más de un conflicto o una afirmación de app que no esté en los hechos verificados de su ficha.
Se valora (suma a la nota, sin sustituir pesos): final con pregunta concreta y fácil de contestar (comentario de una palabra o un número); imperfecciones humanas controladas (una duda, una coletilla natural, un chiste local) sin errores de contenido; detalle específico y reconocible del oficio (hostelería, taller, tienda, mayores) en lugar de generalidades.
Seguimiento: Calidad registra a las 48 h si las piezas con H1-H6 limpios superan a las demás en retención y envíos; si no, afina estos criterios.

## v8 (10/11/2026 20:50): RETENCIÓN, ENVÍOS Y ORIGINALIDAD (manda sobre todo lo anterior; motivo: 30 días con 517 de alcance, 6-12 cuentas por reel y 67-93 % de abandono; ver equipo/tecnicas_virales.md)
Bloqueos nuevos (si falla uno, nota máxima 75 = no sale, porque la directiva exige ≥ 90):
B1. **Gancho descriptivo o promocional**: empieza por el nombre de la app, «Con X puedes…», «Tu X en N pasos», «Descubre…» o describe una función. El gancho tiene ≤ 8 palabras y al menos uno de: cifra concreta, resultado/fallo, conflicto o error en primera persona, pregunta que deja el «cómo» abierto, POV. Se lee en el primer fotograma y se oye en el primer segundo.
B2. **Sin espina**: el reel no es experimento «le pedí a la IA…», cálculo en pantalla, historia/error en primera persona ni humor/personaje (ver tecnicas_virales.md §3). Un escaparate de funciones o montaje de capturas queda en 75 como máximo; solo vale en carruseles e historias.
B3. **Sin motivo para enviar o guardar**: ni una frase destinataria («mándaselo a…») ni un fotograma final guardable (resumen, cálculo o paso a paso).
B4. **Inventar o inflar**: cifra, resultado, cliente, tiempo ahorrado o «antes/después» que no se grabó o no se calculó a la vista (hipótesis visibles y rotuladas «ejemplo»). Rechazo inmediato.
B5. **Ritmo muerto**: primer corte después de 3 s, más de 3,5 s sin cambio visual o de frase, o duración < 15 s sin ser humor de una sola frase. Meta de visualización media ≥ 15 s.
B9. **Marca de producto ajena** en texto, voz o pantalla (Roland, TR-808/909, LinnDrum, Yamaha, Playmobil, etc.): bloquea. Orden del dueño 11/11/2026.
B7/B8 (v8.1, 11/11/2026): primer fotograma débil y falta de mecanismo de interacción; ver equipo/primer_fotograma_e_interaccion.md §4. La música de Instagram se comprueba por audio_ig (título, audio_id y offset), no por el MP4.
B6. **Pie del post sin estructura** (biblia §11.2-11.3, 27/11/2026): línea 1 = la situación con el colectivo (= `titulo_fijo`); línea 2 = a quién mandárselo; línea 3 = pregunta que se contesta con una cifra o una palabra (desde el 04/12/2026 puede seguir una línea «Siguiente: … Sigue @neogestlab…»: no es un defecto); después el cierre «Todo un mundo de apps, hecho para ti.» (solo en Instagram: en Facebook va en el primer comentario) y los avisos de IA y ficción; 3-5 hashtags (Facebook y YouTube, como mucho 3); sin «comenta/escríbeme X»; sin la palabra «Moraleja»; sin el reparto entero; sin preguntas de producto como gancho.
Puntuación v8 (sustituye los pesos de la v6): gancho y apertura 30 · espina y originalidad 20 · retención (ritmo, claridad, resultado visible) 20 · enviar/guardar 15 · exactitud y confianza 10 · pie del post 5.
Seguimiento: a las 48 h Calidad lee ig_post_stats de cada reel publicado. Metas: abandono < 40 %, compartidos/me gusta ≥ 8 %, visualización media ≥ 15 s. Con 3 reels seguidos por debajo de la meta se cambia la columna, no el decorado.
Régimen transitorio: las piezas con «cuando» hasta el 11/11 23:59 conservan su aprobación v7 (no hay tiempo de rehacerlas). Todas las demás se reevalúan con la v8 en la siguiente pasada; las que fallen B1-B6 vuelven a «aprobado»: false con el brief de equipo/archivo/briefs_v8.md.

## Bloqueos (si falla uno, NO se publica)
1. Un truco, menú, botón, precio o requisito que no coincide con la documentación oficial actual, o que no existe en la versión que se dice (gratis / España / español). Sin "_fuentes" oficiales en post.json.
2. Texto ilegible en algún momento (tamaño, contraste, cortado o tapado por la interfaz de Instagram).
3. Audio con distorsión, voz que se solapa o se corta, o silencio largo no intencionado.
4. Logos, capturas o personajes de marcas o de terceros (ChatGPT, Claude o Gemini solo como personaje inventado con su nombre en texto); vídeo, música o imágenes ajenas; marcas de agua.
5. Temas vetados: consejos médicos, legales o financieros personalizados; trucos para saltarse normas, pagos, términos de uso o la privacidad de otros; pedir contraseñas o datos personales; desinformación.
6. Fuera de estilo: no es "modo":"dibujo" (papel claro, trazo negro grueso, un solo acento cian, Bit y/o Paco), o hay escenas estáticas más de 1 s, o fondo negro / fotos (render caído al modo antiguo).
7. Promete algo que el vídeo no da (cebo), la "respuesta" por DM no lleva lo prometido, o hay enlace de afiliado sin «enlace de afiliado» en el texto.
8. Suena a anuncio o a IA: muletillas («sumérgete», «descubre», «en este vídeo», «revoluciona», «increíble»), voz de locutor plana, más de 2 emojis en el post. Debe sonar a alguien de España explicándoselo a un amigo.
9. Aprobación caducada: un calidad.json aprobado vale solo para el render revisado; si cambian guion o vídeo, se revisa de nuevo.
10. **Logo antiguo NL neón visible = no se publica.** Comprueba todos los fotogramas, incluido el cierre.
11. **Pie de marca obligatorio:** el cierre del vídeo lleva el isotipo nuevo «N» de circuitos del kit 2026; no se acepta el cuadrado «NL» ni un pie sin isotipo. El logo oficial 2026 completo (recuadro oscuro con la «N» de circuitos, el rótulo «NEOGESTLAB» y el lema «Sistemas Digitales, Automatización e IA a Medida») cumple este punto tanto de insignia como de tarjeta de cierre; la tarjeta vigente lleva además «By Neogest Lab» y «Enlace en el perfil» (DIRECTIVA §5). Referencia: `equipo/perfil_kit/logo_neogest_lab_oficial.png` (aclarado el 23/11/2026 tras tres rechazos en falso: 518, 801 y 802).

## Puntuación (100 puntos; mínimo 75 para publicar)
**Gancho, primeros 2 s (25)**
- Pregunta, número («3 trucos…») o mini historia / antes-después, de máx. 7 palabras, legible desde el primer fotograma (8).
- Promete un beneficio concreto para alguien normal (tiempo, dinero, menos lío) (8).
- Movimiento desde el primer fotograma (Paco agobiado, Bit entrando) y voz en el primer segundo (5).
- Énfasis en la palabra clave del gancho (4).

**Claridad y retención (25)**
- Duración 20-35 s y cambio visual cada 2-3 s (5).
- Un solo truco o lista de máx. 3, en pasos que se pueden seguir sin pausar (10).
- Lo que se teclea o se pulsa aparece escrito en la «pantalla» dibujada (5).
- Resultado visible al final (antes/después) (5).

**Ganas de guardar y compartir (20)**
- Útil de verdad para la vida diaria: «esto se lo mando a mi madre / a mi jefe» (10).
- Recapitulación guardable o prompt completo en pantalla (5).
- CTA claro: palabra clave → DM o «Sígueme para un truco al día» (5).

**Exactitud y confianza (15)**
- Dice si es gratis o de pago, y si cambia por país, móvil o idioma (8).
- «Comprobado en: ayuda oficial de X (mes/año)» en el texto y aviso de no pegar datos sensibles cuando toca (7).

**Texto del post y descubrimiento (15)**
- Primera línea con palabras buscables («cómo usar Claude», «prompt», «Gmail», «IA gratis») (5).
- 3-5 líneas con los pasos y 4-6 hashtags del nicho (5).
- Portada (portada_ms) en un fotograma con el gancho completo y Bit o Paco visibles (5).

## Serie APPS NEOGEST LAB (v6, orden del usuario 7/11/2026)
Excepción de estilo: la imagen es la demo de la app (no modo dibujo), 25-45 s (DIRECTIVA §5; el «20-45 s» anterior queda derogado), pie «By Neogest Lab»; Bit opcional en gancho o cierre. Se revisan al menos 5 fotogramas y el audio. Bloqueos propios (si falla uno, no se publica):
A1. Reel que declara locución pero tiene huecos sin voz de más de 1,5 s. (v7: un reel de presentación sin ninguna voz, con música en primer plano a −14 LUFS y texto en pantalla, es válido por la orden del dueño del 8/11 17:59 «la música tiene que resaltar»; si lleva voz, se aplica el límite de 1,5 s.)
A2. Gancho flojo en los 2 primeros segundos (sin problema real del público, sin pregunta, número ni antes/después).
A3. Cualquier afirmación (voz, rótulos o texto) fuera de hechos_verificados de la entidad Producto o dentro de prohibido_afirmar.
A4. Datos reales de clientes en pantalla (nombres, teléfonos, matrículas, importes de terceros).
A5. Más de 45 s.
A6. El post no dice que es «nuestra app». También: app no «activo», Copiloto Pro GPS (antes GPS Andaluz / GPS Libre; 24-12-2026) sin voces grabadas, AjReparacion Gestión original, AJ Sistema DEMO, afirmaciones de salud en MEDICATOR.
El resto de la puntuación (100 puntos, mínimo 75) se aplica igual, cambiando «modo dibujo» por «demo clara de la app».

## Serie «El Jambo que sabe», biblia v7 (orden del dueño 30/11/2026)
> **DEROGADO 27/12** para guiones con `_historia` (solo vale para piezas anteriores).
Se suma a todo lo anterior; no baja ningún criterio técnico (Calidad ≥ 90). Bloqueos propios de cada episodio:
V1. Sin caso real verificado (caso_id de equipo/casos_reales.md) o con marcas, organismos o nombres propios en voz.
V2. Sin final entero en voz: desde el 10/12/2026 el Jambo hace una pregunta absurda pero original (5-14 palabras, `pregunta_final`) y Neo responde «Sin créditos de uso.»; las piezas con guion anterior (pregunta de Sindy y «Sin datos suficientes.») siguen valiendo con su final. Total de voz por encima de 135 palabras en El Jambo (125 en «¿Sabías que?»).
V3. Golpe sin por_que_hace_gracia razonado (PRUEBA DE LA EXPLICACIÓN: si no se explica en una frase, no vale).
V4. Risas fuera de las escenas marcadas risa:true, o menos de 1 o más de 3 marcadas. Comprobación: en el mezclado solo hay risa en esas escenas; el spec lleva scene.risa solo en ellas.
V5. Sin titulo_capitulo (≤6 palabras) o sin capitulo en eps.json, sin comentario fijado o sin avance_siguiente como gancho.
V6. Coletilla antigua de Jambo en voz; Jambo nombrado en voz; sustancias nombradas; política de partidos (siglas, partidos, cargos, personas reales, consignas). La sátira social de actualidad (vivienda, crispación, bulos, extremos como actitud) NO es política vetada: está permitida por orden del dueño del 04/12/2026 si apunta a actitudes y negocios y el golpe vale para quien vota una cosa y para quien vota la contraria; si solo se ríe media mesa, baja nota y se reescribe.
V7. Sin favorito por espectador (gancho_favorito) o sin humor negro puntual y sin sustancias (1-2 golpes, siempre con ternura de fondo).
Las risas (1-3): solo tras el golpe más fuerte, el giro y el remate; duración corta; nunca encima de la voz.
**Ámbito de V1-V7 (1/12/2026):** bloqueantes solo en piezas cuyo guion es v7 (campos v7, o `_generado` ≥ 2026-11-30T16:00Z, o fecha desconocida). Las piezas con guion ANTIGUO (generado antes del corte, sin campos v7) se evalúan con el estándar v10: no se rechazan ni bajan nota por V1-V7, pero todo lo demás sigue igual (pico ≤ −1 dBFS, −14 LUFS, 45-70 s, apertura en frío, marca, humor, voces, nota ≥ 90). Criterio en `herramientas/version_guion.py`; Calidad recibe en cada pieza «VERSIÓN DEL GUION: v7 | ANTIGUO» y, en v7, una comprobación mecánica definitiva.

## Recortes de El Jambo: versión exprés (04/12/2026; piezas con `tipo: "recorte"`)
**Formato «¿Sabías que?» (10/12/2026, id de pieza con `sabias_que`; piloto aprobado 903):** no es un episodio de caso real, así que NO se le aplican V1 (caso real), V3, V6 (coletillas) ni V7. Se le exige: gancho «¿Sabías que…?» desde el fotograma 0 en menos de 3 s; 38-70 s (objetivo 42-58); Neo da el dato (`Dato: …`) y las cifras que dice están en `_fuentes` de `post.json` (≥ 2 fuentes con nombre; un dato sin fuente o con cifras ajenas al hecho verificado es bloqueo); Felipe y Sindy reaccionan; moraleja de bar; casa de 0,7 s tras la primera frase; cierre con la pregunta del Jambo y Neo «Sin créditos de uso.». Resto de criterios técnicos (audio, LUFS, marca, cierre comercial) iguales.

Un recorte no es un episodio: no se le aplican la duración de 45-70 s, la casa por fuera, la pregunta existencial, la promo de 3 s ni los bloques V1-V8. Desde el 04/12/2026 (orden del dueño: «que impacte, que tenga retención en el segundo cero») es la versión exprés de un episodio ya publicado y aprobado: 15-25 s, varios tramos de su vídeo final unidos con un fundido de audio de 40 ms, en el orden gancho (con el título fijo en pantalla desde el fotograma 0) → golpe del giro → remate de Neo (→ enseñanza solo si cabe). Ya no existe el recorte «Así empieza».
- El salto de imagen y de escena entre tramos es lo esperado: no es fallo de montaje ni de ritmo.
- Se exige: 15-25 s y 1080x1920; −14 LUFS (±1) y pico ≤ −1 dBFS; ningún corte a media palabra (ni al principio, ni al final, ni en las uniones); que la pieza se valga sola y acabe en el remate; tarjeta corta de marca con el logo 2026 y «Todo un mundo de apps, hecho para ti.» (sin «By Neogest Lab» debajo, 22/12/2026), sin URL; texto del post con el cierre «Todo un mundo de apps, hecho para ti.», aviso de IA y música, sin «moraleja» ni «comenta X»; título de YouTube ≤ 45 caracteres + « #Shorts».
- «Episodio completo en el perfil» es opcional en la tarjeta y en el texto: ni que esté ni que falte es motivo de rechazo.
- Un recorte cuyo remate no se entiende sin el resto del episodio no llega a 90. Un recorte antiguo de un solo tramo que siga en cola no se rechaza por ser de un tramo.

## Reglas de formato
- 1080x1920, H.264 + AAC, menos de 60 s (trucos: 20-35 s; apps: 25-45 s) (válido también para YouTube Shorts) y menos de 100 MB. Pico de audio por debajo de -1 dBFS; voz claramente por encima de la música.
- Texto clave entre y=500 e y=1450. Nada importante en los 350 px de abajo ni en los 150 de arriba.
- Números escritos con letra en la voz.

## Registro de cambios
- v12.1, 04/12/2026: apartado de recortes exprés (varios tramos con salto, se valen solos y acaban en el remate; «Episodio completo en el perfil» pasa a opcional).
- v12, 04/12/2026: bloque V8 «Risa y enganche» de El Jambo (orden del dueño: «no me parecen graciosos ni con enganche»): peso de 50 puntos entre risa y gancho, tope de 89 sin dos risas claras o sin gancho en el segundo cero (bloqueante solo en guiones generados desde el 04/12/2026 14:00 UTC; en los anteriores solo baja nota), coletillas solo si son el chiste (obligatoria solo la del Pintas), recuerdo y nombre y apellido dejan de ser exigibles, y V6 acotado a política de partidos (la sátira social de actualidad se permite).
- v11.1, 1/12/2026: V1-V7 solo bloquean en piezas v7; las de guion antiguo se evalúan con v10 (no se relaja nada más).
- v11, 30/11/2026: bloques V1-V7 de la serie del Jambo (biblia v7: caso real, pregunta existencial, explicación del golpe, risas marcadas, capítulos, coletillas). No baja ningún criterio.
- v10, 19/11/2026: bloqueo del logo antiguo NL neón y exigencia del isotipo 2026 en el pie.
- v9, 15/11/2026 00:55: criterios H1-H6 «parece hecho por humanos» (orden del dueño 15/11 00:39). No baja ningún criterio anterior.
- v8.1, 11/11/2026 00:00: B7 (primer fotograma) y B8 (interacción: comentario fijado, avance del siguiente, frase de envío); música de Instagram verificada por audio_ig. Orden del dueño.
- v8, 10/11/2026 20:50: bloqueos B1-B6 (gancho descriptivo, sin espina, sin motivo para enviar, cifras inventadas, ritmo, pie), nueva puntuación y seguimiento a las 48 h. Fuente: datos propios Buzzfy + Viral Reels Playbook 2026 + reels en español de cuentas pequeñas (equipo/tecnicas_virales.md).
- v7, 8/11/2026 18:50: A1 admite reels de presentación sin voz con música en primer plano (orden del dueño 8/11 17:59); con voz, huecos ≤ 1,5 s.
- v6, 7/11/2026: excepción y bloqueos de la serie APPS NEOGEST LAB (orden del usuario 7/11 11:01).
- v5, 6/11/2026 20:35: cambio de temática y formato por orden del usuario (IA fácil, modo dibujo con Bit y Paco). Se quitan el vídeo/foto real obligatorio, las fuentes de misterio y las reglas de remasters; se añaden la comprobación en documentación oficial, el veto a logos y el estilo doodle.
- v1-v4 (5-6/11/2026): estándar de misterios reales; ver el historial de git.
- v13, 14/12/2026: bloque V10 «Protagonista, reparto completo y continuidad» (solo guiones `_guion_v10`): lío con dueño, réplicas que se contestan, todos aportan, continuidad y padre sin «mi corasón» (orden del dueño).
