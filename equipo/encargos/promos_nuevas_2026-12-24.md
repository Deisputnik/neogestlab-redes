# Promos de app: por qué no tiran y cinco formatos nuevos (24/12/2026, Supervisor)
Pedido del dueño (23/12 noche): rehacer las promos para que no sean todas iguales, entender por qué no funcionan y apoyarse en lo que funciona de verdad. Hechos medidos y suposiciones van separados; con N pequeño nada es regla. No cambia la DIRECTIVA: son propuestas para el productor del hueco de 13:40 y para el dueño.
**Nombre (orden del dueño 24/12/2026): «GPS Andaluz» pasa a llamarse «GPS Lab Pro»** (no es comercial). En este documento se usa el nombre nuevo; los datos medidos antes de hoy llevan el nombre antiguo entre paréntesis. Falta aplicarlo en `hechos_verificados.json`, `DIRECTIVA_VIGENTE.md`, `lexico_control.json` y en la propia app (ver §9).
**Actualización (24/12/2026): el nombre definitivo es «Copiloto Pro GPS» (antes GPS Andaluz / GPS Libre).** Donde este documento dice «GPS Lab Pro», en piezas nuevas se escribe y se dice «Copiloto Pro GPS».

## 1. Qué dicen nuestros datos
| Dato (fuente) | Valor |
|---|---|
| Mediana de vistas en Instagram, 30 reels del 16 al 23/12 (`estadisticas.json`) | 131 |
| Promos en Instagram (`datos/aprendizaje.json` y estadísticas) | 814: 19 · 815: 19 · 668: 31 · 669: 7 · 813v2: 4 (a las 4,6 h) · **816 GPS Lab Pro (entonces GPS Andaluz): 112** |
| Promos en YouTube, `tipo=promo_o_otro`, N=29 | 0,07 vistas/h = 0,02× la media del canal |
| Promos en TikTok (814, 815, 668, 816) | 69-82 vistas; las de Recepcionista 24h (nov) 192-219 con 2-9 s de visionado medio |
| Retención en YouTube de promos cortas | **GPS con voz andaluza 19 s (704): 468 vistas, 82 % visto · MEDICATOR 20 s: 112 vistas, 94,6 %** |
| Retención en YouTube de promos largas | Gestión Integral 7D 37 s: 58 vistas, 38 % · Recepcionista 28 s: 4 vistas, 30 % |
| Promos del 04/12 | 20-24 vistas, abandono 81-94 % (`revision_monetizacion` 05/12) |
| Embudo Instagram, 16-23/12 (Zernio) | alcance 5.341, visitas al perfil 10, toques de enlace 0 |
| Audiencia de YouTube (Studio, 19/12) | México 29 %, Argentina 12 %, Colombia 7 %; el 31 % ve en TV; el 4,5 % tiene 13-17 años |
| `Clic` con `src=youtube` | 12 solicitudes en total, la última el 13/12 |

Corrección a mi revisión del 23/12: la 816 tenía 8 vistas a las pocas horas y hoy tiene 112. Las promos jóvenes se leen siempre por debajo de lo que acaban dando; este estudio usa lecturas de 24 h o más.

## 2. Por qué no funcionan (hechos y suposiciones)
1. **Todas son el mismo anuncio** (hecho, `spec.json`): gancho con pregunta o «Cuando…», sello ANTES, sello DESPUÉS, nombre de la app en grande, locución de Martin, cierre. La 815 dice en su ficha «no se enseña pantalla de la app (clips genéricos)». Quien ve dos seguidas ya sabe cómo acaban. Salvo GPS Lab Pro y Patinete al Día, no hay grabaciones reales del producto en `render/fondos`.
2. **La audiencia no es el comprador** (hecho). Seguimos a un público de humor, mayoritariamente latinoamericano y de TV, y vendemos Gestión Integral 7D, Gestoría7D o Factura7D a autónomos de España. 10 visitas al perfil y 0 toques por semana es lo que cabe esperar de ahí. Mientras no cambie esto, ninguna promo de esas apps convertirá, por bien hecha que esté.
3. **Las que mejor van son novedad o curiosidad, no utilidad** (hecho con N pequeño, hipótesis de causa). «¿Un GPS con indicaciones en andaluz?» (468 en YouTube) y la 816 (112) frente a la lista de funciones de Gestoría7D (19). Coincide con los Jambo: sale ganando lo que se entiende y se reenvía en 3 s.
4. **Duran demasiado** (asociación): las de 19-20 s retienen 82-95 %; las de 28-37 s, 30-38 %. YouTube de menos de 45 s rinde 7× la media (`aprendizaje_semana`).
5. **Cierre y pie con ruido** (hecho): 668 y 669 con «neogestlab.com» a secas (corregido en el PR 99) y sin el cierre de marca en el pie.
6. **No hay nada que hacer con el enlace**: con 0 toques en dos semanas, ni la mejor promo traería solicitudes hoy (hecho). Va a verse en el experimento de la bio.

## 3. Lo que funciona de verdad fuera de casa (con el nivel de prueba)
- **El vídeo corto orgánico casi nunca trae usuarios por sí solo.** En un hilo de Product Hunt sobre si TikTok, Reels y Shorts traen usuarios a una app no hay una sola cifra; los que cuentan resultados los obtuvieron reforzando con anuncios de Meta (que nosotros no usamos), y otros dicen «views pero nadie visitó la web». Prueba: anécdotas, sin números. Consecuencia: el vídeo sirve para alcance y confianza, no para cerrar.
- **Captura de demanda que ya existe**: responder con ayuda real, sin vender, en hilos donde alguien pregunta por el problema. Un fundador cuenta 60 clientes en 45 días con comentarios útiles en Reddit (70 % ayuda / 30 % producto; 20 % de los clics empezaron prueba y 30 % de las pruebas pagaron), tras dos baneos por promocionarse. Prueba: un solo caso autoinformado, sin verificar. Lo que sí es sólido por consenso: la promoción directa se castiga.
- **Plazos reales**. Lo que mueve a buscar es una fecha. Comprobado hoy: el 22/01/2027 acaba la moratoria de los patinetes eléctricos sin certificado (Interior/DGT, 30 días desde hoy). **Verifactu no sirve de gancho**: el RDL 43/2026 (BOE 25/11/2026) lo aplaza al 06/10/2028 (confirmado en Cuatrecasas, Fieldfisher y Stelorder).
- **Venta personal y demos**: es lo que dice nuestro plan de primeros clientes (06/12: 20 contactos reales, 10 mensajes personales que envía el dueño, 3 demos de 30 minutos). No consta resultado en el proyecto; es la vía con más probabilidad de la primera alta.
- **Duración**: Socialinsider dice que los reels de 30-60 s alcanzan más; nuestros datos dicen lo contrario (<45 s). Nos fiamos de los nuestros, que son de esta cuenta, con N pequeño.
- **Lo que NO está probado y no se afirma**: que el formato «ANTES/DESPUÉS», el cierre «prueba gratuita» o una voz concreta ayuden o perjudiquen. Se mide.

## 4. Reglas para las promos nuevas
1. Una app, una promesa, un formato distinto cada día (nunca dos seguidas con la misma estructura).
2. 12-20 s. Si hay que explicar más, es otra pieza.
3. Producto real en pantalla (captura o grabación con datos ficticios) y sin clips genéricos.
4. Abrir con situación, fecha, sonido o curiosidad; nunca con la función ni con «Presentamos».
5. Solo funciones de `hechos_verificados.json` y sin «prueba gratuita». Cierre de marca: «Todo un mundo de apps, hecho para ti. Enlace en el perfil.»
6. **Tono de amigo, no de empresa (orden del dueño 24/12/2026):** habla una persona que te quiere ayudar, no una marca que vende. Segunda persona («te», «tu»), frases cortas y cotidianas, una necesidad concreta antes que cualquier nombre, ningún «solución», «plataforma», «líder» ni «presentamos». El nombre de Neogest Lab entra al final, como quien dice quién te lo ha pasado. «Gratis» solo se dice donde la ficha lo permite: en `hechos_verificados.json` consta gratis Patinete al Día, y MEDICATOR lo tiene prohibido «sin más»; para el resto, el tono de «te echo una mano» se consigue sin decir gratis ni dar precios.
7. Las apps con gancho para el público que ya tenemos (GPS Lab Pro, Patinete al Día, MEDICATOR) llevan el alcance; las de autónomos (Gestión Integral 7D, Gestoría7D) se prueban donde están los autónomos (§7).

## 5. Vídeo de marca «el mundo Neogest» (petición del dueño 24/12/2026, tiene prioridad sobre P1-P5)
Idea del dueño: no presentar un producto, presentar **un mundo de productos**; vídeo de empresa con el globo, como el de «Todo un mundo de apps» (668), pero **adictivo desde el segundo 1**; sin precios ni tarjetas; cercanía, necesidad, utilidad, hacer la vida más fácil; ejemplo suyo: «lo único que no se puede comprar es tiempo de vida y Neogest Lab te lo regala».
**Lo medido de la versión anterior:** la 668 («Todo un mundo de apps, hecho para ti») sacó 31 vistas en Instagram (mediana 131). Es decir, el concepto de globo y marca, tal como se ejecutó, tampoco tiró. Lo que cambia ahora es la apertura y que se vean personas con un problema, no un logo.
**Guion propuesto (v3, 26 s, vertical, sin cara, voz de Martin, que la directiva reserva a promos y vídeos de empresa).** La idea del dueño (24/12): la gente paga todo con su tiempo de vida, porque el dinero lo ha ganado trabajando; y lo curioso es que se paga con lo único que no se puede comprar. Neogest Lab devuelve ese tiempo. Es una paradoja y la paradoja es el gancho.
**Regla para que la metáfora se entienda a la primera:** se cuenta como una cadena de cuatro eslabones, cada uno con una imagen que lo dice sin palabras, y no se pasa al siguiente hasta que el anterior se ha visto: 1) **dinero = trabajo** (unas manos fichan y cae una moneda); 2) **trabajo = horas de tu vida** (la moneda se convierte en un reloj); 3) **todo lo que compras lo pagas con esas horas** (el reloj se vacía como un reloj de arena al pasar una compra por caja); 4) **lo único que no se vende es lo que acabas de pagar**. Solo entonces entra la solución: cada tarea que una app hace por ti es un rato que vuelve a ser tuyo, y eso es regalarte tiempo de vida.
| Seg. | Se ve | Se oye |
|---|---|---|
| 0,0-1,5 | Fotograma 0 sin logo: tic-tac, un reloj de arena a pantalla completa y el rótulo **LO PAGAS CON TU VIDA** | A los 0,3 s: «Todo lo que compras lo pagas con tu vida.» |
| 1,5-4,0 | Unas manos fichan en el trabajo y cae una moneda; la moneda se convierte en un reloj | «El dinero lo ganaste trabajando. Cada euro son horas de tu vida.» |
| 4,0-6,5 | Una compra pasa por caja y el reloj de arena se vacía un poco | «Así que cada cosa que compras la pagas con tiempo.» |
| 6,5-9,0 | El reloj de arena se para; el rótulo **LO ÚNICO QUE NO SE VENDE** | «Y el tiempo es lo único que no se puede comprar.» |
| 9,0-11,5 | **GPS Lab Pro**: ruta y «compartir viaje en directo» (pantalla real, datos ficticios) | «Por eso queremos devolvértelo. Llegar a casa y que los tuyos sepan por dónde vas.» |
| 11,5-14,0 | **MEDICATOR**: pastilla de ahora y botón «YA ME LA HE TOMADO» | «Que no se te pase la pastilla.» |
| 14,0-16,5 | **Patinete al Día**: cuenta atrás y checklist | «Que no te pille el plazo.» |
| 16,5-19,0 | **Gestión Integral 7D**: presupuesto → pedido → albarán → factura | «Que tu negocio no se coma tus tardes.» |
| 19,0-22,5 | El reloj de arena vuelve a girar y se llena; el globo con todas las apps como puntos de luz | «Cada tarea que una app hace por ti es un rato que vuelve a ser tuyo. Es tiempo de vida que te regalamos.» |
| 22,5-26,0 | Logo 2026 (isotipo «N» + NEOGEST LAB, Montserrat) y el cierre de la directiva | «Neogest Lab. Todo un mundo de apps, hecho para ti.» + rótulo «Enlace en el perfil.» (voz cálida, sin música épica) |
Cómo queda dicho en una sola frase, por si hace falta para la descripción o un comentario fijado: «Pagas con dinero, el dinero lo ganaste con horas de tu vida y esas horas no se compran: cada cosa que te quitamos de encima es una de esas horas que te devolvemos.»
**Cómo se comprueba que se entiende:** antes de publicarlo, el dueño o quien lo vea responde a una pregunta: «¿qué nos dice el vídeo que hace Neogest Lab por ti?». Si la respuesta no es «me devuelve tiempo» ha fallado el eslabón 4 o la imagen de cierre y se rehace esa escena. Tras publicarlo, se mira si los comentarios o los reenvíos repiten la idea del tiempo.
Tono: el narrador habla como un amigo que te cuenta algo útil y sorprendente, en primera persona del plural («queremos», «regalamos»), cálido y sin locución de anuncio; la voz se prueba con una frase antes de gastar créditos (el audio de Martin ya generado se reutiliza, índice `voces_indice.json`). Reglas del vídeo: cambio visual cada ≤ 2,5 s; se habla de «dinero» en abstracto pero ninguna cifra, precio, «gratis», «tarjeta» ni «prueba»; solo funciones de `hechos_verificados.json` (las tres pantallas de producto salen de hechos verificados) y sin ninguna de sus listas `prohibido_afirmar`.
**Concepto (aclarado por el dueño 24/12/2026): la metáfora se queda.** El tiempo de vida no se puede comprar; cada tarea que una app de Neogest Lab le quita a la persona es tiempo que recupera, y eso es, de verdad, regalarle tiempo de vida. Se dice como metáfora, nunca como medición: sin cifras de horas ni «ahorra X» (no tenemos ninguna comprobada) y sin prometer que una app concreta ahorra una cantidad.
**Variantes (otro vídeo cada una, no una repetición):** «Lo pagas con tu vida» (esta); «Para tu taller, tu casa y tus ratos libres» con tres escenas de vida cotidiana; «Una app para cada cosa que te quita tiempo» con el globo como menú que se va abriendo. Se prueba la primera y, si el 3º segundo retiene más que la mediana, se prueban las otras.
Pendiente de producir: el vídeo de empresa del otro día (668) entró como vídeo externo (`_video_externo_usado`); la producción de esta pieza necesita el mismo procedimiento. Este documento no la crea: la fabrica el equipo de agentes o el dueño con las pantallas del Centro.

## 6. Cinco promos nuevas (cada una, un formato)
**P1 · Patinete al Día · «Noticia + cuenta atrás» · 15 s**
Gancho (texto y voz): «Si tu patinete no tiene certificado, el 22 de enero no podrá circular». Pantalla real (`patinete_captura.mp4`): cuenta atrás de días y checklist de 4 pasos (certificado, registro en la DGT, etiqueta, seguro). Cierre: «Mándaselo a quien tenga patinete». Prohibido (hechos): multas, plazos de registro, «app oficial», avisos al móvil. Cadencia: se repite a los 7, 3 y 1 día del plazo con la cifra actualizada.
**P2 · GPS Lab Pro · «Sonido primero» · 15-18 s**
Sin explicación: arranca con la voz andaluza diciendo la frase del guía turístico («Mira, miarma, a tu derecha: la iglesia…» de los hechos verificados) sobre la grabación real del viaje; un rótulo con la pregunta al final. La voz andaluza sigue siendo una función de la app (3 acentos), no el nombre. Es la receta de la 704 (468 vistas, 82 %) sin ANTES/DESPUÉS.
**P3 · MEDICATOR · «Plano único, sin voz» · 12-15 s**
Una pantalla, sin cortes, subtítulos grandes: aparece la pastilla de ahora, un dedo pulsa «YA ME LA HE TOMADO» y se ve «deshacer». Texto: «El botón más grande de la pantalla, para quien más lo necesita». Sin «avisos al móvil», sin modo cuidador, sin sustituir al médico (hechos).
**P4 · Gestión Integral 7D · «Un flujo, un dedo» · 20 s**
Sketch con Felipe (desastre con la tecnología): «Cuando el cliente pide la factura y aún no hay ni presupuesto» → en pantalla, de corrido, presupuesto → pedido → albarán → factura con IVA por línea (hecho verificado). Sin precios (orden del dueño 24/12), sin Verifactu y sin «agentes que actúan solos».
**P5 · Patinete al Día · «Fecha que se acerca» · 12 s (repetición de P1 cuando queden 7, 3 y 1 días)**
Mismo plano de P1 con otra apertura cada vez (la cifra de días cambia, el gancho no se repite): «Quedan 7 días», «Quedan 3», «Mañana». Sirve de pieza barata y de medición de si la urgencia real aguanta repetición.
APPCC Fácil/SaniFacil: **no se hace promo** (retenida por la directiva del 09/12 hasta que se rehaga la app y se actualicen sus hechos).
Orden sugerido: el vídeo de marca de §5 primero, luego P1 (cuenta atrás), P2, P3, P4 y P5. Una por día en el hueco de 13:40.

## 7. Lo que no puede resolver una promo (decisión del dueño)
- **Dónde están los autónomos.** Probar dos semanas, a mano y sin anuncios: respuestas útiles (sin enlace al principio) en grupos y foros de autónomos de España donde ya preguntan por presupuestos, facturas o plazos, y el plan de los 20 contactos reales con demo de 30 minutos. Dentro de la ley: nada de mensajes a quien no los pidió (LSSI art. 21). Hipótesis a contrastar, no hecho.
- **Medir cada promo con la cuenta ya reconectada:** vistas a las 24 h, % visto, y `profileViews` y `websiteClicks` por pieza en Zernio.

## 8. Cómo se decide (escrito antes de ver el dato)
- Cada formato necesita ≥ 2 piezas (distinta app) antes de juzgarse. Una promo cuenta como **buena** si a las 24 h supera el 80 % de la mediana de la semana en Instagram y el 40 % de visionado en YouTube; **mala** si no llega al 40 % de la mediana.
- A los 3 intentos por formato: 2 o más buenas → se queda y sustituye a la plantilla antigua; 0 buenas → se descarta (§12.3).
- Un formato que no logre ni una visita al perfil atribuible en 14 días se queda solo como relleno de alcance.
- Primera lectura: 30/12 (tras P1, P2 y P3); segunda: 06/01/2027.

## 9. Cambio de nombre a GPS Lab Pro: qué falta
Aparece «GPS Andaluz» en `equipo/hechos_verificados.json` (clave `gps-andaluz` y `nombre`), `DIRECTIVA_VIGENTE.md`, `briefing_dia.md`, `tablon.md`, `estandar_calidad.md`, `voz_gemini.json`, `leads.json`, `estadisticas.json`, `herramientas/lexico_control.json` y el título de la app en Base44 (`ruta-mia-alma.base44.app`). No lo he cambiado: los ficheros históricos (`estadisticas.json`, `leads.json`) deben conservar el nombre con el que se midió, y `lexico_control.json` y la clave de `hechos_verificados.json` las leen los controles de calidad. Cambiarlo es un PR aparte que toca esos controles; el título de la app es un cambio de producción en Base44 y espera a que lo ordenes.
