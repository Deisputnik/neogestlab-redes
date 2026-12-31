# Serie «El Jambo que sabe» · biblia v8 (04/12/2026; estructura y canon del 31/12/2026)

Única versión vigente. **La v8 (orden del dueño 04/12/2026: «no me parecen graciosos ni con enganche») añade el §18 (oficio de comedia, segundo cero, actualidad con humor inteligente) y el manual `equipo/manual_humor.md`, que manda en cómo se escribe cada chiste; cambia las coletillas (§5 y §13) y precisa la línea roja de política (§4).** La v7 (orden del dueño 30/11/2026) añade personalidades profundas y orígenes (§13), la pregunta existencial de Sindy (§14), capítulos y continuidad (§15), casos reales (§16) y la prueba de la explicación y las risas marcadas (§17). Manda `equipo/DIRECTIVA_VIGENTE.md`; esta biblia es la regla de El Jambo (personajes, formato, tono, reglas por red). El historial está en git.

## LO QUE MANDA HOY (31/12/2026; si algo de abajo dice otra cosa, está DEROGADO)
- **Capítulos nuevos de El Jambo** (`herramientas/bucle45.py`, `equipo/control/estructura.json`): menos de 45 s; gancho al espectador de tú en el segundo 1; historia corta con 2 personajes como máximo; moraleja de Neo (visible, dibujo nuevo); «¿Sabías que?» del Nene, cierto y con fuente; bucle (sin fundido, sin logo de cierre, sin silencio). Sin título en pantalla, sin plano de la casa, sin tarjeta de marca; la marca de agua se queda. TikTok recibe el vídeo entero. 45-72 palabras.
- **CANON antes que nada** (`herramientas/canon.py`, `equipo/guionista_claude/canon.json`, se mantiene a mano; el crítico juzga el sentido):
  - Entre el Nene y Rosa hay un TONTEO SUTIL, nunca dicho con palabras.
  - El padre lo odia y se opone siempre, sin explicar por qué.
  - Los dos DISIMULAN delante del padre: con él mirando, ni miradas largas, ni piropos, ni detalles; se hacen los indiferentes. El gesto de tonteo solo ocurre cuando el padre no mira, está de espaldas, se ha ido o no se entera.
  - No son novios, ni pareja; el padre no es suegro. Sin besos ni declaraciones.
- **Filtro (decisiones del coordinador, 31/12):** validador → canon (Neo es personaje fijo) → lectura a ciegas, que recibe texto, decorado y gestos (ni título ni notas del autor), temperatura 0, se aprueba con 2 de 3; la lectura que discrepa se copia en `guiones_para_revisar.md`; lo aprobado no se vuelve a leer (huella de texto y gestos, `equipo/control/coherencia_aprobados.json`). Las voces con nombres tapados son AVISO mientras el dueño lea cada guion. Bloquean: validador, canon, lectura y bucle.
- **Bucle:** abre y cierra el Nene, siempre: primera frase a cámara con pregunta al espectador, última el «¿Sabías que…?». Si solo presenta, no cuenta como uno de los dos personajes.
- **Revisión del dueño:** el texto va a `equipo/guiones_para_revisar.md`; no se graba hasta 6 h después (`equipo/control/revision_guiones.json`); rechazos en `equipo/control/vetos.json` con su motivo. La marca `_retenida` graba y monta sin publicar.
- **Cadencia HOY:** 1 capítulo nuevo (21:30) + «¿Sabías que?» (11:30) + promos (martes y viernes 13:40). Rehechos exprés apagados.
- **Cadencia preparada y APAGADA** (`equipo/control/cadencia6.json`; se enciende con `"activo": true` cuando el primer capítulo nuevo haya salido bien): 6 nuevos (09:10, 12:35, 15:00, 17:40, 20:10, 21:30) + «¿Sabías que?» 11:30 + promo 13:40 + hasta 3 rehechos completos (10:20, 16:20, 18:55; lista en `equipo/control/rehacer_lista.json`, criterio en `herramientas/rehacer_lista.py`).
- **Rotación:** 2 personajes + Neo (el Nene que solo presenta no cuenta); sin pareja repetida el mismo día; nadie más de 3 días sin salir (lo exige el validador).

### Órdenes anteriores sustituidas (y por cuál)
| Orden anterior | La sustituye (31/12/2026) |
|---|---|
| 27/12 formato HISTORIA (65-78 palabras, sin Neo ni «¿Sabías que?») | estructura fija de 45 s con Neo, «¿Sabías que?» y bucle |
| 22/12 1 nuevo + 4 rehechos al día | 6 nuevos + rehechos completos (preparado, apagado) |
| 27/12 rehechos exprés de 15-25 s | rehechos completos, reescritos |
| 22/12 tarjeta y frase de cierre; 23/11 tarjeta de marca de 3 s (en capítulos nuevos) | bucle sin tarjeta; queda la marca de agua |
| 21/11 y 19/12 título en pantalla (capítulos nuevos) | sin título en pantalla |
| 27/11 plano de la casa (capítulos nuevos) | sin plano de la casa |
| 29/11 versión de 25 s para TikTok (capítulos nuevos) | TikTok entero |
| 30/12 «a Rosa le gusta el Nene», piropos y palabra culta a la vista | tonteo sutil; delante del padre, disimulan |

Las promos, el «¿Sabías que?» propio, Rosendo, Moneybaby y lo ya publicado no cambian. «Nunca Pide tu prueba gratuita» (22/12) sigue vigente.

## HISTÓRICO 27/12/2026 (DEROGADO donde choque con lo de arriba)
- **Capítulos nuevos de El Jambo: formato HISTORIA** (`herramientas/historia.py`; guiones con `_historia`): una sola historia contada al espectador, 2 personajes (3 como mucho), 9-11 escenas, 65-78 palabras, acaba en un remate que da la vuelta a la primera frase. NO son obligatorios noticia, cifra, moraleja, remate de Neo, «¿Sabías que…?» final, cambios de estancia, casa por fuera, invitados, trama del padre, guiño de Rosa, guiño de país, reparto completo, coletillas ni recuerdo de episodios.
- El primer segundo habla al espectador de tú, sin saludos ni rótulos que tapen la cara (`equipo/roles/calidad.md`, «Primeros 3 segundos»).
- **Todo vídeo nuevo dura menos de 45 s** (también «¿Sabías que?»; rehechos solo exprés de 15-25 s).
- Cada día: 1 capítulo nuevo (21:30) + 4 rehechos + 1 «¿Sabías que?» (11:30). Promos: 2 por semana, martes y viernes a las 13:40. «Parte 2» de los 3 mejores capítulos. Comentario en cada vídeo publicado.
- Cierre: «Todo un mundo de apps, hecho para ti.». Nunca «Pide tu prueba gratuita».
- Lo de abajo sirve como carácter de los personajes, adaptación por red e historia de la serie; su estructura de episodio (§3, §6, §13-§18) está DEROGADA 27/12.

## LO QUE MANDA (DEROGADO 27/12 donde choque con «Lo que manda hoy»)
- Una comedia de barrio de 40-50 s, humor negro de lo cotidiano; Neo (la IA) resuelve los líos de la casa y la vida diaria.
- **Primero la risa (v8):** cada episodio se escribe con la fórmula de `equipo/manual_humor.md` (§18): acusación o misterio en el segundo cero, un solo juego cómico, golpes con mecanismo, giro que cambia el culpable y remate de Neo con dato en tres tiempos. Un guion que cumple todas las casillas y no tiene chistes se rechaza.
- Neo sale en TODOS los episodios y el remate (giro + enseñanza) es suyo. La enseñanza nunca se dice ni se escribe con la palabra «moraleja» y es un refrán de bar con mala leche, nunca un consejo de folleto.
- Apertura en frío: fotograma 0 = la escena del lío con `titulo_fijo` (≤ 10 palabras) y la frase más fuerte en los 2 primeros segundos; después el primer golpe y 1,6 s de la casa por fuera con el título del capítulo (desde el 04/12/2026; antes iba justo tras el gancho); cierre con remate de Neo y promo de 3 s, sin plano de casa.
- 2 o 3 estancias por episodio (al menos un cambio), grupos y conversaciones distintos; Rosa, Felipe, Sindy, Jambo y Neo aportan algo cada vez.
- Como mucho 1 guion de cada tanda va de trabajo; el resto, casa y vida cotidiana. Un chiste actual adaptado (`chiste_base`) y un `resumen` que entienda un niño de doce años.
- Todos hablan vulgar y de barrio; Neo es el único culto y respetuoso. Líneas rojas en el §4.
- Cadencia: 5 episodios con Neo al día cuando haya reserva; versión corta ≤ 25 s para TikTok (§11.4) y 1 de cada 5 en YouTube. Nota mínima 90.
- Voces: desde el 04/12/2026 reparto de ElevenLabs por personaje (§18.7; capítulo entero con un solo reparto) y Gemini de reserva; Neo con ElevenLabs (Johnny); edge-tts NO es respaldo (directiva §6).
- Todo se produce en GitHub Actions; el vídeo se borra tras publicar (directiva §7).

## 1. Qué es la serie
Una comedia de barrio de 40-50 s, de humor negro sobre lo cotidiano, al estilo de las comedias americanas de casa. Una inteligencia artificial, Neo, resuelve los líos de la casa y de la vida diaria. Quien la ve tiene que pensar «eso me pasa a mí» y «anda, para eso sirve la IA».

## 2. De qué van los episodios
- De cada tanda de guiones, **como mucho uno** va de trabajo, negocio o papeleo. El resto son líos de casa y de vida cotidiana, cada uno de un ámbito distinto (campo `ambito`):
  - **casa**: la compra y el menú de la semana, qué cenar con lo que hay en la nevera, el turno de limpiar, la lavadora, la avería y el manual que nadie lee, la mudanza, las plantas, la mascota, la contraseña del wifi, las fotos del móvil, la tele y las plataformas;
  - **familia**: los deberes de los críos, el disfraz del colegio para mañana, el móvil de la abuela, el grupo de la familia, el cumpleaños que se olvida, quién recoge a quién;
  - **compras**: comparar precios, la garantía, devolver un paquete, la letra pequeña, la suscripción que nadie recuerda;
  - **salud_y_citas**: pedir cita, acordarse de la pastilla de un mayor, entender un papel del médico, la dieta, el plan para moverse;
  - **dinero_de_casa**: llegar a fin de mes, la factura de la luz o del teléfono, el recibo que sube, el alquiler, repartir gastos;
  - **ocio_y_viajes**: organizar un viaje, la ruta en coche, traducir una carta o un menú, el plan del fin de semana, la boda del primo;
  - **barrio**: la reunión de la comunidad, el vecino del ruido, reclamar algo, la cita previa, un mensaje difícil al casero, al profesor o a la compañía.
- **Neo es la IA en lo cotidiano**: resuelve haciendo algo que una inteligencia artificial hace de verdad en esa situación (ordenar, resumir, recordar y avisar, calcular, comparar, redactar, traducir, planificar con lo que hay) y lo dice en concreto. Nunca magia, nunca consejo médico, legal ni financiero: organiza y explica, no diagnostica ni promete.
- A veces el lío nace de que alguien usa o se inventa una aplicación de IA genérica y ficticia que sale mal, hasta que llega Neo. Nunca se nombran aplicaciones reales, ni de Neogest Lab ni de terceros.

## 3. Cómo se construye la historia
> **DEROGADO 27/12** como requisito de los capítulos nuevos (formato HISTORIA; ver «Lo que manda hoy»).
- **Punto de partida**: un chiste o una situación de humor ACTUAL (la de los vídeos cortos, memes y grupos de mensajes) o una noticia de estos días, convertidos en un lío de la casa. Prohibido el chiste rancio y copiar el número de un cómico. De una noticia nunca se nombra a personas, partidos, empresas ni tragedias reales, ni se da un dato suyo como cierto. El chiste que se adapta va en `chiste_base`.
- **Una sola idea** por episodio. El gancho deja claro quién quiere qué y cuál es el problema; cada golpe es consecuencia del anterior; el remate se pilla a la primera sin conocer la serie.
- **Final con enseñanza**: el episodio deja una enseñanza clara que sale de lo visto, pero **la palabra «moraleja» no se dice ni se escribe nunca** en el vídeo. El campo del guion se sigue llamando `moraleja` y es una frase de 6-9 palabras que podría decir cualquiera en la barra de un bar.
- **Prueba del resumen**: el campo `resumen` cuenta el episodio en una frase que entendería un niño de doce años. Si no se puede escribir, el guion está mal.
- **Antes de escribir se mira qué ha funcionado y por qué**: los vídeos propios que más se vieron y más retuvieron (`estadisticas.json`), las fórmulas virales (`equipo/virales_semana.md`) y las noticias de la semana (`equipo/noticias_semana.md` y la búsqueda de Gemini). Cada guion dice en `por_que_funcionara` qué aplica.

## 4. Tono: humor negro de lo cotidiano
- Frialdad y naturalidad ante lo que da rabia o apuro de verdad; no indignación disfrazada de chiste. La pobreza es el escenario (un barrio humilde), nunca el chiste. Se castiga con ironía a quien sentencia sin saber (Felipe).
- Prueba de cada golpe: si al quitarle la gracia queda una frase que incomoda de verdad, es humor negro; si solo queda una queja normal, es sarcasmo blanco y hay que subirlo. Al menos un golpe por episodio es del primer tipo.
- Ejemplo de sarcasmo blanco (no basta): «Ya puestos, tráete también a mi suegra, que así hacemos piña.» Ejemplos de humor negro real, llevados a casa: tratar algo importante con frialdad de trámite («Mamá, el sábado me caso. ¿Quién friega ese día, o lo cuento como falta?»), aceptar como normal lo injusto («Tranquila, que aquí el frío nos iguala a todos») o nombrarlo en seco.
- Registro: castellano de barrio, vulgar y muy mal hablado (tacos comunes del español de España entre exclamaciones), con réplicas más listas de lo que su forma de hablar haría esperar. Neo es el único culto y habla siempre con respeto. Se llaman por su nombre entre ellos.
- **Líneas rojas**: nada contra personas ni colectivos reales; nada de suicidio, autolesión, enfermedades o muertes reales ni víctimas; sin marcas ni aplicaciones de terceros; sin consejos médicos, legales o financieros. **Política (precisado el 04/12/2026 por orden del dueño):** sigue vetada la política de partidos (siglas, cargos, personas, consignas, pedir el voto); la **sátira social de actualidad sí entra** (la vivienda, la crispación, los extremos y los bulos, los precios) cuando apunta a actitudes y negocios (el que especula, el que vive de enfadar, el que culpa siempre al que tiene menos) y el golpe vale para quien vota una cosa y para quien vota la contraria (§18.3).

## 5. Personajes

- **La novia de Felipe, «Vanesa Cabó» (nombre aprobado el 31/12/2026; orden del dueño 30/12/2026):** ficha `equipo/personajes/novia.md`. Manda, le regaña y él es su marioneta. Sin chistes sobre su origen ni acento imitado.
Si una réplica la podría decir otro personaje sin que se note, está mal escrita.
- **Rosa Melano** (identidad dada por el dueño el 10-12-2026; ficha completa en `equipo/personajes/rosa.md`). Mujer muy guapa, sin madurar emocionalmente y llena de complejos inexistentes. Para ella el amor es una tara mental; su padre abandonó a sus hijos para vivir mejor y aun así la acompaña a todas partes, manipulándola para que no madure porque le tiene miedo a la soledad. Ella no se va por comodidad (la vivienda no se lo permite) y le compra hasta la ropa interior. Coletilla fija: «¡Cómeme los huevos!». **Lo que quiere de verdad (aclarado por el dueño el 12/12/2026):** en el fondo querría ser más feliz y vivir su vida; su padre la frena y la coarta porque la quiere de chacha para él (le hace de asistenta para todo) y le tiene miedo a quedarse solo en la vida. Con él al lado es valiente y suelta «¡Cómeme los huevos!»; cuando él se aparta, se encoge. Es ternura, nunca burla: el público debe querer que se libere, y el padre es quien queda en evidencia sin explicarlo.
- **Padre de Rosa** (orden del dueño 10/12/2026, pilotos aprobados; ficha en `equipo/personajes/padre.md`). Hombre de unos 60, algo subido de peso, pelo corto y blanco; caprichoso, aficionado al dinero y sin predicar con el ejemplo. **Ante cualquier problema ajeno dice «eso es del corasón»** (nunca «mi corasón», orden del 14/12/2026), aunque sea de dinero; es muy caprichoso (compra cosas que no usa o usa tres días). Habla con seseo escrito (resibía, corasón, vesino, vergüensa) y su voz es Gaspar (`nMvZRihyU408YNgNXHuX`). Rosa habla escondida detrás de él. Aporta 1 réplica (2 si protagoniza Rosa, 3-4 si protagoniza él; orden del 15/12/2026): la serie no gira en torno a él ni a Rosa. Sin coletilla. **Código (10/12/2026):** `padre` es personaje válido del Guionista; el validador rechaza más de 2 réplicas, el padre abriendo o rematando y el seseo escrito en réplicas de otros; `formato_serie.normalizar_padre` sesea sus líneas, pone la pareja en plano (`p` = [hablante, otro]) y a Rosa asomando por su hombro (`cast`, como el piloto A). Su voz está en `voz_gemini.json` → `eleven_principal.voces.padre` y **solo existe en ElevenLabs** (`reparto_eleven.SOLO_ELEVEN`): un capítulo con él se hace entero con ElevenLabs y, sin saldo, espera (`preparar_listos.py`), nunca baja a Gemini.
- **Felipe Lotas**. El cuñado enterado: no sabe nada y cree saberlo todo; sentencia cosas falsas con seguridad total (su coletilla, desde el 10/12/2026 por orden del dueño: «Lo vi en Tok Tok»; «de buena tinta» queda retirada) y la realidad o Neo le dejan en evidencia. Cara de empanado, reacciona un segundo tarde. Un ligón al que todo le sale mal. **Personalidad (orden del dueño 13/12/2026, ficha `equipo/personajes/felipe.md`):** no sabe decir que no (a todo dice «sí» y se mete en los líos de los demás), buenísima persona a la que siempre toman el pelo, tiene una novia asiática que le grita delante de la gente (nunca burla de su origen ni su acento), se tira gases todo el rato (chiste suave de olor), encuentra en la basura cosas que no sirven pero que para él sí (algo de Diógenes).
- **Sindy Entes**. Le faltan todos los dientes salvo tres y sonríe igual. Directa, sin filtros, jerga de calle; la única que dice la verdad a la cara, con un argumento que no se puede rebatir.
- **Concha Quetón** (no sale siempre; **es una mujer**, corregido el 10/12/2026: moño, pestañas y blusa; voz Granny). Siempre tiene frío. Pide plazos y favores imposibles y nunca paga a tiempo. Coletilla fija: «Eso lo arreglamos la semana que viene».
- **Jambo Reseco, «el Pintas» o «el Piezas»**. El gorrón caradura del barrio, de poca confianza: se apunta a todo, nunca paga, pide (un euro, un cigarro, que le fíen) o vende algo de procedencia dudosa y luego te lo pide prestado. Listo a lo pícaro: se sabe las deudas de todos y las trampas de todo. Rasgos de toxicómano de barrio de los años ochenta que se ven y se oyen sin que nadie los nombre: flaco, ojeroso, el más desaliñado del reparto (dibujo `scruffy`), con un estado normal de colocado y con sueño que ni él ni nadie comenta; se rasca, se queda traspuesto, cambia de humor en seco. El más mal hablado.
  - *Cómo habla*: como la calle de verdad, sin teatro, sin cantar y sin caricatura. Frases muy cortas, a medio hacer, acabadas en vocativo («…, tronco.», «…, colega.», «…, quillo.») o abiertas con «Illo,» / «Chacho,», y argot de entonces («pa», «na», «pelas», «duros», «qué mal rollo», «menuda movida», «al loro», «el menda»). Réplicas de 10 palabras como mucho. El guion va en ortografía normal, sin vocales alargadas: el ceceo y el arrastre los pone la voz.
  - *Coletilla fija (orden del dueño 30/11/2026, sustituye a la anterior)*: «Dame algo, por mis hijos», en ortografía normal (el ceceo lo pone la voz) y como remate de sus peticiones. El chiste es el morro, nunca su situación real; los hijos no se muestran ni corren riesgo. Sustituye a la coletilla anterior de Jambo, ya eliminada.
  - *Muletilla de calle (orden del dueño 08/12/2026)*: el Pintas REPITE MUCHO «¡¡¡Qué pasa, loco!!!» y «¡¡¡Pero qué dices, loco!!!» (≥ 3 veces por episodio, como reacción a lo que oye y como arranque de sus peticiones; ortografía normal, el ceceo lo pone la voz). Va aparte de las coletillas v8: no cuenta en el máximo de tres ni se rechaza por repetida, y no sustituye a «Dame algo, por mis hijos». Su voz es la de alguien que ha pasado una mala vida: de calle, con su jerga, frases cortas (≤ 12 palabras). El validador del guionista lo exige (`MIN_MULETILLAS_JAMBO`).
  - *Actitud: estafador total, pero con gracia (orden del dueño 10/12/2026, sustituye a «pasota, colocado y cansino»)*: el Pintas es un timador de barrio con labia, aplomo y sonrisa; siempre trae un «negocio», un «precio de amigo» o un «solo por hoy», y cuando lo pillan no pierde el aire: vende que se ha caído a propósito. La gracia es su morro y su lógica torcida, nunca la crueldad ni la vulnerabilidad real de nadie. Estafas de cartón (cromos «firmados», alquilar la sombra, cobrar por «gestionar» algo gratis): absurdas, de barrio y sin víctimas reales; no enseña ningún método real de engaño y el que se pasa de listo acaba pagando. Emociones (`emo`): `chulea` (su estado natural), `ironia`, `susurra` («entre tú y yo»), `grita` (las muletillas); ya no `cansado`. Voz: más expresiva y más fluida (ver `herramientas/reparto_eleven.py`, `AJUSTES_JAMBO`); no se frena ni se arrastra. Muletillas mínimas por episodio: 3 (validador `MIN_MULETILLAS_JAMBO`). Las réplicas del Pintas, hasta 14 palabras.
  - *Lo que nunca*: nadie dice «Jambo» en voz (la voz sintética lo lee mal): se le llama «el Pintas», «el Piezas», «el Reseco», «este», «el vecino». No dice la enseñanza final ni «Que lo resuelva el Neo». No se nombra, se enseña ni se describe ninguna sustancia, dosis ni consumo; nada de sobredosis, enfermedad ni muerte; nadie le llama «yonqui» ni «drogadicto»; no se le marca de ninguna etnia ni colectivo; no dice que tiene sueño. El chiste es su cara dura, jamás la adicción de la gente real.
- **Neo**. La inteligencia artificial de la casa, un prototipo de Neogest Lab. Culto, seco y tranquilo: no opina, resuelve con hechos y deja en evidencia a quien se lo merece. Entra en el remate.
- **Frase de la serie**: «Que lo resuelva el Neo», la dice Felipe o Sindy justo antes del remate.
- **Todos aportan**: (DEROGADO 27/12) Rosa, Felipe, Sindy, Jambo y Neo tienen al menos una réplica en cada episodio, y cada una empuja la historia con lo que solo ese personaje haría (Rosa manda, Felipe la lía sentenciando, Sindy lo destapa, Jambo saca tajada, Neo lo resuelve).
- **Memoria**: (DEROGADO 27/12) se acuerdan de lo que les pasó en episodios anteriores (deudas, rencores, normas de Rosa, meteduras de pata de Felipe) y lo sacan con un detalle concreto. El Guionista recibe la lista de lo ocurrido y no inventa pasados que no estén en ella; el campo `recuerdo` dice cuál usa.
- **Nombres y apellidos**: (DEROGADO 27/12) no hay créditos, así que se dicen en el diálogo. En cada episodio alguien llama a otro por su nombre y apellido una vez, con naturalidad (una bronca, pasar lista, con sorna), y se va rotando a quién le toca (`nombre_completo_dicho`). El nombre nunca es la primera palabra de una frase. Además, cada personaje muestra su nombre y apellido en una etiqueta la primera vez que aparece.
- **Coletillas (v8)**: solo cuando SON el chiste de la réplica. Como mucho la del Pintas y dos más por episodio (`coletillas` apunta las usadas); meter una por personaje para cumplir está prohibido, porque dejaba los guiones sin gracia. La del Pintas («Dame algo, por mis hijos») es fija y va siempre detrás de una petición que sale del lío de ese episodio, nunca sola. El banco del §13 es una despensa, no una obligación.
- *Bit* (la esfera dorada) no pertenece a esta serie: vive en los vídeos de trucos de aplicaciones.

## 6. El patrón fijo de cada episodio
> **DEROGADO 27/12** como requisito de los capítulos nuevos (formato HISTORIA; ver «Lo que manda hoy»).
1. **Apertura en frío** (orden del dueño 27/11 noche, por los datos del §11.2):
   - El primer fotograma es la escena del gancho, en mitad del lío.
   - Encima va el título fijo (`titulo_fijo`): la situación con el colectivo que se reconoce («CUANDO TU JEFA FICHA POR DOS»), en grande y con 10 palabras como mucho.
   - La frase más fuerte del conflicto se oye en los 2 primeros segundos.
   - Tras el primer golpe (desde el 04/12/2026; antes iba justo después del gancho y el tiempo visto se hundía a los ~6 s) va la casa por fuera con el título del capítulo, como cabecera de comedia americana. La pone el render solo. **Desde el 10/12/2026 TODO plano de la casa dura 0,7 s** (antes 1,6 s y 1,2 s; la gente abandonaba ahí) y nunca van dos seguidos (`CASA_DUR` en `gen_episodios.py`; `casa_dur` y `casa_pos` en el episodio lo cambian). En «¿Sabías que?» (§19) el vídeo abre con la frase y la casa entra justo después (`casa_pos: 1`).
2. **Gancho** en mitad del lío: quién quiere qué y qué hay en juego, reconocible en el primer segundo. Abre una pregunta (`promesa`) que solo se responde en el remate.
3. **Escalada** de 5 a 8 golpes, cada uno peor y consecuencia del anterior, con un giro sembrado a mitad (`giro`).
4. **Estancias**: la acción pasa por 2 o 3 estancias de la casa o del barrio; siempre hay al menos un cambio y como mucho dos (campo `set` en la escena donde se cambia). **No están todos juntos todo el capítulo**: en cada estancia hay un grupo distinto, de dos o tres, con su conversación, y lo que se dice en una no lo saben en la otra. Cada cambio hace avanzar la historia.
5. **Transición**: entre estancia y estancia va un plano corto de la casa por fuera, cada vez con un encuadre distinto del plano de la cabecera. Lo pone el render solo; no se escribe en el guion.
6. **Remate de Neo**: reúne lo que pasó en las distintas estancias, responde a la pregunta del gancho con algo concreto y deja la enseñanza.
7. **Final del episodio (orden del dueño 10/12/2026, pilotos aprobados; sustituye a la pregunta existencial de Sindy, §14)**: tras la enseñanza, el **Jambo hace una pregunta sin sentido pero original** y **Neo responde siempre «Sin créditos de uso.»**, como una IA que se queda sin sesión (emoción `seco`). Escenas `pregunta` del guion: Jambo y luego Neo. **Código (adaptado el 10/12/2026, `herramientas/formato_serie.py`):** el Guionista escribe `pregunta_final: {"id", "tema", "texto", "respuesta_neo"}` (texto de 5-14 palabras entre ¿?, sin temas vetados ni repetida; `respuesta_neo` EXACTAMENTE «Sin créditos de uso.») y su validador **rechaza en guiones nuevos el final antiguo de Sindy** (`pregunta_existencial`). `montar_episodio.py` añade las dos escenas finales (Jambo en plano medio con `chulea`, Neo `seco`) y pasa al final nuevo los borradores viejos que aún lleguen con el antiguo (si la pregunta pasa de 14 palabras se descartan para regenerar). El rescate de guion y las piezas ya montadas con el final antiguo siguen validándose con el antiguo: lo publicado no se toca.
8. **La cabra (orden del dueño 10/12/2026)**: cruza el fondo de vez en cuando, sin motivo, **pase fugaz de 0,5 s (`CABRA_DUR` en `formato_serie.py`; orden del dueño 11/12/2026: «casi ni se vea, pero se vea»; antes ≤ 1,5 s), por delante de los personajes y siempre con un adorno bizarro distinto** (gorro de fiesta, gafas con cadena, tutú, cono de obra, chistera, flotador, flores, capa, corona, auriculares; lista `ADORNOS_CABRA` en `characters.js`). Nadie la comenta ni reacciona; ni réplica ni subtítulo. Campo `cabra` de la escena (`f0`, `f1`, `dir`, `adorno` opcional); 1-3 cruces por episodio. **Automática (10/12/2026):** el Guionista no la escribe ni nadie la menciona (el validador rechaza una réplica que hable de la cabra); `montar_episodio.py` la reparte con `formato_serie.cabra_auto` de forma **determinista según el id de la pieza** (mismo id, mismo reparto), solo en golpes `gag` de ≥ 4 palabras (nunca en gancho, remate, cierre ni final), con un adorno distinto en cada cruce, y `estudio/gen_episodios.py` repite la llamada como respaldo (idempotente: si la escena ya trae `cabra`, como los pilotos, no se toca). `test_formato_serie.py` comprueba que `ADORNOS_CABRA` es la misma lista que la de `characters.js`.
9. **Cierre**: remate de Neo y 3 s de promo de la empresa, que es el último plano. Ya no hay plano de casa al cierre ni bucle obligatorio. **No hay créditos de reparto.**
- Ritmo: réplicas cortas, cambio de plano constante, primer plano en reacciones y remates, plano general solo para situar, reacciones de una a tres palabras tras los golpes fuertes. El guion puede fijar quién sale (`p`), la acción (`a`), la emoción de la voz (`emo`) y el plano (`plano`). Risas de público en 1-3 golpes como mucho (`risas`).

## 7. Neogest Lab dentro de la serie
- Neo es un prototipo de Neogest Lab, la empresa que hace aplicaciones con inteligencia artificial.
- **En la imagen**: el logo 2026 y el nombre van de forma discreta en el propio decorado (un objeto pequeño y creíble) o en una prenda de ropa. Que se vea si te fijas; nunca un cartel publicitario. Además, la marca de agua fija de arriba a la derecha y la promo de 3 s antes del plano final.
- **En el diálogo**: en uno de cada tres episodios (`marca: true`) un personaje nombra a Neogest Lab UNA vez y de pasada, como quien habla del fabricante de la lavadora («Esto es cosa del Neo, el invento ese de Neogest Lab»). Nunca eslogan, precios, «descárgala», aplicaciones concretas ni funciones. En el resto nadie la nombra.
- Marca: logo 2026 (isotipo «N» de circuitos + «NEOGEST LAB»), tipografía Montserrat. Prohibido el logo antiguo «NL neón».

## 8. Imagen, decorados y sonido
- **Dibujo definitivo: pulido «B» (orden del dueño 31/12/2026: «La B me gusta más, es muy profesional; tienen que ser muy expresivos, y ajustar los planos a calidad; los escenarios hay que dibujar de más calidad para que cuadren» y, visto el piloto, «Visto bueno a todo»).** Activo en `equipo/control/dibujo.json` → `"version": "pulido"`. **Estos son los personajes definitivos: no se redibujan sin orden del dueño** (lo vigila `test/personajes_fijos.test.mjs`). Hojas de modelo en `equipo/personajes/hojas/` (las anteriores, en `equipo/personajes/archivo_hojas_anterior/`). Neo es una cápsula con cara de pantalla. Ropa de ir por casa. Subtítulos palabra a palabra.
  - **Personajes** (`dibujo3.js`): contorno exterior grueso, sombra plana con una luz, manos con dedos y piernas con rodilla.
  - **Expresividad:** cada emoción cambia cara y cuerpo entero (también asco, vergüenza, miedo, risa, ironía, susurro).
  - **El Nene cambia con Rosa:** se recoloca (se estira, se toca el pelo, se estira la camiseta, manos juntas, la mira y aparta la vista) y pone otra voz; Rosa con el Nene disimula que le gusta.
  - **Planos** (`planos.js`): quien habla en plano medio o primer plano; general solo al arrancar; reacción en primer plano en el golpe; plano de dos cuando hay dos. Un `"plano"` en el guion manda.
  - **Decorados dibujados** (`sets3.js`): salón, cocina, dormitorio, baño, pasillo, portal, calle, terraza y bar, día y noche, con «Neogest Lab» en un objeto discreto.
  - **Móvil en la oreja** en toda llamada, sin tapar la cara.
  - **La novia de Felipe se llama Vanesa Cabó.**
- **Marcha atrás (dibujo):** en `equipo/control/dibujo.json` poner `"version": "nuevo"` y guardar en `main`: desde ese momento los capítulos nuevos salen con el dibujo, los planos y los decorados de antes (foto o dibujo según el capítulo); no hay que tocar código. `"clasico"` vuelve al dibujo anterior al 30/12. Para quitar solo los decorados dibujados y volver a las fotos con el dibujo B: añadir `"decorados": "foto"`. Los capítulos ya renderizados no cambian solos: para rehacerlos, workflow `render_dibujo.yml` (mismas voces, sin gastar) y `herramientas/rerender_dibujo.py aplicar`; los vídeos anteriores al 31/12 siguen en la release «render» con su nombre original (`<pieza>.mp4`) mientras no se publique la pieza.
- **Teléfono (orden del dueño 30/12/2026):** nadie habla solo. Toda llamada lleva `"telefono": true` (móvil en la oreja, brazo doblado) y, si se oye al otro lado, `"responde"` + `"responde_voz"` (voz gratuita de Google con efecto de teléfono). El validador rechaza una llamada sin móvil (`herramientas/telefono.py`).
- *(Con el dibujo B del 31/12 los decorados son los dibujados de arriba; lo que sigue sobre 3D y fotos solo vale con `"version": "nuevo"` o `"decorados": "foto"`.)*
- **Decorados 3D (10/12/2026, aprobados)**: `salon3d`, `cocina3d`, `dormitorio3d`, `bano3d`, `pasillo3d` y `portal3d`, día y noche, renderizados con three.js sin conexión (`render/estudio/scripts/decorados3d.mjs`, PNG 1620x2880): luz de ventana con sombras, texturas, atrezo (gato, jamón, guitarra, osito…) y el logo 2026 en un objeto discreto. Son los decorados de los guiones nuevos; los `salon2`, `cocina2` y `portal` vectoriales quedan de reserva.
- **Decorados de foto (25/12/2026, orden del dueño):** los capítulos NUEVOS del Jambo se renderizan con la foto «…real» de salón, cocina, dormitorio, baño, pasillo, portal y calle de día (desenfocada y algo oscurecida); el guion sigue diciendo el decorado de dibujo. Terraza, bar y calle de noche siguen en dibujo, y el dibujo es el respaldo si falta o falla una foto (`herramientas/decorados_reales.py`; para revertir, quitar la marca `decorados` en `montar_episodio.construir_eps`).
- **Decorados**: con profundidad (fondo lejano por una ventana o puerta, pared con muebles y objetos, primer término que tapa parcialmente) y de barrio humilde. Estancias para los guiones nuevos: `salon2` (salón con pasillo al fondo, ventana al patio y sofá en primer término; calendario de pared con el logo), `cocina2` (cocina con suelo de damero; imán de nevera con el logo), `portal` (portal del bloque con buzones, escalera y la calle al fondo; folleto en el tablón de anuncios), `terraza` (terraza con toldo, barandilla y azoteas; bolsa de tela con el logo), más `dormitorio`, `bar` y `calle`. Estancias 3D opcionales (fondo fijo, aún sin usar en guiones): `salon3d`, `cocina3d`, `dormitorio3d`, `bano3d`, `pasillo3d`. Los antiguos `salon` y `cocina` solo se usan para guiones ya escritos. La casa por fuera (`casa`) es el plano de apertura, cierre y transiciones. Prenda con marca: en uno de cada tres episodios Felipe lleva la camiseta de «NEOGEST LAB» (lo hace el montaje solo).
- **Voces** (con ElevenLabs activo, §18.7, las de `eleven_principal`; lo de abajo describe las de Gemini, que quedan de reserva): una voz diseñada por personaje (`equipo/voz_gemini.json`), naturales, distintas y expresivas; la de Jambo es voz real de calle, del sur y con ceceo (bloque `jambo_voz_calle`). Respaldo edge-tts si falla: Rosa es-ES-ElviraNeural −4 Hz; Felipe es-ES-AlvaroNeural −4 % / −2 Hz; Sindy es-ES-XimenaNeural +8 % / +4 Hz; Neo es-ES-AlvaroNeural; Concha es-ES-ElviraNeural −6 % / +2 Hz; Jambo es-ES-AlvaroNeural −18 % / −12 Hz.
- **Música**: de más calidad y sin repetir pista en episodios seguidos; se oye, pero nunca tapa la voz. El montaje rota entre las pistas de comedia de la biblioteca (Pixabay, gratis y con licencia apta), de forma que dos episodios seguidos nunca comparten música.

## 9. Quién hace qué (flujo)
1. **Guionista** (`herramientas/guionista_gemini.py`, Gemini, vía `guionista_gemini.yml`): lee esta biblia, el manual de humor (va entero al final del prompt, apartado Q), la memoria de episodios, los virales y las noticias, y escribe los guiones. Su validador (v8) rechaza al Pintas diciendo solo la coletilla, la réplica que es solo «Que lo resuelva el Neo», el remate de Neo que empieza con una muletilla, la enseñanza de folleto («… evita/asegura/garantiza …») y más de tres coletillas; y, como en la v7, el guion sin `capitulo`, `titulo_capitulo`, `caso_real`, `pregunta_final` (o repetida; el final antiguo `pregunta_existencial` ya no vale en guiones nuevos), `coletillas`, `gancho_favorito`, `por_que_hace_gracia` en cada golpe, con menos de dos golpes de humor negro, giro sin sembrar o risas mal marcadas; y rechaza el guion sin `chiste_base` o `resumen`, sin réplica de alguno de los cinco, sin cambio de estancia, con la palabra «moraleja» o con Neogest Lab nombrada más de una vez.
2. **Autocrítica** (`herramientas/autocritica_gemini.py`): aparta a `revisar/` el guion que no se entiende o no cumple el patrón, antes de gastar un render.
3. **Voces y montaje:** `herramientas/voces_gemini.py` pide las voces; el montaje de episodios y su render corren en GitHub Actions (`herramientas/montar_episodio.py`). Copia tal cual del guion `emo`, `p`, `a`, `plano`, `set` y `titulo_fijo`.
4. **Control de audio y Calidad** (`herramientas/control_audio.py`, `equipo/estandar_calidad.md`, `calidad_api.yml`): comprueban que se entiende lo que se dice y que el episodio cumple este formato.
5. **Publicación y borrado:** el ciclo (directiva §2, §3 y §7).
6. **Producción en paralelo (orden del dueño 29/11/2026):** todo corre en GitHub Actions: voces Gemini en un job con rondas internas, render en matriz (hasta 8 episodios a la vez) y guardado único; Calidad y ciclo encadenados.
7. **Sin cambios:** reparto con voces Gemini diseñadas (nunca edge-tts), Neo = Johnny, gasto de ElevenLabs inalterado, Calidad ≥ 90, ningún episodio sin vídeo real se publica.
- Vídeo real de la casa: nunca personas identificables, marcas ni direcciones reconocibles.

## 11. Adaptación por red (el mismo episodio, empaquetado para cada red)
Cada red premia cosas distintas. El episodio (guion, render y patrón del §6) es el mismo para todas; lo que cambia por red es cómo se presenta: título, texto en pantalla, descripción, comentario fijado, lista y orden. Se estudia y se cierra una red cada vez. Hecho: las cuatro redes, YouTube, Instagram, Facebook y TikTok (27/11/2026). Cada red, sus reglas.

### 11.1 YouTube Shorts (estudio del 27/11/2026)
**Lo que dicen nuestros datos** (canal @neogestlab, 60 vídeos, 216 suscriptores, vistas leídas el 27/11):
- Lo que más funcionó: «Parte 2» de una historia (1,1 K y 1 K), el Short con la coletilla de la serie y emoji en el título (1.061), «La reunión rápida que no lo fue» (901), «¿Quién paga las botellas rotas?» (586) y «Cobrar por respirar: el cuñado lo defiende» (500).
- Lo que no funcionó: los títulos de anuncio con pregunta sobre un producto («¿Apuntas el stock en una libreta?», «¿Y si tu teléfono se cogiera solo?», «¿Cuántas llamadas pierdes al día?»): 0-4 vistas. Los episodios de barrio recientes con título descriptivo y sin emoji: 32-133 vistas.
- La duración no explica la diferencia: «botellas rotas» (63 s, 586 vistas) y «El domingo que nadie cobra» (64 s, 79 vistas) duran lo mismo. Lo que cambia es el título y lo claro que es el conflicto.
- Nadie comenta: 0 comentarios y 1-8 me gusta por Short. YouTube no recibe ninguna señal de que el vídeo interese.

**Lo que hacen los virales del nicho** (humor de autónomos, curro y vida cotidiana en España):
- Nachter (6,55 M suscriptores): «Ventajas de ser autónomo en España 🫠🤣» tiene 411 K vistas, 12 K me gusta y 246 comentarios con 8 s de duración. «Autónomos en la cena de empresa 🍽🤣» tiene 367 K vistas y 30 K me gusta con 35 s. Otros del mismo estilo («Cuando te tomas vacaciones pero eres autónomo», «Autónomos vs políticos») tienen entre 183 K y 217 K. Su serie numerada «Millennial en el año 2060 · Capítulo 8» tiene 1,6 M.
- Los cuatro rasgos que comparten:
  1. **El título nombra a un colectivo que se reconoce** (autónomos, el cuñado, la madre, el que paga a 90 días) y una situación. Quien es de ese colectivo lo comenta y lo comparte.
  2. **El título va escrito en el vídeo, fijo arriba, desde el primer fotograma hasta el último.** Quien entra a mitad sabe al momento de qué va.
  3. **El título y el vídeo son irónicos**: dicen «ventajas» y enseñan lo contrario. Termina en seco, sin explicaciones, y vuelve a empezar (bucle).
  4. **Las series van numeradas** («Capítulo 9»). En nuestro canal, «Parte 2» también es lo que más se vio.
- Los Shorts genéricos de «humor con IA» del mismo nicho se quedan en 300-1.200 vistas: poner «IA» en el título no atrae a nadie. Lo que atrae es la situación de la gente.

**Reglas para YouTube (las cumple quien rellena el bloque `youtube` de `post.json` y quien publica):**
1. **Título** de 45 caracteres como mucho, más « #Shorts». La fórmula es: colectivo o personaje que se reconoce + situación + 1 o 2 emojis (🫠🤣, 😂, 💀, 🍽…). Moldes que valen:
   - «Cuando eres autónomo y…»
   - «Ventajas de [ser X / tener un cuñado así]»
   - «[X] en [la cena / la reunión / el grupo de la familia]»
   - «[X] ANTES vs AHORA»
   - «El cuñado que…»
   - Si el episodio sigue a otro: «… · Parte N».
   
   Prohibido:
   - las preguntas de anuncio sobre un producto;
   - «IA», «Neogest», «app» o el nombre de una función en el título;
   - los nombres de los personajes en el título (nadie los conoce todavía), salvo «el cuñado» o «la vecina» como tipo de persona;
   - los títulos de más de 60 caracteres.
2. **Texto fijo en pantalla**: el título (sin el emoji ni #Shorts) va escrito arriba, en grande y legible, durante todo el vídeo y no solo en el plano de la casa (campo `titulo_fijo` del episodio, que el montaje pinta en todas las escenas). No puede tapar las caras ni los subtítulos.
3. **Ironía en el gancho**: el título promete lo contrario de lo que pasa, o pone en duda algo que el público ya vive. El remate de Neo contesta de verdad a esa promesa.
4. **Comentarios**:
   - El comentario fijado de YouTube es SIEMPRE una pregunta que se contesta con una cifra o con una experiencia propia («¿A ti cuántos días te pagan? Una cifra.», «¿Quién es el cuñado de tu familia? Etiquétalo.»). Nunca un enlace ni una venta.
   - Se contestan en la primera hora todos los comentarios de YouTube (`comunidad.yml`).
5. **Descripción**:
   - Primera línea: la situación en una frase con el colectivo («Para todos los que alguna vez han…»).
   - Segunda línea: «Más episodios de El Jambo que sabe 👉 lista de la serie».
   - Después, «Todo un mundo de apps, hecho para ti.» (`https://neogestlab.com/?src=youtube`), «Web: neogestlab.com» y «By Neogest Lab». (22-12-2026, orden del dueño: se retira "Pide tu prueba gratuita" de todos los sitios)
   - Como mucho 3 hashtags: #humor, el del colectivo (#autonomos, #cuñados, #vecinos…) y #shorts.
6. **Serie y orden**:
   - Cada episodio entra en la lista de reproducción «El Jambo que sabe», en orden.
   - Cuando un episodio continúa otro, el anterior lleva como «vídeo relacionado» el siguiente. Así quien termina uno pasa al otro.
   - Las historias que dan para más se cortan en partes («Parte 1 / Parte 2»): es lo que mejor nos ha funcionado en YouTube.
7. **Duración (aprobado por el dueño el 27/11/2026)**: el episodio es de 40-50 s desde el 24/12/2026 (antes 45-70) en todas las redes. Además, en YouTube se prueba una **versión corta de 20-35 s en 1 de cada 5 episodios**: con la misma apertura en frío del §6, 3 golpes, el remate de Neo y la promo de 3 s. Funciona así:
   - `post.json` lleva `"youtube": {"corto": true}`. La versión corta es la misma que se hace para TikTok en todos los episodios (§11.4).
   - Ese segundo render es el que se sube a YouTube; Instagram, Facebook y TikTok publican el largo.
   - A los 7 días se comparan en `equipo/virales_semana.md` las vistas, los me gusta y los comentarios de los cortos con la media de los largos de la misma semana.
   - Si los cortos ganan dos semanas seguidas, YouTube pasa a publicar solo versiones cortas. Si pierden, se retira la prueba. En los dos casos se anota aquí.
8. **Medir**: cada semana, por Short de YouTube, las vistas, los me gusta, los comentarios y qué molde de título llevaba (`equipo/virales_semana.md`). El molde que pierde dos semanas seguidas se retira de esta lista.

### 11.2 Instagram Reels (estudio del 27/11/2026)
**Lo que dicen nuestros datos** (insights de @neogestlab vía Buzzfy, leídos el 27/11):
- **Lo que mejor funcionó**:
  - «Parte 2: el cliente que paga a 90 días. La ley dice 60.»: 1.389 vistas, 1.101 cuentas alcanzadas y un 29,5 % de gente que se va en los primeros segundos (en adelante, «salidas»).
  - «Parte 2: le diste el bar entero a la IA…»: 710 vistas y 22,2 % de salidas.
  
  Los dos abrían directamente en el conflicto, con la frase del lío en pantalla desde el primer fotograma.
- **El formato de barrio actual**, que abre con 1,6 s de la casa por fuera:
  - «El vecino que no devuelve el taladro»: 134 vistas y 70 % de salidas.
  - «El perro del vecino»: 130 vistas y 80 % de salidas.
  - «Cobrar por respirar»: 48 vistas y 57 % de salidas.
  - Los dos últimos episodios: 8-11 vistas y 100 % de salidas.
  
  Quien llega desde Explorar ve una casa, no un lío, y se va. Instagram deja de enseñar el reel.
- **Las promos con pregunta de producto** («¿Apuntas el stock…?», «¿Y si tu teléfono…?»): 9-13 vistas y 62-75 % de salidas.
- **En toda la cuenta**: 0 comentarios y casi 0 veces compartido. Nadie lo manda a nadie, que es justo lo que Instagram premia.

**Lo que hacen los virales del nicho** (biblioteca de Buzzfy, sketches de humor sobre jefes, clientes y vida cotidiana):
- **Sketches con actores**:
  - «Cuando llega la jefa» (@zeebra.chile): 64 K vistas, 14 s.
  - «EL CLIENTE QUE LE HICISTE FRENOS DICE QUE AHORA NO ARRANCA» (@avalos.racing): 36 K vistas, 29 s, 176 veces compartido y una pregunta para comentar.
  - «El paciente más tranquilo de España» (@xavi.rigau): 16,8 K vistas, 40 s.
  
  En los tres, el texto en pantalla del primer fotograma ES la situación («Cuando…», en mayúsculas o en grande) y la primera frase dicha ya está en mitad del lío.
- **Sketches animados con IA sobre la vida de casa** (familia, vecinos, el marido que ronca, el que se pasa el día en el móvil): 18 K, 57 K y 223 K vistas con 14-32 s. Son gags visuales que se entienden sin sonido y se comparten mucho (294 veces el de 223 K).
- **Reglas del Playbook de Buzzfy** (531 K cuentas, cada una comparada consigo misma):
  1. Si en los 3 primeros segundos se va menos del 30 %, el reel despega 1 de cada 3 veces; lo normal es que se vaya el 57 %.
  2. Los que despegan se comparten 1 vez por cada 8 me gusta.
  3. El reel que se publica justo después de uno que despega tiene 1,8 veces más opciones de despegar también.
  4. Subtítulos quemados.
  5. Como mucho 5 hashtags.
  6. Sábado y domingo rinden un 10 % más.

**Reglas para Instagram:**
1. **Texto del primer fotograma**:
   - Grande y con la situación, al estilo «Cuando…»: «CUANDO TU JEFA FICHA POR DOS», «EL VECINO QUE NO DEVUELVE EL TALADRO»…
   - Como mucho 10 palabras. Se queda fijo durante todo el reel: es el mismo `titulo_fijo` de §11.1, sin emoji.
   - Prohibido abrir con una pregunta de producto.
2. **Apertura en el lío (aprobado por el dueño el 27/11 noche, para TODOS los episodios y todas las redes)**:
   - El vídeo arranca en la escena del gancho, con la frase más fuerte del conflicto en los 2 primeros segundos y el texto del punto 1 en pantalla.
   - La casa por fuera va después, sin texto, como cabecera.
   - No hay plano de casa al cierre.
   - Está en el §6.
3. **Hecho para mandarlo**: cada episodio tiene un «a quién se lo mandas» evidente (la jefa, el cuñado, el vecino, el que paga tarde). La primera línea del texto lo dice: «Mándaselo a tu cuñado, el que lo sabe todo».
4. **Texto del post (caption)**:
   - Línea 1: la situación con el colectivo, la misma idea que el texto en pantalla.
   - Línea 2: a quién mandárselo.
   - Línea 3: la pregunta para comentar, que se contesta con una cifra o con una palabra.
   - Línea 4 (desde el 04/12/2026): «Siguiente: …» (campo `avance_siguiente`) y «Sigue @neogestlab para no perdértelo»: la petición de seguir.
   - Después, «Todo un mundo de apps, hecho para ti.» y los avisos de IA y ficción.
   - Nunca la palabra «Moraleja» (tampoco en el texto del post, igual que en el vídeo, §3).
   - Nunca el reparto entero («Rosa, Felipe, Sindy, Jambo…»): nadie lo conoce y le quita sitio al gancho.
   - 3-5 hashtags: #humor o #humornegro, el del colectivo (#autonomos, #cuñados, #vecinos, #hosteleria…) y #serieeljambo.
5. **Reel que despega**: si un reel supera el doble de la mediana de vistas de la cuenta, en las 24-48 h siguientes se publica su «Parte 2» o un episodio del mismo tema. Es la regla de las rachas, y aquí ya funcionó con «Parte 2».
6. **Segunda vida**: «Parte 2: el cliente que paga a 90 días» (1.389 vistas) y «Parte 2: el bar» (710) se rehacen con el reparto vigente y el mismo arranque, como episodios nuevos. El vídeo viejo no se vuelve a subir: lleva el reparto retirado.
7. **Comentarios**: se contestan todos en la primera hora y se fija el que tenga más gracia. Si nadie comenta en 1 h, el comentario fijado de la cuenta repite la pregunta con un ejemplo propio («Yo empiezo: 120 días»).
8. **Medir**: cada semana, por reel, las salidas, las veces compartido, los comentarios y qué texto llevaba en el primer fotograma (`equipo/virales_semana.md`).

### 11.3 Facebook Reels (estudio del 27/11/2026)
**Lo que dicen nuestros datos** (página Neogest Lab, leídos el 27/11):
- **Últimos 28 días**: 972 visualizaciones en toda la página, 30 interacciones y 49 seguidores.
- **Por reel**: casi todos los episodios y promos se quedan entre 0 y 6 visualizaciones. Las únicas excepciones son el reel de marca «Nueva imagen, la misma misión» (269) y dos reels con 243.
- **Estado de la página**: correcto, sin restricciones. El problema no es un castigo, es que Facebook no ve motivo para recomendar.
- **Volumen**: hoy se suben hasta 12 reels al día más los atrasos (`herramientas/atrasos.py`, orden del 12/11 «subir de forma masiva»). Con tan poco alcance total, cada reel nuevo se reparte las mismas pocas visualizaciones.

**Lo que dice Meta** (anuncio «Rewarding Original Creators on Facebook», marzo de 2026, y su guía de contenido):
- Facebook da prioridad en el Feed y en Reels al contenido original, el que produce la propia página, y le baja el alcance al contenido sin originalidad.
- Meta saca una huella de cada vídeo y apunta qué cuenta lo subió primero.
- Se considera sin originalidad volver a subir algo sin cambios de valor (poner bordes, subtítulos o cambiar la velocidad no cuenta como cambio).
- Las cuentas que lo hacen a menudo pueden quedar fuera de las recomendaciones.
- Nuestros episodios son nuestros y originales; lo que hay que cuidar es no subir dos veces el mismo vídeo ni copias con cambios mínimos.

**Reglas para Facebook:**
1. **Mismo episodio, misma apertura en frío** (§6) y mismo `titulo_fijo` en pantalla. Se sube el archivo del render propio, nunca una copia descargada de Instagram (que lleva marca de agua).
2. **Una sola subida por vídeo**: un mismo vídeo no se sube dos veces a Facebook, ni como reel ni como vídeo del Feed ni desde atrasos. Si hay que repetir un tema, se hace un episodio nuevo.
3. **Texto del post para el público de Facebook** (más adulto, comparte por WhatsApp y Messenger):
   - Línea 1: la situación con el colectivo, igual que en Instagram.
   - Línea 2: «Compártelo con [quien sea] 😂».
   - Línea 3: la pregunta que se contesta con una cifra o con una experiencia.
   - Sin la palabra «Moraleja» ni el reparto entero. Como mucho 3 hashtags.
4. **El enlace a neogestlab.com va en el primer comentario de la página, no en el texto del post.** Así el post se ve como contenido y no como anuncio. Lo publica `facebook.py` nada más salir el reel. Se compara durante 2 semanas el alcance con enlace en el texto y sin él.
5. **Comentarios**: se contestan todos en la primera hora (`comunidad.yml`). Una conversación en los comentarios es la señal que más empuja a un reel en Facebook. Además, los que comparte el propio dueño desde su perfil personal (David Marín) cuentan como reparto real: 1 o 2 por semana, los mejores.
6. **Volumen (aprobado por el dueño el 27/11 noche)**: **4 reels al día como mucho en Facebook, en total** (los del ciclo y los atrasos juntos).
   - Está en el código: `MAX_POR_CANAL` de `herramientas/atrasos.py` y el tope de `publicar_en_facebook` en `publicar_gh.py`. Lo que pasa del tope se marca como «omitido» y no se sube.
   - Durante 2 semanas se comparan las visualizaciones medias por reel con las 2 semanas anteriores.
7. **Reel de marca**: el único formato que ha pasado de 200 visualizaciones en Facebook es el de imagen de marca. Se publica uno al mes, con novedades reales de Neogest Lab, nunca inventadas.
8. **Medir**: cada semana, por reel de Facebook, las visualizaciones, el tiempo medio, las interacciones, las veces compartido y si llevaba enlace en el texto (`equipo/virales_semana.md`).

### 11.4 TikTok (estudio del 27/11/2026)
**Lo que dicen nuestros datos** (@neogestlab vía Zernio: 51 publicaciones desde el 1/11, leídas el 27/11):
- TikTok ya reparte. Cada vídeo público recibe su primera tanda de unas **150-230 visualizaciones**, pero ninguno pasa de ahí: 0 veces compartido, 0 comentarios y 0-2 me gusta.
- Lo que decide si pasa a la siguiente tanda es cuánto se ve, y ahí la duración lo explica todo:

| Duración del vídeo | % que lo ve entero | Tiempo medio visto |
|---|---|---|
| 18-19 s («Las 23:47…», «Por quinta vez, un huésped…») | 6,6-6,8 % | 5,4-12,9 s |
| 22-28 s | 2,5-4,7 % | 3,1-5 s |
| 31-34 s (promos de apps) | 0-2,5 % | 1,8-9,7 s |
| 63-64 s (episodios de barrio) | 0-0,5 % | 3,1-4,6 s |

- Los últimos episodios largos van a menos: 154, 64 y 33 visualizaciones.

**Reglas para TikTok:**
1. **En TikTok va siempre la versión corta**: 25 s como mucho, mejor entre 15 y 20.
   - Lleva la apertura en frío del §6 con su `titulo_fijo`, 2-3 golpes y el remate de Neo.
   - Sin promo de 3 s al final: la marca va en la marca de agua. Cada segundo de más resta gente que lo ve entero.
   - Se hace para TODOS los episodios (son las mismas voces con menos escenas) y su URL pública va en `post.json` → `"tiktok": {"video_corto": "https://…"}`.
   - `herramientas/redes_zernio.py` ya la usa sola si existe. Si no existe, TikTok publica la larga como hasta ahora: es la peor opción, pero no se para la publicación.
   - Es la misma versión corta de YouTube (§11.1, punto 7).
2. **Primera línea del texto = el `titulo_fijo` con las palabras que la gente busca** («autónomo», «cuñado», «factura de la luz», «vecino», «casero»…). En TikTok se busca como en Google y esa línea es lo que lee el buscador. Después:
   - a quién mandárselo;
   - la pregunta que se contesta con una cifra;
   - el aviso de IA y de ficción.
   
   El texto se limpia solo (`texto_tiktok` en `redes_zernio.py`): sin la palabra «Moraleja» ni el reparto entero. Hashtags: los 5 de `equipo/zernio/config.json`.
3. **Etiqueta de IA**: siempre la oficial de TikTok («Generado por IA») y el aviso en el texto. Ya lo hace la publicación.
4. **Comentarios**: contestar en la primera hora, con las herramientas de comentarios de Zernio. Pendiente: añadir TikTok a `comunidad_api.py`, que hoy solo lleva Facebook y YouTube.
5. **Promos de apps en TikTok**: también cortas, de 20 s como mucho, con la diferencia de la app en el primer segundo. Las de 31-34 s de ahora se pierden en el segundo 2.
6. **Medir**: cada semana, por vídeo de TikTok (analítica de Zernio), la duración, el % que lo ve entero, el tiempo medio visto, las veces compartido y si era la versión corta (`equipo/virales_semana.md`). El objetivo es pasar del 7 % que lo ve entero; el vídeo que lo supere pide su «Parte 2» en 24-48 h.

## 12. Bucle viral y de monetización (orden del dueño 27/11/2026 noche: «hasta que den con la clave de lo que funciona realmente y puede monetizar»)
El sistema trabaja en un solo bucle, cada semana, hasta encontrar la fórmula que crece **y** trae dinero. Nadie da nada por cierto sin cifras.

**Cómo se puede ganar dinero hoy** (requisitos leídos el 27/11/2026 en fuentes oficiales o publicadas; hay que volver a comprobarlos antes de usarlos):
- **Negocio propio (la vía real a corto plazo)**: los vídeos llevan a neogestlab.com (Gestión Integral 7D, las apps y webs a medida). La métrica que manda es la de la DIRECTIVA §9: altas en prueba. Hoy el embudo está en 0 € y 0 solicitudes (`equipo/monetizacion.md`).
- **YouTube (Programa de Partners)**: hoy pide 1.000 suscriptores y 4.000 horas de visualización en 12 meses, o 1.000 suscriptores y 10 millones de visualizaciones de Shorts en 90 días. Desde el 1/2/2027, los nuevos necesitan 8.000 horas o 20 millones de visualizaciones de Shorts. Hay un nivel previo de 500 suscriptores para la financiación de fans. Tenemos 216 suscriptores.
- **TikTok (Programa de Recompensas para Creadores)**: 10.000 seguidores, 100.000 visualizaciones en los últimos 30 días, y solo cobran los vídeos de 1 minuto o más. Hoy estamos lejos. Cuando la cuenta pase de 5.000 seguidores, se prueba una versión de más de 1 minuto para TikTok, sin tocar la regla de la versión corta del §11.4 hasta entonces.
- **Facebook**: la página vuelve a ser de tipo «Creador» (27/11) para tener las herramientas de monetización. Los requisitos se leen en el panel para creadores antes de dar ninguna cifra.

**El bucle semanal (reglas; las cifras salen de `estadisticas.json` y `equipo/virales_semana.md`)**:
1. Se estudian vídeos que monetizan y por qué ganan dinero (`equipo/monetizan.md`, máx. ~120 líneas, lo nuevo arriba): de cada caso, formato, duración, gancho, frecuencia, cómo lleva al dinero (programa, patrocinio, enlace, oferta, directo) y sus cifras públicas. Se propone **1 fórmula «clonar y mejorar»** que encaje en la biblia: se copia la estructura, nunca el contenido, la voz ni los personajes de nadie.
2. Al menos 1 de cada 5 episodios aplica la fórmula de la semana (en `por_que_funcionara` se cita el caso de `monetizan.md`).
3. Se mide por red con las reglas del §11 (salidas o % visto entero, compartidos, comentarios, clics con `src`, solicitudes). Un patrón queda **CONFIRMADO** cuando 3 piezas o más que lo usan superan el doble de la mediana de su red y **DESCARTADO** cuando 3 o más se quedan por debajo.
4. Lo CONFIRMADO entra en el §11 de esta biblia como regla, sustituyendo a la anterior, y lo DESCARTADO sale. Un experimento nuevo por semana, con su regla de decisión escrita antes de ver el dato.
5. Cuando una fórmula mueva el embudo (clics con `src` o solicitudes), tiene prioridad sobre la que solo da visualizaciones.

**Jerarquía de fuentes (para que no haya conflictos de información)**:
1. Orden del dueño.
2. `equipo/DIRECTIVA_VIGENTE.md`.
3. Esta biblia (formato del episodio y reglas por red, §6 y §11).
4. `equipo/roles/*.md` (solo prompts de API).

Todo lo demás (`virales_semana.md`, `monetizan.md`, `tecnicas_virales.md`, `formulas_ganadoras_ia.md`, `modelos_ganadores.md`, `aprendizajes.md`…) son **datos y propuestas, no reglas**: si algo de ahí contradice a los de arriba, manda lo de arriba, y se corrige en el sitio.

## 10. Anexo: cifras verificadas (solo para el episodio de trabajo de cada tanda; confirmar la fuente antes de reutilizar)
| Cifra | Dato | Fuente leída | Matiz |
|---|---|---|---|
| Horas extra no pagadas | 2,5 millones de horas a la semana en el 1T 2026; el 42 % de las horas extra no se cobra (5,89 M semanales, 3,38 M pagadas) | El Español, 26/05/2026, citando la EPA del INE | Confirmar en ine.es. Cifras en euros y empleos del mismo texto son estimaciones de UGT/CCOO sin metodología: no usarlas. |
| Administración en pymes | El 55 % de las empresas cree que las tareas administrativas le quitan tiempo para lo estratégico | Forbes España 22/04/2026, informe Qonto + IO Investigación | Lo encarga una fintech: decir siempre «según un informe de Qonto». |
| Plazo legal de pago | 30 días por defecto y, por pacto entre empresas, nunca más de 60 días naturales | BOE, Ley 3/2004 art. 4 | Información general, no asesoramiento legal. |
| Registro de jornada | Obligatorio para todas las empresas desde el 12/05/2019 | Estatuto de los Trabajadores, art. 34.9, Real Decreto-ley 8/2019 | Información general, no asesoramiento legal. |

## 13. Personalidades y orígenes (v7, orden del dueño 30/11/2026)
> **DEROGADO 27/12**: coletillas y reparto obligatorio. El carácter de cada personaje sigue valiendo.
Objetivo: que el espectador QUIERA a los personajes y cada uno tenga un favorito. Cada personaje reacciona distinto ante el MISMO problema (ejemplo: «sube el recibo»). Los orígenes completos y su revelación gradual están en `equipo/personajes/<nombre>.md` (versión corta ≤ 120 palabras y larga). Se suelta un trozo por capítulo (réplica o flashback de 3-5 s, campo `origen_revelado`). Sin tragedias reales, sin colectivos, sin sustancias.
**Rosa Melano:** manda su identidad vigente de `equipo/personajes/rosa.md` (10-12-2026) sobre su columna de esta tabla, que se rehará cuando el dueño cierre el reparto.

| | Rosa Melano | Felipe Lotas | Sindy Entes | Concha Quetón | Jambo, «el Pintas» | Neo |
|---|---|---|---|---|---|---|
| Deseo | que la admiren sin pagar | que alguien le diga «tenías razón» | decir una verdad sin que la corten | calor y compañía | un negocio que no falle y que le inviten sin pedir | un «gracias» sin petición detrás |
| Miedo | que se note que no sabe y quedar mal ante el bloque | quedarse sin público y sin plan en Nochevieja | quedarse sin su gente | que le suban la calefacción y no poder pagarla | que le pidan cuentas de golpe | que le pidan algo sin datos |
| Defecto adorable | no reconoce un error, lo convierte en «estrategia» | se cree primero a sí mismo | llega dos segundos tarde con su verdad | promete pagar y lo cumple, tarde | devuelve siempre algo y se pone colorado | literal: no entiende la ironía |
| Ante «sube el recibo» | busca un culpable y le descuenta | lo ha visto en un vídeo y sentencia | lo dice: «es que nos lo suben porque podemos» | tiembla y lo deja para la semana que viene | pide a todos «un empujoncito» | lee el recibo y cuenta en voz baja |
| Chincha a | a Felipe y al Pintas | a Rosa (desde lejos) y a Concha | a Rosa y a Felipe | al Pintas (los dos deben) | a todos (sabe sus deudas) | a Felipe, con datos |
| Vulnerabilidad | hace cuentas de madrugada con el móvil bajo la manta | llama a su madre y cuelga sin hablar | si la mandan callar de verdad, se calla una tarde entera | habla con su bolsa de agua caliente | devuelve una naranja si le dan algo | su batería marca siempre el catorce por ciento |
| Espectador que se identifica | la madre agobiada que lleva toda la casa | el cuñado (y quien lo sufre) | la amiga que dice lo que todos piensan | el que paga a noventa días, o a «la semana que viene» | el que siempre pide un favor, o el amigo al que se lo piden | el que lo apunta todo en una hoja de cálculo |
| Gancho de favorito | «¿Eres de los que mandan o de los que se escaquean?» | «¿Quién es el cuñado de tu familia?» | «¿Te atreves a decirlo a la cara?» | «¿Cuántos días tardas tú en pagar?» | «¿Quién es el Pintas de tu grupo?» | «¿A quién le dirías que lo resuelva?» |

**Coletillas (banco; uso según el §5 v8: solo si son el chiste, máximo la del Pintas y dos más por episodio).** No se repite la de los últimos episodios. El banco se puede ampliar con otras igual de buenas (`coletillas` aceptadas = cualquiera que salga en la réplica, pero no la reciente).
- **Rosa**: fija «¡Cómeme los huevos!» (orden del dueño, 10-12-2026).
- **Felipe**: «Lo vi en Tok Tok.» (coletilla fija desde el 10/12/2026; sustituye a «de buena tinta» y a «Eso lo vi yo en un vídeo») · «Con todo el respeto: no.» · Banco: «Fíate de mí, tengo estudios de oído.» · «Yo ya lo sabía, pero llegué tarde.» · «Esto con una charla se arregla.» · «Lo digo por experiencia ajena.»
- **Sindy**: «Te lo digo a la cara, que es gratis.» · «Lo digo bajito y lo oye el bloque.» · «Con tres dientes veo más que tú con treinta.» · Banco: «Verdad como un templo, sin techo.» · «Yo es que no sé callarme: me sale el repuesto.» · «Que alguien lo diga: ya lo digo yo.»
- **Concha**: fija «Eso lo arreglamos la semana que viene.» + nuevas: «Tengo los dedos como mandos de tele: no responden.» · «Hasta mis deudas se me han quedado heladas.» · «Si me abrigo más, ya no te pago.» · Banco: «Ramón dice que sí.» · «Me estoy quedando sin dedos, pero te pago.»
- **Jambo**: fija «Dame algo, por mis hijos.» (remate de sus peticiones) + nuevas: «Eso es un préstamo a largo plazo, tronco.» · «Yo no pido, doy la oportunidad.» · «Yo te avalo… tú pagas.» · Banco: «Mañana te lo devuelvo, ya sabes qué mañana.» · «Esto lo hablamos, colega, sin papeles.» · «Pregunta barata, respuesta cara.»
- **Neo**: «Dato: …» · «Lo he comprobado dos veces, por si acaso.» · «Queda resuelto. Queda también anotado.» · Banco: «Procedo con calma.» · «Sin datos suficientes.» (la reserva para la pregunta existencial) · «Lo apunto, pero no opino.»
Cada réplica debe poder decirla solo ese personaje; un chiste que funciona igual en boca de otro, se reescribe.

## 14. La pregunta existencial de Sindy (v7)
> **DEROGADO 27/12** como requisito de los capítulos nuevos (formato HISTORIA; ver «Lo que manda hoy»).
> **Sustituida el 10/12/2026 por orden del dueño** (pilotos aprobados): el golpe final ya no es de Sindy. Lo hace el **Jambo** con una pregunta sin sentido pero original y **Neo responde «Sin créditos de uso.»** (§6 punto 7; el generador y el validador ya están adaptados, campo `pregunta_final`). Lo que sigue describe el formato antiguo y se aplica solo a lo ya publicado y a su rescate de guion.
- La adopta SINDY ENTES, la única que dice verdades sin filtro. Va como GOLPE FINAL: tras el remate de Neo y la enseñanza, antes de la promo de 3 s (≈ 4-6 s, el episodio no pasa de 70 s). Sindy (plano medio) la dice; Neo responde en seco que esa no la resuelve: «Sin datos suficientes.» o una variante («Esa no la resuelvo.», «No hay datos para esa.»).
- Es el cebo del comentario fijado: el comentario fijado de todas las redes es la pregunta + «¿Quién es tu favorito?».
- Reglas: absurda, ligera, lógica en apariencia, enlazada con el tema si se puede; ≤ 25 palabras (con la excepción del dueño: la del gato y la tostada); sin muerte, religión, política ni colectivos; nunca repetida. Se elige una libre de `equipo/preguntas_existenciales.json` (el Guionista la marca) o se inventa una nueva del mismo estilo.
- Campo del guion antiguo: `pregunta_existencial: {"id", "texto", "respuesta_neo"}` (los guiones nuevos usan `pregunta_final`, §6 punto 7; el banco `preguntas_existenciales.json` sigue marcando las preguntas ya usadas).

## 15. Capítulos y continuidad (v7)
> **DEROGADO 27/12** como requisito de los capítulos nuevos (formato HISTORIA; ver «Lo que manda hoy»).
- Cada episodio es un «Capítulo N» (`capitulo`, número continuo desde el primero de la Temporada 2) con `titulo_capitulo` (≤ 6 palabras, gracioso, tipo título de sitcom: «Rosa manda aquí»). El render pinta el título al inicio y el número, discreto, en pantalla. Los episodios anteriores son la Temporada 1 y no llevan número.
- Memoria viva (`equipo/memoria_serie.json` + resumen de episodios): deudas (el Pintas debe a todos; Concha, a todos con plazo), rencores (Rosa y el café de Concha), normas de Rosa (el termostato en diecisiete), objetos recurrentes (la regla de cocina de Rosa, Ramón la bolsa de Concha, el piloto de batería de Neo). Cada episodio recoge al menos uno con un detalle concreto (`recuerdo`) y deja uno nuevo (`memoria_nueva`).
- Arco de temporada ligado al calendario real, con el orden de encadenado fijado en `equipo/arco_diciembre.md`: diciembre = frío y factura de calefacción, compras de Navidad y paquetes, cena de empresa y de familia, Lotería del 22/12, Nochebuena y Nochevieja; enero = Reyes, devoluciones, rebajas y la cuesta.
- «Parte 2»: lo que mejor funcionó en YouTube e Instagram. Las tramas largas (el décimo, la cena) se cortan en partes: el capítulo siguiente arranca con el objeto o la deuda del anterior. Cliffhanger: 1 de cada 3 capítulos cierra con el problema del siguiente ya abierto.
- Cierre con `avance_siguiente` (6-14 palabras): enseña un trozo del próximo capítulo («Siguiente: …»). Los capítulos 1 a 6 presentan, en orden, a Rosa, Felipe, Sindy, el Pintas, Concha y Neo con la casa.

## 16. Actualidad y casos reales (v7)
> **DEROGADO 27/12** como requisito de los capítulos nuevos (formato HISTORIA; ver «Lo que manda hoy»).
- Cada episodio adapta un `caso_real` de `equipo/casos_reales.md` (o uno nuevo con fuente comprobada), ANONIMIZADO: `tipo_fuente` (por ejemplo, «nota de prensa de una asociación de consumidores») + `resumen` de una frase. Sin nombres de personas, empresas, partidos ni tragedias; sin datos inventados; cifras solo si están en el caso y como estimación de la fuente. La situación real se convierte en un lío de la casa; Neo lo resuelve con algo que una IA hace de verdad.
- Se priorizan problemas del día a día con calendario: facturas de luz y gas en invierno, cita previa, suscripciones, paquetes y estafas por mensaje, comunidad de vecinos, rebajas y devoluciones, Lotería, cenas y reparto de gastos.

## 17. Prueba de la explicación, humor y risas (v7)
> **DEROGADO 27/12** como requisito de los capítulos nuevos (formato HISTORIA; ver «Lo que manda hoy»).
- Cada golpe (gag y remate) lleva `por_que_hace_gracia`: 1 frase de 5-25 palabras que explica el chiste a alguien que no conoce la serie. Si el chiste necesita más, o necesita saber de capítulos anteriores, se reescribe o se quita. Se lee cada golpe en voz alta: si al quitarle la gracia solo queda una queja, se sube; si solo lo entiende quien ha visto toda la serie, fuera.
- Humor negro: al menos 2 golpes (`golpes_humor_negro`: escena, frase y `por_que_incomoda`), con el giro sembrado (`siembra`: palabra o cosa que aparece en el gancho o en los dos primeros golpes y vuelve en el golpe del giro).
- Risas: solo en los golpes que el guion marca con `risa: true` (1 a 3 por episodio, en golpes de gracia, nunca tras réplicas informativas ni en el gancho). El montaje las convierte en `risas`; Calidad comprueba que cada risa cae en un golpe marcado.

## 18. Oficio de comedia, segundo cero y actualidad (v8, orden del dueño 04/12/2026)
> **DEROGADO 27/12** como requisito de los capítulos nuevos (formato HISTORIA; ver «Lo que manda hoy»).
Órdenes literales: «mejora los guiones… no me parecen graciosos ni con enganche, estudia vídeos del mismo nicho de humor virales y copiamos y mejoramos» · «humor negro, que impacte, que tenga retención en el segundo cero» · «entiende qué retiene y por qué… y aplícalo en la biblia, guiones, etc.» · «no te fijes en los nuestros, ya que no son un buen ejemplo» · «incide en humor de temas actuales, la vivienda, la bipolaridad social, el auge de la ultraderecha, etc., pero todo desde el humor inteligente».

### 18.1 Diagnóstico
Los guiones cumplían una lista (cinco coletillas, frase de la serie, enseñanza, pregunta final) en 112 palabras y no quedaba sitio para un chiste. Calidad puntuaba la lista: un episodio sin un solo golpe de gracia sacó un 94. El detalle del estudio (qué tienen los vídeos de humor que se comparten y con qué datos) está en `equipo/manual_humor.md` §1.

### 18.2 La fórmula (resumen; el texto que manda es el manual §2)
1. Segundo cero: acusación o misterio con dinero, culpa o plazo, en 4-7 palabras («¡Sesenta euros! ¡El menú era de veinte!»). Nunca una queja suelta ni un saludo.
2. Un solo juego cómico por episodio; cada golpe lo sube.
3. Cada golpe es un chiste con mecanismo (lógica absurda defendida en serio, desvergüenza con nombre de estrategia, verdad que nadie quería oír, el que saca tajada, literalidad, regla de tres, comparación imposible, eufemismo traducido, recuperación) y la palabra que hace reír va al final.
4. Dos golpes de humor negro: frialdad de trámite ante algo que duele de verdad. Se ríe de quien abusa y de quien sentencia sin saber, jamás de quien lo sufre.
5. El giro cambia el culpable o de qué iba la pelea.
6. El remate de Neo es un dato en tres tiempos que deja a alguien en evidencia; prohibido el remate que informa o aconseja.
7. La enseñanza es un refrán de bar de 6-9 palabras que se mandaría por mensaje.
8. Prueba de la risa antes de gastar voz (manual §4).

### 18.3 Actualidad con humor inteligente
Temas que entran: vivienda y alquiler, la mesa partida en dos, los bulos y el señor que grita en vídeos, precios y facturas, estafas por mensaje. Se apunta a actitudes y negocios, nunca a siglas ni personas (§4). Casos reales nuevos: cr25 (habitaciones y alquiler), cr26 (cenas de Navidad y crispación), cr27 (redes, enfado y negocio).

### 18.4 Qué se cambió el 04/12/2026
- `equipo/manual_humor.md` (nuevo): estudio, fórmula, actualidad, prueba de la risa, ejemplos de antes y después, y cómo se mide.
- `herramientas/guionista_gemini.py`: el manual va al final del prompt (apartado Q, manda en cómo se escribe cada réplica); coletillas opcionales (máximo tres); cuatro rechazos nuevos del validador (§9.1).
- Reescritos con la fórmula los 9 episodios de la cola que aún no tenían vídeo (546, 554, 559, 560, 561, 562, 563, 568, 569); los que ya estaban renderizados (566, 567) no se tocaron.
- Borradores: los 10 que había en `pendientes/` pasaron a `descartados/` (sin chistes y con temas repetidos) y entraron 5 nuevos de actualidad: cap. 15 «Estudio exterior con vistas» (la terraza en alquiler), 16 «La mesa partida» (la cena en dos bandos), 17 «Socio del mes» (el gimnasio), 18 «El señor que grita» (el cuñado que «se ha informado» en vídeos) y 19 «Acogedor y luminoso» (el anuncio del piso).
- Los tres ejemplos de `equipo/guiones_gemini/ejemplos_v7/` (los usan las pruebas) son ahora guiones v8.
- Medición: tiempo medio visto y compartidos por cada 100 «me gusta» de los episodios v8 frente a los anteriores; si a los 10 episodios no mejora, se cambia la hipótesis y se apunta en el manual §6.

### 18.5 Imagen, risas, Calidad, recortes y reserva (04/12/2026, todo fusionado en main)
- **Segundo cero del render (PR 76 y 80):** el título fijo se lee desde el fotograma 0 (antes entraba con animación y no se veía) y el reparto ya está en cuadro con cara de susto; la primera frase arranca a 0,05 s. La casa por fuera va tras el primer golpe (PR 72), no pegada al gancho.
- **Risas (PR 76):** siguen saliendo de UNA sola grabación (no se añadió audio nuevo: falta buscar tomas con licencia verificada). Ahora hay 6 tomas distintas sacadas de ella (tramo y velocidad), nunca la misma dos veces seguidas, una segunda capa en remate y giro, entrada 150-300 ms después de la última palabra, cola con fundido y bajada al 15 % si llega la voz siguiente. Volumen contra la voz: remate −5 dB, giro −7,5 dB, resto −10 dB. Medido con voces sintéticas de prueba, no con las reales.
- **Dibujos (PR 76):** la cara sale del campo `emo` (los guiones nuevos no traían `a` y todo el reparto salía neutro). Reacciones nuevas: estirón y temblor al gritar, vena de enfado, respingo de susto, gota de sudor, mirada a cámara tras el golpe con risa. Neo sigue impasible.
- **Decorados (PR 76 y 80):** sombra de rincón y temperatura de luz según la hora en salon2, cocina2, portal y terraza; de noche, luz cálida de lámpara. Efecto sutil. Sin hacer: objetos y texturas nuevos, y los 3D.
- **Calidad y Autocrítica puntúan la risa (PR 73, estándar v12):** bloque V8 con peso real (risa 30 y gancho 20 de 100). Un guion generado desde el 04/12/2026 14:00 UTC con menos de dos risas con mecanismo o sin gancho en el segundo cero no pasa de 89. `calidad.json` añade `risas_detectadas` y `gancho_segundo_cero`. Recordar un episodio anterior y decir nombre y apellido se valoran, ya no se exigen. V6 queda en política de partidos; la sátira social se permite.
- **Recortes exprés (PR 77 y 79):** el recorte ya no es «Así empieza: …»; es la versión corta del episodio (gancho → golpe del giro → remate de Neo, 15-25 s) y acaba en el remate. Uniones solo en silencios, con fundido de 40 ms. Verificado con vídeo sintético, no con un episodio real.
- **Reserva (PR 78):** capítulos 20 a 27 en `pendientes/` (décimo de palabra, «mamá, soy yo», piso turístico, cita previa, el precio de antes, bulo reenviado, Neo y el trabajo, amigo invisible).
- **Cadena (PR 72 y 75):** comprobaciones de main en verde; la guardia mide cada guion con el tope de palabras de su versión; una pieza que el Creador arregla vuelve a pasar por Calidad.

### 18.6 Más crudo: segunda orden del 04/12/2026 (tarde)
Orden literal tras leer los guiones v8: «no me terminan de gustar, al leerlos no me produce gracia, pero han mejorado y se pueden mejorar; que coja coletillas de personajes famosos, que mientan como políticos, que roben como Hacienda, dale más actualidad, busca en noticias recientes, en bulos; hay que dar mensaje social, la gente se tiene que identificar con ellos, problemas sociales; tenemos que ser más crudos y realistas, todo desde la ironía, sin ofender».
- **Más crudo y real:** el lío es un problema social que duele hoy (no llegar a fin de mes, compartir piso a los cuarenta, el contrato de una semana, la lista de espera, el banco que cierra la oficina). Ironía seca, con voz de trámite.
- **Mienten como políticos:** al que pillan habla como en una rueda de prensa, con frases de manual que no son de nadie: «No me consta», «es una herencia recibida», «he creado una comisión: la presido yo», «eso está sacado de contexto». Nunca siglas ni personas (§4).
- **Roban como Hacienda:** Rosa administra la casa como una agencia tributaria: retención sobre el bocadillo, recargo de nocturnidad, embargo de la paga, «te sale a devolver, pero en junio».
- **Coletillas «de famoso»:** se copia el mecanismo (corta, rítmica, para decirla en el bar), no la frase literal de una serie, un anuncio o una persona real: da reclamaciones (YouTube ya bloqueó el episodio 550 por un audio) y la biblia veta personas reales. Coletillas propias que nacen aquí: Rosa «¡Cómeme los huevos!».
- **Actualidad y bulos:** cada guion parte de un bulo desmentido o de una noticia social de la semana, como caso real con fuente.
- **Mensaje social:** lo lleva la enseñanza final y apunta arriba (al que abusa, especula o miente), nunca al que lo sufre.
- Aplicado: 562 («Por eso los pobres duramos tanto», «No me consta ningún radiador. Y si existe, es una herencia recibida») y 561 (recargo de nocturnidad); capítulos 28 en adelante en `pendientes/` (ficheros `_v9_`) y manual §7.

### 18.7 Voces de ElevenLabs como reparto principal (orden del dueño 04/12/2026, noche)
Orden literal: «pasamos todo a Eleven de momento durante un mes»; «vamos a gastarlos hasta el día 14, no tiene que quedar un solo crédito»; «las voces elígelas tú en función de viralidad y pon a los agentes a trabajar». Hasta el 13/01/2027 (ampliado el 31/12/2026, revisable) cada capítulo nuevo va ENTERO con ElevenLabs, nunca mezclado con Gemini; Gemini es la reserva (capítulos con réplicas de Gemini ya aprobadas, o sin saldo de ElevenLabs). Voces elegidas por ficha y descripción, **sin que nadie las haya oído**:
- Rosa → Engracia (sassy, theatrical) · Felipe → Anselmo (blustery, comic) · Sindy → Candela (cheeky, sparkling) · el Pintas → voz diseñada «calle andaluza» (06/12/2026; antes Marcos Peralta) · Concha → Granny (cartoonish old lady) · Neo → Johnny (sin cambios) · promos → Martin (sin cambios). IDs y ajustes en `equipo/voz_gemini.json` → `eleven_principal`; implementación en `herramientas/reparto_eleven.py`. El campo `emo` de cada escena sube o baja estabilidad, estilo y velocidad de la voz; el Pintas conserva su ceceo y alargue (solo en el texto del TTS), habla más despacio y no se acelera. Si el dueño oye una voz y no la quiere, se cambia el ID en ese bloque (los capítulos ya hechos no se tocan).

- **Voz de Jambo, cambio del 06/12/2026 (orden del dueño: «la voz del Jambo no se entiende, tenemos que elegir otro modelo de voz»).** Marcos Peralta (`dncccyXjHgbGwM56DeeS`) se había elegido sin oírla y no se entendía. Se probaron cuatro voces de la biblioteca de ElevenLabs con la misma frase (Óscar Raspy and Relaxed, Pepe Joker, Damián, Gaspar) y el dueño las descartó todas («no me gustan»). Se diseñó una voz nueva en ElevenLabs con la descripción de la voz de calle (§8 y `jambo_voz_calle`: chaval de barrio de los ochenta, del sur, fina, nasal y quebrada, ceceo, lenta y pasota, sin teatro) y el dueño eligió la primera de tres: **«Jambo el Pintas - calle andaluza», `HkLdl9ncnnai8A5kJGcn`**, en vigor en `equipo/voz_gemini.json` → `eleven_principal.voces.jambo`. Los capítulos ya hechos no se tocan. Pendiente: pasarla por la prueba de Whisper (≤ 1 palabra sin pareja de cada 50 en `control_audio.py`) con cinco réplicas en el primer capítulo que la use; si no pasa, se rediseña antes de publicar (nunca se publica con voz ininteligible). Lección: las voces de biblioteca sin ceceo andaluz no encajan; las voces nuevas de Jambo se diseñan, no se eligen por ficha.
- **Voz de Jambo, cambio del 08/12/2026 (orden del dueño).** Voz creada por el dueño en la cuenta ElevenLabs darbishf: «Jambo versión final» (Español Andaluz, «más anciano en español»), ID **`2uar2a6UCD19RcUBbrlp`**, en vigor en `equipo/voz_gemini.json` → `eleven_principal.voces.jambo`. Sustituye a `HkLdl9ncnnai8A5kJGcn` (diseñada el 06/12 en ajreparcion; no existe en darbishf y daba «ElevenLabs 404»). Los IDs de voz son por cuenta: mientras la clave activa sea darbishf, funciona; si el job elige ajreparcion (renueva el 12/12), esa cuenta necesita la misma voz con su propio ID o la pieza espera (`espera_voz`). Carácter: voz de la calle de quien ha pasado una mala vida; muletilla «¡Qué pasa, loco!» / «¡Pero qué dices, loco!» repetida mucho (§5). Se pasa por la prueba de Whisper (`control_audio.py`) en el primer capítulo que la use.

## 19. «¿Sabías que?» (orden del dueño 10/12/2026; piloto C aprobado, programado en `cola/903_piloto_c_sabias_que_chicles`)
- Una publicación al día por canal (hueco de las 11:30): **historia curiosa y real que engancha**, para variar la serie. Cero invención: el dato se comprueba y la fuente va anotada en `post.json` (`_fuentes`).
- **Estructura (42-58 s):** el vídeo abre directamente con la frase «¿Sabías que…?» (gancho ≤ 3 s, título fijo desde el fotograma 0); la casa entra justo después (0,7 s); Neo da el dato con «Dato: …» (año, lugar, cifra); Felipe (con «Lo vi en Tok Tok») y Sindy reaccionan; los chistes son ficción y se distinguen del dato; remate de Neo, enseñanza de bar y el final de siempre (Jambo pregunta absurda + Neo «Sin créditos de uso.»).
- Piloto: el primer producto escaneado con código de barras fue un paquete de 10 chicles Wrigley's Juicy Fruit, el 26/06/1974 en un supermercado Marsh de Troy (Ohio), por 67 céntimos (GS1, Smithsonian, Supermarket News).
- **Generador (10/12/2026):** `python3 herramientas/guionista_gemini.py --formato sabias_que` (código en `herramientas/formato_serie.py`; lo lanza solo el workflow `guionista_gemini.yml` (paso «Pedir 1 «¿Sabías que?»», tras el del Jambo) en cada pasada del Reloj, pero el script solo genera **1 guion al día**: si hoy ya existe uno (en `pendientes/` o ya montado/descartado) o no queda ningún hecho verificado libre, termina limpio sin llamar a Gemini; sin hechos lo anota en `tablon.md` una vez al día). Cero invención garantizada por código:
  - **Banco de datos verificados** `equipo/sabias_que_hechos.json`: cada hecho trae `id`, `dato`, `estado: "verificado"`, `verificado_el` y **≥ 2 fuentes** con nombre. El Guionista escribe el guion SOLO sobre un hecho libre (sin `usado_en`) y lo marca como usado. **Sin hecho verificado libre no se genera pieza** y lo dice en `tablon.md`; el modelo nunca escribe las fuentes: el código las copia a `_fuentes` de `post.json`.
  - Validador: gancho «¿Sabías que…?» de ≤ 8 palabras como primera escena; Neo da el dato con «Dato: …» y **toda cifra que dice Neo (con letra o dígitos) tiene que estar en el hecho** (`cifras_permitidas`); Felipe dice «Lo vi en Tok Tok»; reaccionan Felipe y Sindy; 72-108 palabras de cuerpo (≈ 45-70 s con el final) y ≤ 125 con la pregunta final; un único remate de Neo y el cierre con moraleja de bar (6-9 palabras); 1-3 golpes con `risa`; `titular_post` («¿Sabías que …?», primera línea del post); `pregunta_final` Jambo + Neo «Sin créditos de uso.»; padre y cabra con las mismas reglas. Hasta 2 rondas de corrección con los motivos.
  - Montaje: `montar_episodio.py` crea `NNN_sabias_que_<slug>` (sin «jambo» en el nombre, como el piloto 903, para no pasar por los controles de capítulo/caso real del Jambo), re-valida contra el banco, fija `casa_pos: 1` y `casa_dur: 0.7`, programa en el **hueco de las 11:30** y escribe un `post.json` con la forma del 903 (`#sabiasque`, cierre «Todo un mundo de apps, hecho para ti.», comentario fijado con la pregunta del Jambo). El validador de autocrítica del Jambo no lo toca.
  - **Parrilla de huecos en el código (11/12/2026):** los Jambo van solo a los 4 huecos de Jambo (`montar_episodio.HUECOS` = 08:30, 16:30, 19:40, 21:30), el «¿Sabías que?» solo al 11:30 (`HUECOS_SABIAS_QUE`) y el 13:40 es de las promos; `reprogramar.py` elige el hueco según el formato de la pieza y conserva el orden relativo dentro de cada formato.
  - **Respaldo intacto:** si a las 11:30 no hay pieza «¿Sabías que?» aprobada, el siguiente Jambo aprobado ocupa el hueco. `relevo.py` ahora distingue el formato: el 11:30 vacío lo ocupa primero un «¿Sabías que?» aprobado con vídeo (aunque esté programado otro día; máx. 1 al día) y solo si no hay ninguno, el siguiente Jambo/promo aprobado; el resto de huecos nunca se rellenan con un «¿Sabías que?».
  - Datos nuevos: añadir al banco un hecho comprobado en 2 fuentes abiertas; hoy hay el de los chicles (usado por el piloto 903) y el del primer cajero automático (Barclays, Enfield, 27/06/1967; Barclays y Guinness World Records), libre.

## 20. Guiones v9 (11/12/2026)
Gancho de 3-8 palabras con conflicto concreto, hilo (premisa de una frase, giro sembrado, remate que cierra el mismo hilo), humor trabajado, un guiño de país en ~1 de cada 4 episodios (nunca en el remate de Neo, el `titulo_fijo` ni el cierre) y ninguna evocación de personas reales. Reglas y datos en `equipo/manual_humor.md` §8; el patrón fijo del §6, las coletillas, el reparto y el cierre no cambian.

## Orden del dueño 30/12/2026 · Nene, Rosa y el padre

De vez en cuando (no en cada capítulo ni en cada frase; como mucho una) el Nene suelta una palabra culta para impresionar a Rosa («sublime», «efímero», «idiosincrasia»), sin dejar de ser él; a Rosa le empieza a gustar el Nene y le llama «Nene»; el padre se opone como siempre porque la necesita para que le haga los recados. Sin besos ni declaraciones mientras «juntos» no tenga fecha; la trama no es obligatoria en cada capítulo.

Voz normal nueva del Nene: `YpygiB2ryiAIqF2LmXBU` (entra sola cuando una clave del repo pueda leerla; `voz_gemini.json` → `jambo.nueva`).
