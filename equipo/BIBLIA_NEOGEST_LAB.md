# Biblia de Neogest Lab: índice

Versión del 21-12-2026 · By Neogest Lab

Esta es la **biblia índice**. El contenido está repartido por categorías en documentos aparte, para que cada tarea lea solo lo que necesita. **Lee esta página, elige la categoría y abre solo ese documento.**

## 0. Cómo usar la biblia

- **Qué es:** el conjunto de directrices vigentes de Neogest Lab (empresa, imagen, apps, webs, precios, legal, redes y forma de trabajo), para que cualquier proyecto o agente de Claude trabaje con las mismas reglas sin preguntar.
- **Dónde vive:** categorías en el repo `Deisputnik/neogestlab-redes`, carpeta `equipo/biblia/`, y copia en el proyecto «Neogest Lab Corporativo», carpeta `claude/biblia/`; este índice está además en el doc compartible https://claude.ai/artifact/6BTSnHZY7GWr4VNBrWhxSM y en la skill `biblia-neogest-lab`.
- **Qué manda si hay contradicción:** 1) la última orden del dueño; 2) para redes y vídeo, `equipo/DIRECTIVA_VIGENTE.md`; 3) el documento fuente de cada tema (categoría 9); 4) la categoría correspondiente de esta biblia, que es su resumen.
- **Antes de afirmar en público una función o un precio:** comprobarlo en el código o en la app real con el MCP de Base44. La biblia orienta; el código manda.
- **«Sin dato»** significa que no consta en ninguna fuente: no se inventa, se comprueba o se pregunta.
- **Cómo se actualiza:** una orden nueva se escribe primero en el documento que manda en ese tema y, el mismo día, en la categoría que toque, en el repo y en el proyecto. Si cambia una regla de oro de abajo, también este índice y la skill. No se crean documentos «parche».
- **Numeración:** las referencias «sección N» de cualquier documento apuntan a la categoría N de la tabla de abajo.

## 1. Categorías

| N.º | Categoría | Qué contiene | Léela cuando… | Archivo (`equipo/biblia/` en el repo; `claude/biblia/` en el proyecto) |
|---|---|---|---|---|
| 1 | Empresa | Quién es Neogest Lab, contacto público, webs y redes de un vistazo, plan de empresa y costes, dedicación del dueño | Presentas la empresa o necesitas un dato de contacto | `01_empresa.md` |
| 2 | Imagen corporativa | Logo 2026, lenguaje visual, paleta, Montserrat, firma, intro, estilo gráfico, iconos, kit | Creas cualquier cosa con marca (app, vídeo, post, documento) | `02_imagen_corporativa.md` |
| 3a | Catálogo: tabla | Todas las apps con ID, URL, tipo, estado y prioridad; lo que no se promociona | Buscas una app, su ID o su estado | `03a_catalogo_tabla.md` |
| 3b | Catálogo: fichas | Ficha de cada app: funciones comprobadas, precios, lo prohibido afirmar, CTA | Escribes algo sobre una app concreta | `03b_fichas_apps.md` |
| 4 | Webs | neogestlab.com, ajreparacion.com y servicios a medida | Tocas o mencionas una web | `04_webs.md` |
| 5 | Precios | Precios vigentes, política de planes, límites de uso, lo aprobado sin cobro | Hablas de precios o planes | `05_precios.md` |
| 6 | Legal, RGPD y pruebas | Titular legal, cierre obligatorio de cada trabajo, Google Play, pendientes legales, AJ Sistema intocable, entornos de pruebas | Cierras una app, escribes textos legales o necesitas una demo | `06_legal_rgpd_pruebas.md` |
| 7 | Redes y vídeo | Cuentas, cadencia, rehechos, formatos, cierres, personajes de El Jambo, voces, ElevenLabs, calidad | Trabajas en el flujo de redes o en un episodio | `07_redes_video.md` |
| 8 | Forma de trabajo | Autonomía, Base44, modelos y tokens, nube y repo, gasto, skills | Empiezas cualquier trabajo técnico | `08_forma_de_trabajo.md` |
| 8b | Procedimientos de apps | Procedimiento por fases, buenas prácticas al construir y lista legal de 17 puntos | Creas, rehaces o cierras una app | `08b_procedimientos_apps.md` |
| 9 | Fuentes y enlaces | Qué documento manda en cada tema y enlaces de recursos | Dudas cuál es la fuente de un dato | `09_fuentes_enlaces.md` |
| 10 | Pendientes y dudas | Puntos en los que las fuentes se contradicen o falta un dato | Antes de afirmar algo dudoso | `10_pendientes.md` |
| 11 | Proyectos separados | Neogest Lab, Moneybaby y Rosendo: cuentas, repos y marca de cada uno | Trabajas en un canal que no es de Neogest Lab | `11_otros_proyectos.md` |

Historial retirado de la biblia (solo consulta): `equipo/archivo/BIBLIA_archivo_2026-12-13.md`.

## 2. Qué categoría leer según la tarea

| Tarea | Lee |
|---|---|
| Post, reel o promo de una app | 7 + 3b (la app) + 2 |
| Episodio de El Jambo, guion, voces | 7 (y `equipo/DIRECTIVA_VIGENTE.md`) |
| Modificar o crear una app en Base44 | 8 + 8b + 2 + 6 |
| Textos legales, RGPD, Google Play | 6 + 8b |
| Diseño, logo, documento con marca | 2 |
| Precios, planes, presupuesto a un cliente | 5 + 3b |
| Demo o captura de una app | 6 (entornos de pruebas) + 3a |
| Web neogestlab.com o ajreparacion.com | 4 + 2 |

## 3. Reglas de oro (resumen; el detalle está en cada categoría)

1. **Cero invención:** solo funciones y precios comprobados en el código o en la app real.
2. **Marca 2026 en todo:** isotipo «N» de circuitos + «NEOGEST LAB», Montserrat, firma «By Neogest Lab». Prohibido el logo antiguo «NL» neón (categoría 2).
3. **Base44 sin gastar créditos de mensajes:** se edita el código por MCP, nunca el builder; el MCP sí gasta créditos de integración, así que se agrupan las operaciones (categoría 8); al terminar se publica siempre y se comprueba que carga (categoría 8). Ojo: guardar una función backend no siempre la despliega. Comprobado el 24-12-2026 en una app: hasta que se publicó, la versión publicada siguió con el código anterior. Tras cambiar una función, publica y comprueba el resultado en la app publicada.
4. **AjReparacion Gestión (AJ Sistema) original es intocable:** demos y capturas solo en AJ Sistema DEMO y en los entornos de pruebas (categoría 6).
5. **Ninguna app se presenta para un solo sector.** Español de España, tono cercano y claro.
6. **Cierres:** «Todo un mundo de apps, hecho para ti.», con las excepciones de la categoría 7 (Factura7D ya no es excepción). Lo publicado con la frase se está sustituyendo (categoría 7). (22-12-2026, orden del dueño: se retira "Pide tu prueba gratuita" de todos los sitios) Nunca «comenta X y te envío».
7. **Autonomía:** se hace todo sin preguntar y se entrega informe; al dueño solo se le pide lo que no se puede hacer (claves, decisiones). Las credenciales las introduce él.
8. **Modelos y gasto:** lo mecánico en Haiku, lo demás en Sonnet, Opus solo si Sonnet no basta; Fable solo para desatascar la producción y publicación de vídeos. Solo herramientas gratuitas; única excepción de pago, ElevenLabs.
9. **Cierre obligatorio de cada trabajo:** repaso de Google Play, RGPD y legales antes de darlo por acabado (categoría 6).
10. **Métrica que manda:** altas en prueba gratuita de Gestión Integral 7D, no seguidores.

## Cambio del 27-12-2026: comentario en cada vídeo y mejora continua
- Todo vídeo, en todos los canales, lleva un comentario con resumen, pregunta e invitación a comentar.
- Vídeos, perfiles, descripciones e historias se mejoran sin parar según las estadísticas. Detalle: `DIRECTIVA_VIGENTE.md`.

## 4. Cambios del 24-12-2026

### Imagen corporativa: lenguaje visual «oscuro pero propio» (manda desde el 24-12-2026)

Orden del dueño (24-12-2026): «son todas iguales visualmente, no resaltan por nuestra marca, se nota que siguen un patrón de IA». Eligió estilo «oscuro pero propio», «solo colores Neogest», en portadas y por dentro. Vio dos pilotos publicados (Ojo al Timo y Neogest Oficios) y dijo «Sí, a todas». La norma completa está en `02_imagen_corporativa.md`. Resumen:

- Se elimina el molde de IA: texto en degradado, brillos, cristal, píldoras, rejillas de tarjetas con icono, antetítulos en versalitas, frases de plantilla.
- Firma común: paleta Neogest y nada más (fondo #071226 macizo, marino #13305A, turquesa #12B8C8, verde #8DC63F; rojo y ámbar solo como estado); Montserrat con títulos 800/900 enormes en color plano; el circuito de la «N» como estructura (pistas finas con nodos que unen secciones); placas planas de 6 px con filo; botones rectangulares macizos; isotipo «N» + «By Neogest Lab» en cabecera y pie.
- Lo propio de cada app es su composición y su contenido: la portada es el producto (o un ejemplo fiel marcado «Ejemplo»), nunca una rejilla de iconos.
- Documentos imprimibles (facturas, partes, hojas) siguen en blanco.
- Desde el 24-12-2026 las apps llevan icono plano de la misma familia: fondo #071226, símbolo en trazo de circuito turquesa con nodos y un acento verde. Los iconos que pinta la web están en `public/apps/<slug>.webp` de la web.

Aplicado y publicado el 24-12-2026 en: Ojo al Timo, Neogest Oficios, Neogest Bandeja, Gestoría7D, Gestión Integral 7D, Factura7D, Pastillero al Día, Casa al Día, Studio Beats PRO, Beats Studio, Insultator, Patinete al Día, SaniFacil, CajaSegura IA, Copiloto Pro GPS, Neogest Studio, Neogest Redes y la web neogestlab.com.
No aplicado a propósito: AjReparacion Gestión, Son Nasi Gestión y AJ Sistema DEMO (debe seguir fiel al original para demos y capturas).
Pendiente: llevar el mismo lenguaje a las plantillas de vídeo del equipo de redes (solo se rehízo la promo 818 de Ojo al Timo). Hecho el 24-12-2026 (categoría 7).

### Nombres comerciales

- «Factura7D Verifactu» pasa a **Factura7D** a secas (la app no envía registros a Hacienda). Sus facturas ya no imprimen «VERI*FACTU» ni QR; hay un interruptor en el código para volver a mostrarlos el día que envíe.
- Vigentes desde el 24-12-2026: Pastillero al Día (antes MEDICATOR), Casa al Día (antes GH PLUS · Gestión Hogar), Neogest Oficios (antes Neogest Taller), Neogest Bandeja (antes Bandeja Autónoma), Neogest a Medida (antes AJ Sistema, de cara al público), Neogest Recepcionista 24h, Factura7D.
- Las direcciones de las apps no cambian.
- El GPS se llama «Copiloto Pro GPS»: nombre definitivo (decisión del dueño, 24-12-2026). En la plataforma ya se llama así. Las direcciones internas (`/ir/gps-andaluz`, archivos `gps-andaluz-*`) se conservan a propósito para no romper enlaces ya publicados.

### Web

- Las notas internas de producto de la web ya no están en la entidad `Producto`, sino en `ProductoInterno` (solo administrador); la cadena de redes sigue usando `equipo/hechos_verificados.json`.

**27-12-2026, órdenes del dueño:** capítulos nuevos de El Jambo en formato historia (una sola historia, 2-3 personajes, sin noticia ni moraleja); el primer segundo habla al espectador; vídeos de menos de 45 s en todas las redes; «Parte 2» de los 3 mejores capítulos; promos 2 por semana (martes y viernes, 13:40). Detalle: categoría 7.
