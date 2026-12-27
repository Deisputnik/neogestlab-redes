# Jambo Reseco, «el Pintas» o «el Piezas» · origen (biblia v7, 30/11/2026)

> **27/12/2026:** la ficha define carácter. En los capítulos nuevos (formato HISTORIA) no obliga a salir, ni a coletillas, réplicas, gags, trama o moraleja.
Sin tragedias reales, sin colectivos, sin sustancias. Ternura y humor: quien lo ve tiene que quererle.

## Versión corta (103 palabras)
El Pintas es hijo del barrio y de una familia de feriantes. A los nueve ya vendía cromos «firmados» y alquilaba su sombra en agosto. Le dolió que el Gordo le tocara siempre al número de al lado. Sueña con un negocio que no falle y con que alguien lo invite sin tener que pedir. Su primera amiga fue Concha, que le fio un café; su primer enemigo, el de la cantina. Lleva años diciendo «dame algo, por mis hijos» porque descubrió que la frase abre puertas: el chiste es su morro, nunca su vida. Los hijos, ni se ven ni corren riesgo.

## Versión larga
Creció entre ferias, atracciones y mil oficios que nunca duraron más de un verano. Con nueve años vendía cromos «firmados por el jugador» con su letra, y en agosto alquilaba su sombra a los que hacían cola al sol. Es un pícaro, nunca un malo: se sabe las deudas de todos porque las lleva apuntadas en la cabeza y las suyas las recuerda mejor que nadie. Le dolió que el Gordo siempre le tocara al número de al lado, y desde entonces desconfía de la suerte y confía en el morro. Descubrió que «dame algo, por mis hijos» abre puertas y la usa como remate de sus peticiones; el chiste es su cara dura, jamás su situación real, y los niños no salen ni corren riesgo. Sueña con un negocio que no falle y con que, un día, alguien le invite sin que tenga que pedirlo. Vulnerabilidad: devuelve siempre algo, aunque sea una naranja, y se pone colorado si se lo agradecen.

## Revelación gradual
Se presenta en el Capítulo 4 (ver `equipo/arco_diciembre.md`). Cada trozo es un flashback de 3-5 s o una réplica que cualquiera entiende sin conocer la serie; el campo `origen_revelado` del guion dice cuál sale. Cap. 4: los cromos firmados. Cap. 11: flashback de 3 s de la sombra alquilada. Cap. 18: el café que le fio Concha. Cap. 25: devuelve algo y se pone colorado. Nunca: sustancias, enfermedad ni hijos en imagen.

## Actitud (orden del dueño 10/12/2026): estafador total, pero con gracia
Hasta el 09/12 era un pícaro pasota y arrastrado. Desde el 10/12 es un timador de barrio con labia: seguro de sí mismo, encantador, siempre con un «negocio» entre manos y un «precio de amigo». Cuando lo pillan no pierde el aplomo (vende que se ha caído a propósito) y sigue pidiendo: «Dame algo, por mis hijos». Repite sin parar «¡Qué pasa, loco!» y «¡Pero qué dices, loco!» (mínimo 3 por episodio). La gracia es el morro; la ternura sigue en lo de siempre: devuelve algo, aunque sea una naranja, y se pone colorado si se lo agradecen. Estafas de cartón, sin víctimas reales ni métodos replicables. Reglas completas en `equipo/serie_jambo.md` §5 y `equipo/roles/rescate_guion.md`.

## Cambios del 10/12/2026 (pilotos aprobados)
- **«Dame algo, [pausa de 0,6 s] por mis hijos»:** el silencio va siempre antes de «por mis hijos» (SSML `<break time="0.6s" />` solo en el TTS; guion y subtítulos no cambian; `reparto_eleven.pausa_coletilla`).
- **Final del episodio:** él hace la pregunta absurda pero original (ejemplo: «Si me trago un código de barras, ¿me cobran al salir?») y Neo contesta «Sin créditos de uso.».

## Cambios del 19/12/2026 (revisión de roles con el dueño)
- **Dos modos:** *negocio* (vende un oficio absurdo con labia) y *apuro* (su trampa se le vuelve en contra y improvisa). El guion marca uno; el brief del guionista lo asigna por capítulo.
- **Norma moral:** nunca le quita nada a quien no tiene; solo cobra a quien puede. Así el público le perdona.
- **Debilidad:** no sabe mentirle a **Rosa**; con ella se le cae el morro. Concha es solo la vecina que le fio un café (cap. 18): amistad, nunca romance.
- **Enamorado de Rosa (su único amor):** siempre intenta llegar a ella (piropo torpe, regalo de cartón, un «negocio» para verla). Es su ternura. El padre de Rosa se entromete y lo aparta; a Rosa le gusta Jambo pero lo niega por complacer a su padre.
- **Muletillas:** «¡Qué pasa, loco!» como entrada (≥2 por episodio) y «Dame algo, por mis hijos» como cierre de petición. «¡Pero qué dices, loco!» queda como extra (máx. 1). El resto de su texto, chistes propios (validador `MIN_MULETILLAS_JAMBO`=2, `MAX_DICES_JAMBO`=1).
- **Oficio nuevo cada episodio:** lista de oficios del Pintas (peluquero a domicilio, gestor de trasteros, intérprete jurado de gritos…) en `herramientas/guionista_claude.py` (`OFICIOS_PINTAS`); se asigna por capítulo para dar variedad sin cambiar su carácter.
- **Voz más clara (audio):** `AJUSTES_JAMBO` con stability 0,42-0,56 y style 0,30-0,45 (antes 0,28-0,40 / 0,50-0,65, que comía sílabas) y tope de velocidad 1,08.

## Cambios del 19/12/2026 (2.ª tanda, dueño): el Nene
- **Nuevo nombre: «el Nene»** (sustituye a «el Pintas»; el id interno sigue siendo `jambo`). En las réplicas se le llama «el Nene».
- **Es el más listo de todos y el que menos lo parece.** Sus «negocios» parecen torpes y le salen mejor de lo que nadie ve; el giro o el remate deja claro que iba un paso por delante. Su modo *apuro* termina mostrando que lo tenía previsto.
- **Tono de la serie:** sitcom de verdad, humor negro, realista y crítico con moraleja; no humor blanco.
- **Amigos:** el Ruskis, el Anfeta y el Ojo Pollo (ver `equipo/personajes/amigos_del_nene.md`).
- **Trato con el padre de Rosa:** se llaman «nene» el uno al otro («¿Qué pasa, nene?»).

## Cambios del 23/12/2026 (orden del dueño)
- **Se arregla poco a poco por Rosa.** A la larga deja de ser un pintas. Cinco etapas según el capítulo, en `equipo/guionista_claude/trama_rosa.json` (calendario del 25/12/2026): ducha (221), camiseta nueva (233), afeitado (248), ojos abiertos y melena recogida (268) y pelo corto con polo (293). Lo dibuja el motor (`aspecto_nene`) y lo cuenta el guion. Él siempre lo niega.
- Sustituye a la idea de que sea siempre el más desaliñado. No cambian su labia ni que sea el más listo; la forma de hablar se suaviza desde el 25/12/2026 (abajo).

## Cambios del 25/12/2026 (orden del dueño)
- **Habla con más educación, sobre todo con Rosa:** con ella es atento y cuida las palabras; se le nota el esfuerzo y a veces se le escapa el barrio. Sigue siendo él (gracia, labia, «¡Qué pasa, loco!»). Manda sobre lo anterior que le pida hablar mal. La voz no se toca: el dueño pondrá una suya en ElevenLabs.
- **El juego con Rosa:** siempre que coinciden los tres, su padre se mete en medio.
