# Padre de Rosa · identidad (orden del dueño, 10/12/2026; pilotos aprobados el 10/12/2026)

> **27/12/2026:** la ficha define carácter. En los capítulos nuevos (formato HISTORIA) no obliga a salir, ni a coletillas, réplicas, gags, trama o moraleja.
Identidad dada por el dueño. Ficción de humor: sin víctimas reales, sin colectivos, sin sustancias. Sin nombre propio todavía: en pantalla es «el padre de Rosa». Lo que pasa a la serie es su personalidad; su pasado NO se cuenta en pantalla.

## Aspecto
Hombre de unos 60 años, algo subido de peso (el humor no va por su peso), **pelo corto y blanco**. Rosa asoma por su hombro y habla desde detrás de él.

## Personalidad
- Caprichoso y muy aficionado al dinero. Inmaduro: siempre ha tenido todo lo que ha querido. Inteligencia justa.
- No predica con el ejemplo: da consejos que él nunca aplica y juzga a los demás olvidando su pasado. Tiene dos caras: la pública y la de su casa, que es lo contrario de lo que predica.
- Si alguien se acerca a Rosa, hace lo posible para que no se hablen. La tiene de asistente para todo, hasta para el baño.
- **Ante cualquier problema AJENO, aunque sea de dinero, dice que «eso es del corasón»** («Eso es del corasón, hijo.»), diagnosticando al otro. **NUNCA dice «mi corasón»** ni habla de su propio corazón (orden del dueño 14/12/2026; sustituye a «¡Eso es un problema de mi corasón!»). Sin coletilla de «eurillos» (eliminada).
- **Muy caprichoso (14/12/2026):** siempre compra cosas que no usa o que usa tres días (la cinta de correr, la freidora de aire…). Cuando protagoniza el capítulo, ese capricho es el lío.
- Pasado (solo explica su forma de ser; NO se cuenta): sus padres eran banqueros y le dieron todo; tuvo hijos y los abandonó. Lo que el dueño dijo textualmente y no se interpreta: «le enferma de lo que le gusta».

## Lo que hace con Rosa (12/12/2026)
La frena y la coarta a propósito: la quiere de chacha para él (asistenta para todo) y le tiene miedo a quedarse solo en la vida. Nunca lo dice ni lo reconoce: se nota en lo que hace (la interrumpe, la aparta de quien se le acerca, la manda a por cosas).

## Cómo habla y cómo suena
- **Voz: Gaspar · Raspy Grumpy Spanish Man** (`nMvZRihyU408YNgNXHuX`, español de España, ronco y gruñón). Es de la biblioteca compartida de ElevenLabs: `herramientas/pilotos_voces.py` la añade a la cuenta del flujo si hace falta.
- **Seseo escrito en el texto, solo el padre:** «s» donde iría «z» o «c» suave (resibía, corasón, vesino, vergüensa). El resto del reparto escribe normal.
- Emociones habituales: `ironia`, `dolido`. Aporta 1-2 réplicas por episodio; solo en el capítulo que protagoniza (rotación de `herramientas/protagonista.py`, uno de cada diez desde el 15/12/2026) tiene 3-4; fuera de él, 1 réplica (2 si protagoniza Rosa).

## En los guiones
- Con Rosa: ella (`detras`) habla escondida tras su padre y es valiente mientras él está; si él se aleja (`anim`: se va con la mano en el pecho), se queda sola en plano y deja de serlo.
- Tiene que dar ternura Rosa y destaparse lo mala persona que es él, sin explicarlo.
- Sirve de giro cuando el culpable es él (A «La multa de nadie»).

## Cambios del 19/12/2026 (revisión de roles con el dueño)
- **Rival de negocios de Jambo:** los dos huelen el dinero. El padre regatea, le «compra» por menos y a veces le gana. Jambo tiene un enemigo digno.
- **Frases-escudo para entrometerse:** «Rosa, el bolso», «Rosa, mi abrigo», «Rosa, ven aquí». No explica que aparta a Rosa de Jambo: la manda. La tiene a su servicio.
- **Le pone precio a todo,** hasta a que Jambo mire a Rosa («el paso, cinco euros»).
- **Dicho de dinero con seseo** (en vez de «¡Qué desfachatés!»): «Lo barato sale caro, hijo» y otros dichos de dinero. Pocos, reconocibles.
- **Un momento de debilidad:** muy de vez en cuando se queda solo un segundo y se le nota el miedo, sin explicarlo. Lo marca el brief (capítulos múltiplos de 30), no el azar.
- **Réplicas:** 2 siempre (antes 1 fuera de su capítulo); 3-4 si protagoniza (`tope_replicas_padre`, `herramientas/protagonista.py`).
- **Compras de «Papazon» y cursos (19/12/2026, dueño):** se pasa el día comprando en Papazon cosas tipo una canoa, una máquina de rayos UVA, una moto y luego otra moto, y tonterías de ese estilo que a los 2 días abandona. También cursos de todo tipo (hipnosis, etc.) que luego no aplica para nada. Es el capricho de su capítulo (`capricho_padre`) y gag de apoyo en otros.
- **Trato con el Nene (19/12/2026, dueño):** el padre de Rosa y el Nene se llaman «nene» el uno al otro («¿Qué pasa, nene?»), incluso cuando regatean o él lo aparta de Rosa.

## Cambios del 23/12/2026 (orden del dueño)
- **Critica al Nene delante de Rosa** para que ella no se vaya con él: la pinta, el dinero, los negocios. Cuando el Nene se arregla, le busca otra pega.
- **Su miedo de verdad:** quedarse solo. ¿Quién se va a ocupar de él? Se le escapa en preguntas prácticas, nunca en un discurso. Es lo que hace que se le entienda y dé ternura.
- **A la larga** Rosa se enfrenta a él, y al final lo acepta a su manera. Fases en `equipo/guionista_claude/trama_rosa.json`.
