# Promos de app: por qué no tiran y cinco formatos nuevos (24/12/2026, Supervisor)
Pedido del dueño (23/12 noche): rehacer las promos para que no sean todas iguales, entender por qué no funcionan y apoyarse en lo que funciona de verdad. Hechos medidos y suposiciones van separados; con N pequeño nada es regla. No cambia la DIRECTIVA: son propuestas para el productor del hueco de 13:40 y para el dueño.

## 1. Qué dicen nuestros datos
| Dato (fuente) | Valor |
|---|---|
| Mediana de vistas en Instagram, 30 reels del 16 al 23/12 (`estadisticas.json`) | 131 |
| Promos en Instagram (`datos/aprendizaje.json` y estadísticas) | 814: 19 · 815: 19 · 668: 31 · 669: 7 · 813v2: 4 (a las 4,6 h) · **816 GPS Andaluz: 112** |
| Promos en YouTube, `tipo=promo_o_otro`, N=29 | 0,07 vistas/h = 0,02× la media del canal |
| Promos en TikTok (814, 815, 668, 816) | 69-82 vistas; las de Recepcionista 24h (nov) 192-219 con 2-9 s de visionado medio |
| Retención en YouTube de promos cortas | **GPS en andaluz 19 s: 468 vistas, 82 % visto · MEDICATOR 20 s: 112 vistas, 94,6 %** |
| Retención en YouTube de promos largas | Gestión Integral 7D 37 s: 58 vistas, 38 % · Recepcionista 28 s: 4 vistas, 30 % |
| Promos del 04/12 | 20-24 vistas, abandono 81-94 % (`revision_monetizacion` 05/12) |
| Embudo Instagram, 16-23/12 (Zernio) | alcance 5.341, visitas al perfil 10, toques de enlace 0 |
| Audiencia de YouTube (Studio, 19/12) | México 29 %, Argentina 12 %, Colombia 7 %; el 31 % ve en TV; el 4,5 % tiene 13-17 años |
| `Clic` con `src=youtube` | 12 solicitudes en total, la última el 13/12 |

Corrección a mi revisión del 23/12: la 816 tenía 8 vistas a las pocas horas y hoy tiene 112. Las promos jóvenes se leen siempre por debajo de lo que acaban dando; este estudio usa lecturas de 24 h o más.

## 2. Por qué no funcionan (hechos y suposiciones)
1. **Todas son el mismo anuncio** (hecho, `spec.json`): gancho con pregunta o «Cuando…», sello ANTES, sello DESPUÉS, nombre de la app en grande, locución de Martin, cierre. La 815 dice en su ficha «no se enseña pantalla de la app (clips genéricos)». Quien ve dos seguidas ya sabe cómo acaban. Salvo GPS Andaluz y Patinete al Día, no hay grabaciones reales del producto en `render/fondos`.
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
6. Las apps con gancho para el público que ya tenemos (GPS Andaluz, Patinete al Día, MEDICATOR, APPCC en las escenas de bar) llevan el alcance; las de autónomos (Gestión Integral 7D, Gestoría7D) se prueban donde están los autónomos (§6).

## 5. Cinco promos nuevas (cada una, un formato)
**P1 · Patinete al Día · «Noticia + cuenta atrás» · 15 s**
Gancho (texto y voz): «Si tu patinete no tiene certificado, el 22 de enero no podrá circular». Pantalla real (`patinete_captura.mp4`): cuenta atrás de días y checklist de 4 pasos (certificado, registro en la DGT, etiqueta, seguro). Cierre: «Mándaselo a quien tenga patinete». Prohibido (hechos): multas, plazos de registro, «app oficial», avisos al móvil. Cadencia: se repite a los 7, 3 y 1 día del plazo con la cifra actualizada.
**P2 · GPS Andaluz · «Sonido primero» · 15-18 s**
Sin explicación: arranca con la voz andaluza diciendo la frase del guía turístico («Mira, miarma, a tu derecha: la iglesia…» de los hechos verificados) sobre la grabación real del viaje; un rótulo con la pregunta al final. Es la receta de la 704 (468 vistas, 82 %) sin ANTES/DESPUÉS.
**P3 · MEDICATOR · «Plano único, sin voz» · 12-15 s**
Una pantalla, sin cortes, subtítulos grandes: aparece la pastilla de ahora, un dedo pulsa «YA ME LA HE TOMADO» y se ve «deshacer». Texto: «El botón más grande de la pantalla, para quien más lo necesita». Sin «avisos al móvil», sin modo cuidador, sin sustituir al médico (hechos).
**P4 · Gestión Integral 7D · «Un flujo, un dedo» · 20 s**
Sketch con Felipe (desastre con la tecnología): «Cuando el cliente pide la factura y aún no hay ni presupuesto» → en pantalla, de corrido, presupuesto → pedido → albarán → factura con enlace de pago. Cifra verificada en pantalla al final: «desde 15 € por usuario y mes en plan anual». Sin Verifactu ni «agentes que actúan solos».
**P5 · APPCC Fácil · «Inspección en el bar» · 15 s**
Escena de bar (la que mejor rinde en TikTok): entra Sanidad; el dueño abre el informe por fechas y lo guarda en PDF; antes, temperatura de cámara fuera de rango con la acción correctora en pantalla (hechos). Cierre: «Mándaselo al del bar».
Orden sugerido: P1 mañana (cuenta atrás), luego P2, P3, P5 y P4. Una por día en el hueco de 13:40.

## 6. Lo que no puede resolver una promo (decisión del dueño)
- **Dónde están los autónomos.** Probar dos semanas, a mano y sin anuncios: respuestas útiles (sin enlace al principio) en grupos y foros de autónomos de España donde ya preguntan por presupuestos, facturas o plazos, y el plan de los 20 contactos reales con demo de 30 minutos. Dentro de la ley: nada de mensajes a quien no los pidió (LSSI art. 21). Hipótesis a contrastar, no hecho.
- **Medir cada promo con la cuenta ya reconectada:** vistas a las 24 h, % visto, y `profileViews` y `websiteClicks` por pieza en Zernio.

## 7. Cómo se decide (escrito antes de ver el dato)
- Cada formato necesita ≥ 2 piezas (distinta app) antes de juzgarse. Una promo cuenta como **buena** si a las 24 h supera el 80 % de la mediana de la semana en Instagram y el 40 % de visionado en YouTube; **mala** si no llega al 40 % de la mediana.
- A los 3 intentos por formato: 2 o más buenas → se queda y sustituye a la plantilla antigua; 0 buenas → se descarta (§12.3).
- Un formato que no logre ni una visita al perfil atribuible en 14 días se queda solo como relleno de alcance.
- Primera lectura: 30/12 (tras P1, P2 y P3); segunda: 06/01/2027.
