# Manual de humor de «El Jambo que sabe» (v8, 04/12/2026)

**REGLA DEL SEGUNDO UNO (orden del dueño, 01/01/2027; todos los canales, personajes y formatos).** En el primer segundo el espectador tiene que notar que el vídeo es para ÉL: lo primero que se lee en pantalla (gancho o título fijo) y/o la primera frase le hablan de tú o nombran su situación («Si tienes…», «A ti también te…», «Tu móvil…», «¿Te ha pasado…?»). En escenas de ficción, el título fijo lleva el «tú» aunque el diálogo sea entre personajes. Vale igual para posts, carruseles y promos. Un gancho que no se dirige a nadie no vale.

**LO QUE MANDA HOY (27/12/2026):** capítulos nuevos en formato HISTORIA (`herramientas/historia.py`). De este manual vale cómo se escribe un chiste; queda DEROGADO 27/12 todo lo que exija noticia, remate de Neo con dato, enseñanza, coletillas, guiño de país, reparto completo o gancho sin hablar al espectador. Menos de 45 s.

Orden del dueño (04/12/2026): «no me parecen graciosos ni con enganche… estudia vídeos del mismo nicho de humor virales y copiamos y mejoramos… humor negro, que impacte, retención en el segundo cero… humor de temas actuales (la vivienda, la bipolaridad social, el auge de los extremos), todo desde el humor inteligente».

Este manual lo lee el Guionista en cada tanda (`herramientas/guionista_gemini.py` lo mete entero en el prompt) y la Autocrítica antes de gastar un render. Si choca con una regla de forma anterior, **manda este manual en cómo se escribe el chiste**; las líneas rojas de la biblia §4 no cambian.

## 1. Qué se estudió y qué salió (04/12/2026)
Fuentes: biblioteca de reels de Buzzfy (5 búsquedas, español, sketch y humor, 90-365 días, ordenadas por vistas), Playbook de Reels Virales 2026 de Buzzfy (531.037 creadores, cada uno comparado consigo mismo) y guías de escritura de comedia. Límite honesto: se han leído fichas (primera frase, rótulo, resumen, duración, vistas, compartidos), no se han visto los vídeos fotograma a fotograma.

| Lo que tienen los que se comparten | Dato |
|---|---|
| UNA sola idea reconocible, dicha en el rótulo con su destinatario | «La única isla a la que podemos ir mis amigas y yo con esta economía»: 751 mil vistas, 40 mil compartidos (5,3 %) en 9 s |
| Cortos y con el remate al final | De los 10 vídeos de humor en español con más compartidos de la muestra, 9 duran entre 6 y 33 s |
| Respuesta seca que deja callado al otro, con coletazo («desde entonces baja por las escaleras») | Anécdotas de vecinos y ascensor en una línea de texto: 55-70 mil vistas |
| Lógica absurda defendida en serio | «Sujeta el router para que no se escape el internet», «no mires la olla, que le da vergüenza»: es Felipe |
| Literalidad | «Mi novia me pidió espacio: le di 128 gigas»: es Neo |
| Primera frase de 4 palabras o menos, concreta y que deja una pregunta abierta | Playbook: saludar resta un 17 %; 25 palabras o más, un 11 % |
| Abrir por el pico en comedia | Playbook: +7,2 puntos de gente que se queda |
| Lo que se manda es «esto eres tú» | Playbook: 1 compartido por cada 8 «me gusta» en los que rompen, 1 por cada 55 en los normales |

Lo que NO se comparte: quejas sin giro, explicaciones, finales que aconsejan, vídeos de 60 s o más (0,08-0,3 % de compartidos por vista en el estudio del Cazador del 23/11, `equipo/virales_semana.md`).

Por qué fallaban los nuestros: 112 palabras repartidas en once casillas obligatorias (cinco coletillas, frase de la serie, enseñanza de folleto, pregunta final). Cumplían la lista y no tenían ni un chiste. Calidad puntuaba la lista, no la risa.

## 2. La fórmula (se aplica entera en cada episodio)
1. **Segundo cero = acusación o misterio con dinero, culpa o plazo.** Cuatro a siete palabras, en mitad del lío, con cifra o con «¿quién?». «¡Quince grados y la factura sube! ¿Quién?» Nunca una queja suelta («¡Qué frío hace!») ni un saludo.
2. **Un solo juego cómico.** Antes de escribir, completa: «¿Y si [alguien de la casa] hiciera [algo reconocible] llevado un paso más allá?». Cada golpe sube ESE juego; no se abren temas nuevos.
3. **Cada golpe es un chiste con mecanismo.** Planteamiento corto y la palabra que hace reír AL FINAL de la frase. Mecanismos que valen (uno por golpe, se apunta en `por_que_hace_gracia`):
   - *Lógica absurda defendida en serio* (Felipe): «Los jóvenes no se esfuerzan. Yo a su edad ya vivía con mi madre.»
   - *Desvergüenza con nombre de estrategia* (Rosa): «Yo no ceno gratis: yo gestiono. Y gestionar da hambre.»
   - *Verdad que nadie quería oír* (Sindy): «Tu primo es casi abogado como yo soy casi dentista.»
   - *El que saca tajada del desastre* (el Pintas): «Ceno en los dos bandos. Dame algo, por mis hijos.»
   - *Literalidad y cifra exacta* (Neo).
   - *Regla de tres*: dos normales y la tercera rompe. «Sin techo, sin puerta, sin vergüenza.»
   - *Comparación imposible*: «Pareces un flamenco con hipoteca.»
   - *Eufemismo traducido*: «"Acogedor" es que abres la nevera sentado en el váter.»
   - *Recuperación* (callback): algo dicho al principio vuelve en el remate con otro sentido.
4. **Humor negro = frialdad de trámite ante algo que duele de verdad** (no llegar a fin de mes, el frío, el alquiler, que te engañen). Dos golpes por episodio. Se ríe de quien abusa, de quien sentencia sin saber y del sistema; jamás de quien lo sufre.
5. **Giro = cambia el culpable o cambia de qué iba la pelea**, con una cosa sembrada en los tres primeros planos.
6. **Remate de Neo = dato que deja en evidencia, en tres tiempos, con el golpe al final.** «El bote juntó sesenta euros. La manta costó cinco. Cincuenta y cinco fueron a tu peluquería.» Prohibido el remate que solo informa o aconseja («ya tienes cita», «la factura ha sido corregida»). Neo no gasta palabras en muletillas: como mucho «Dato:».
7. **La enseñanza es un refrán de bar con mala leche**, de 6 a 9 palabras, que alguien mandaría por mensaje: «Quien te mete miedo, algo te quiere vender.» Prohibido el folleto: «Consultar la norma evita sustos», «Guardar los tickets asegura…».
8. **Coletillas: solo si SON el chiste.** Como mucho dos por episodio además de la del Pintas. La del Pintas («Dame algo, por mis hijos») va siempre detrás de una petición que sale del lío de ese episodio. Aparte (orden del dueño 08/12/2026), el Pintas repite mucho «¡Qué pasa, loco!» y «¡Pero qué dices, loco!»: es su muletilla de calle, repetirla es el chiste y no cuenta como coletilla.
9. **«Que lo resuelva el Neo»** se dice pegado a un golpe, nunca como frase de relleno sola.

## 3. Actualidad con humor inteligente
- Temas: la vivienda (alquiler, habitaciones, anuncios de piso), la crispación (la mesa partida en dos, discutir sin saber por qué), los extremos y los bulos (el señor que grita en un vídeo y vende un curso), los precios, la factura, las estafas por mensaje.
- Se apunta a **actitudes y negocios** (el que especula, el que vive de enfadar, el que culpa siempre al que tiene menos), nunca a siglas, partidos, cargos ni personas reales. El golpe tiene que valer para quien vota una cosa y para quien vota la contraria; si solo se ríe media mesa, se reescribe. La cuenta vende aplicaciones a negocios de todo tipo: la sátira es social, no de partido.
- Cifras: solo las del caso real (`equipo/casos_reales.md`) y dichas como «de media».

## 4. Prueba de la risa (Guionista y Autocrítica, antes de gastar voz)
Un guion se rechaza si:
- el gancho no plantea una pregunta que solo se contesta al final;
- menos de cuatro golpes tienen un mecanismo de la lista del punto 3 (una frase enfadada no es un golpe);
- una réplica es solo una coletilla o solo «¡Que lo resuelva el Neo!»;
- el remate de Neo informa o aconseja en vez de dejar a alguien en evidencia;
- la enseñanza suena a folleto;
- al leerlo en voz alta con cara seria no hay dos sitios donde se escape una sonrisa.

## 5. Antes y después (mismo tema, mismas reglas)
ANTES (aprobado con un 94 y sin un solo chiste):
- Felipe: «¡Rosa, la multa por la baliza es monstruosa!» · Rosa: «¡Hostia! El frío es una actitud, pero esta baliza nos arruina.» · el Pintas: «Illo, dame algo, por mis hijos.» · Neo: «Dato verificado sin duda. La falta por baliza son ochenta euros sin puntos.» · «Consultar la norma oficial evita bulos y sustos caros.»

DESPUÉS:
- Felipe: «¡Tres mil euros de multa sin baliza!»
- Rosa: «¿Tres mil? Por ese dinero vendo el coche y a ti dentro.»
- Felipe: «Y cárcel. Lo vi en un vídeo de un primo casi abogado.»
- Sindy: «Tu primo es casi abogado como yo soy casi dentista.»
- El Pintas: «Vendo balizas, colega. Cuarenta tengo. Dame algo, por mis hijos.»
- Sindy: «¡Coño! Las cuarenta balizas del Pintas vienen a nombre de Felipe Lotas.»
- Felipe: «Es prevención. Sin susto, ¿quién me las compra?»
- Sindy: «¡Asusta a su familia para venderle linternas! ¡Que lo resuelva el Neo!»
- Neo: «Dato: la multa son ochenta euros, sin cárcel. Felipe compró cuarenta balizas. Ha vendido una: a su madre.»
- Enseñanza: «Quien te mete miedo, algo te quiere vender.»

Otro DESPUÉS (actualidad, la crispación):
- Rosa: «¡Esta mesa se parte en dos bandos!»
- Felipe: «Yo no tengo bando. Yo soy de los que tienen razón.»
- Sindy: «Los dos decís lo mismo: "Esto antes no pasaba".»
- El Pintas: «Ceno en los dos bandos. Dame algo, por mis hijos.»
- Felipe: «Un momento. ¿Por qué hay dos bandos? Yo solo sé que no cedo.»
- Neo: «Dato: la discusión empezó hace dos horas. Tema: quién se sienta junto al radiador. Lo demás lo trajisteis del móvil.»
- Enseñanza: «El enemigo no cena contigo; tu cuñado, sí.»

## 6. Cómo se mide (no hay fórmula eterna: se comprueba cada semana)
- Lo que manda: tiempo medio visto y compartidos por cada 100 «me gusta» de los episodios escritos con este manual frente a los anteriores (`estadisticas.json`, `equipo/aprendizaje_semana.md`).
- Si a los 10 episodios el tiempo medio visto no sube, se cambia la hipótesis (la siguiente: versión de 20-30 s que acaba en el remate de Neo) y se apunta aquí.
- El Cazador añade cada lunes al punto 1 los mecanismos nuevos que encuentre, con su dato.

## 7. Más crudo (orden del dueño 04/12/2026, tarde)
Tras leer los guiones v8: «no me terminan de gustar, al leerlos no me produce gracia, pero han mejorado y se pueden mejorar; que coja coletillas de personajes famosos, que mientan como políticos, que roben como Hacienda, dale más actualidad, busca en noticias recientes, en bulos; hay que dar mensaje social, la gente se tiene que identificar con ellos; más crudos y realistas, todo desde la ironía, sin ofender».
1. **Más crudo y real.** El lío es un problema social que duele hoy a gente normal: no llegar a fin de mes con dos sueldos, compartir piso a los cuarenta, el contrato de una semana, la oficina del banco que cierra. El que lo ve tiene que pensar «esto soy yo». Ironía seca, con voz de trámite: «Con dos sueldos ya no se vive: se aguanta.»
2. **Mienten como políticos.** Al que pillan (Rosa, Felipe) contesta como en una rueda de prensa, con frases de manual que no son de nadie: «No me consta.» «Asumo la responsabilidad, pero la culpa es de otro.» «Es una herencia recibida.» «He creado una comisión: la presido yo.» «Eso está sacado de contexto.» «Dimitir no, pero lo siento muchísimo.» Nunca siglas, cargos ni personas.
3. **Roban como Hacienda.** Rosa lleva la casa como una agencia tributaria: retención sobre el bocadillo, recargo de nocturnidad, embargo de la paga, «te sale a devolver: en junio». Con cifras y tono de ventanilla.
4. **Coletillas «de famoso» sin copiar a nadie.** Se copia el mecanismo (corta, rítmica, para repetir en el bar), nunca la frase literal de una serie, un anuncio o una persona real. Las propias que ya existen: Rosa «No me consta.», Felipe «Está estudiado.», Sindy «Lo digo yo, que cobro menos.»
5. **Actualidad y bulos.** Cada guion parte de un bulo que circula o de una noticia social de la semana, con su caso en `equipo/casos_reales.md` (cr28-cr33 son el modelo). Si el caso real está sin verificar, en voz solo se habla del mensaje de la ficción.
6. **Mensaje social.** Lo lleva la enseñanza final y apunta arriba (al que abusa, especula o miente), nunca al que lo sufre: «Te cierran la ventanilla y lo llaman modernizar.» «Antes se heredaba un piso; ahora, un pasillo.»


## 8. v9 · Gancho, hilo y humor para humanos (orden del dueño 11/12/2026)
Orden: «no quiero que baje la calidad en nada; hay que mejorar sobre todo los guiones y el gancho inicial, la retención; los guiones a veces pierden el sentido y el hilo; aplica chistes graciosos para los humanos». **Solo se añade: ninguna comprobación anterior se quita ni se afloja.** Los guiones v9 llevan `_guion_v9: true` (lo pone el código); los anteriores no se tocan.

**Lo medido (28 días; episodios con formato actual; N pequeño, correlaciones, no causas):** el 97 % de las vistas vienen del feed de Shorts, el 64 % hace swipe y el tiempo medio es 0:18. `herramientas/diagnostico_guiones.py` lo reproduce.
1. Giro = primer golpe de risa marcado: YouTube 23,2 vistas/h (11 piezas) frente a 7,5 (36); Instagram 7,1 frente a 3,2. 5 de las 6 mejores de cada red lo tienen.
2. Título «Cuando…»: YouTube 12,4 vistas/h (41) frente a 2,7 (6).
3. Gancho corto: las 6 mejores de YouTube, 7,3 palabras; las 6 peores, 9,0 (dos de 13).
4. Conflicto pronto: 14 palabras hasta el primer conflicto en las mejores de YouTube frente a 25 en las peores; 2 de las 6 peores no lo tienen.
5. Gancho con cifra: YouTube 6,9 vistas/h frente a 13,2 sin cifra (el gancho con pregunta: 14,2 frente a 9,6, solo en YouTube).
6. Duración: Instagram penaliza lo largo (mejores 105 palabras, peores 127; ρ = -0,74); en YouTube es débil.
7. No discriminaron: que el remate retome la premisa (45/47), el número de escenas ni la posición del giro (~47-52 %).
Decisión: **el giro no se adelanta** (las mejores lo tienen hacia el 41-52 %); se exige una primera risa real en las primeras 36 palabras (≈ segundo 15) y que el giro sea la risa más grande.

**Qué se aplica (código en `guionista_gemini.py`, `hilo_guion.py`, `autocritica_gemini.py`):**
- **Gancho:** primera réplica de 3-8 palabras, sin saludo ni preámbulo, con un conflicto concreto (cifra, objeto, acusación) y no una queja suelta; `titulo_fijo` «Cuando…» o «El/La…» de ≥ 4 palabras.
- **Hilo:** el guion se escribe a partir de `premisa_una_frase` (8-35 palabras); cada réplica responde o escala la anterior; el giro sale de lo sembrado; el remate de Neo cierra ese mismo hilo; en el último tercio no entra personaje nuevo. Test del hilo en la autocrítica (el modelo numera qué escenas avanzan; suspende con ≥ 3 que no avanzan, giro que no sale de la premisa, remate que no cierra o salto de tema; 1-2 escenas flojas quedan de aviso: umbral calibrado con la prueba A/B del 11/12/2026).
- **Oficio de humor (en el prompt, con los 3 pilotes aprobados 901-903 y 2 publicados con una lección cada uno):** detalle concreto, regla de tres con escalada, despiste y giro, callback, observación cotidiana, no explicar el chiste, remate corto.
- **Guiño a la audiencia latinoamericana (orden del 11/12/2026):** la audiencia es sobre todo latinoamericana (México 20,7 %, Argentina 10 %, Chile, Colombia; España solo 5,5 %). Se mantiene el español de España y su jerga. Aproximadamente 1 de cada 4 episodios de El Jambo (no «¿Sabías que?» ni promos; decide el capítulo, no el modelo: `herramientas/guino_pais.py`) lleva UN guiño, nunca el mismo país en dos seguidos, con pesos de `equipo/audiencia_paises.json` si existe (por defecto México 20,7, Argentina 10, Chile 6,5, Colombia 6,4). Solo una persona inventada y cotidiana (un primo de Monterrey, una amiga de Medellín), integrada en el chiste; sin estereotipos, política, acento ajeno ni hechos sobre el país; nunca en el remate de Neo, el `titulo_fijo`, la pregunta final ni el cierre. Campo `guino_pais` (código ISO) y coherencia comprobada por código.
- **Personas reales prohibidas:** ningún personaje, voz, gesto, atrezo o frase que sea o evoque de forma reconocible a una persona real (políticos, presidentes, famosos), con nombre o sin él. Lista mecánica de nombres y rasgos en `guino_pais.PATRON_PERSONAS_REALES` (amplía la lista, no la recortes) y criterio en la autocrítica. Vale también para «¿Sabías que?».
- **Lecciones de retención medidas:** si existe `equipo/retencion_semana.md`, el Guionista copia sus primeras ~25 líneas al prompt; si no existe, sigue sin él.
- «¿Sabías que?»: gancho, hilo y humor con la misma exigencia, sin guiño de país.

**Qué no se sabe:** el efecto real sobre la retención (hará falta medirlo en las próximas semanas con `retencion_semana.md`); la prueba A/B del 11/12/2026 se quedó corta por la cuota diaria de Gemini (ver el informe de la sesión). **Cómo deshacerlo:** `PROMPT_V9 = False` en `herramientas/guionista_gemini.py` (los guiones nuevos dejan de llevar `_guion_v9` y vuelven al prompt y validación anteriores) o `git revert` del commit «Guiones v9».

## 9. Coherencia general de la historia (orden del dueño 12/12/2026)
Orden: «es importante los guiones con coherencia y humor; la historia no tiene una coherencia general». **Solo se añade, nada se afloja.** Prueba de cada guion (apartado P2 del prompt del Guionista y criterio de Calidad):
1. **Resumen sin «y luego»:** la historia cabe en UNA frase causal. Si hacen falta «y luego…» o dos temas, se reescribe.
2. **Un solo conflicto** de principio a fin (el del gancho): cada réplica lo responde, lo complica o lo agrava; ninguna escena existe solo para un chiste suelto.
3. **Lo sembrado se cobra:** lo dicho en las 3 primeras escenas vuelve en el giro o en el remate; el giro es consecuencia absurda de algo ya dicho, nunca un hecho nuevo.
4. **El humor viene de la situación** (querer algo, hacer algo para conseguirlo, que salga mal, con escalada de tres), no de insultos ni de frases intercambiables entre episodios.
5. **El remate de Neo cierra ESA historia** con un dato frío y un cálculo; no abre otro tema ni explica el chiste.
Calidad rechaza (nota < 90, motivo «HILO: …») si la historia no se resume, si 3 o más escenas no avanzan el conflicto, si el giro no sale de lo sembrado, si el remate abre otro tema o si los chistes son frases sueltas; 1-2 escenas flojas son aviso. En los rehechos (`directiva §9 quater`) un episodio cuyo hilo no pasa `hilo_guion.comprobar_hilo` solo se rehace en versión exprés, nunca entero.

