# Procedimientos para crear, rehacer y cerrar apps de Neogest Lab

Desglosado de la Biblia el 13-12-2026 para aligerarla: el texto es el mismo, sin cambios. **Se lee solo al crear o rehacer una app o al cerrar un trabajo.** La Biblia (`claude/BIBLIA-NEOGEST-LAB.md`) sigue mandando; aquí solo está el detalle.

## Procedimiento para crear o rehacer una app (orden del dueño, 9-12-2026; validado con SaniFacil)
Es el procedimiento correcto para toda app nueva o rehecha. Quien dirige planifica y delega; no construye.
1. **Inspección en solo lectura** (Sonnet): informe corto de pantallas, datos, flujos, separación entre clientes, planes, problemas de uso y fallos. Sin tocar nada.
2. **Comprobar hechos y normativa** en fuentes oficiales antes de prometer nada. Los valores legales van con su fuente y siempre editables por el cliente.
3. **Preguntar al dueño solo lo que cambia el plan** (qué hace el cliente, dónde, quién la usa y con qué aparato, de qué parte, condiciones comerciales). Lo desconocido se hace configurable.
4. **Plan escrito en un único documento del proyecto:** reglas, decisiones del dueño, estado de partida, fases con su criterio de «hecho», valores verificados y pendientes. Cada orden nueva se anota ahí.
5. **Nombre comercial:** comprobar coincidencias (web, Google Play, dominio). En Base44 el nombre y la dirección son independientes: cambiar el nombre no rompe el enlace; cambiar la dirección sí, y se hace en un solo paso junto con el Centro de Contenido, neogestlab.com y `hechos_verificados.json`, avisando antes al equipo de redes.
6. **Construcción por fases, un agente por fase y siempre en serie** (nunca dos agentes a la vez sobre la misma app), con punto de restauración antes y después, build y lint, y un informe corto de formato fijo (hecho / parcial / no hecho, archivos, lo no verificado, costes y decisiones del dueño):

| Fase | Qué | Modelo |
|---|---|---|
| 1 | Facilidad de uso: alta guiada, registro de un toque, navegación, lenguaje llano, nombre | Sonnet |
| 1B | Diseño y marca 2026: un sistema de diseño único antes de añadir funciones | Sonnet (skills `neogest-marca` y `frontend-design`) |
| 2 | Funciones propias del sector | Sonnet |
| 3 | Avisos y automatismos; todo lo que tenga coste queda preparado y apagado tras un interruptor | Sonnet |
| 4 | Planes en un único archivo, validación en servidor, panel de administración y revisión de seguridad | Opus |
| Repaso | Textos: ningún sector único, restos del nombre antiguo, cierre comercial | Sonnet (toca código); Haiku solo para comprobaciones mecánicas |
| 5 | Revisión visual en móvil y tablet con cuenta de demostración ficticia, arreglos y tutorial en PDF con capturas reales | Sonnet |
| 6 | Publicar y comprobar que carga; actualizar esta biblia (ficha de la sección 3), el Centro de Contenido, la web y `hechos_verificados.json` | Haiku o Sonnet |

7. **«Compila» no es «probado».** Nadie afirma que algo funciona hasta verlo en pantalla; el informe separa siempre lo comprobado de lo no comprobado.
8. **Redes:** si hay piezas en cola con el nombre o las funciones antiguas, se retienen en `revision/` con su motivo (`RETENIDA.md`) y se avisa en la DIRECTIVA §10, en `hechos_verificados.json` (campo `_aviso` de la app) y en el tablón.
9. **Entrega al cliente piloto:** gratis a cambio de hacer de probador; el dueño le activa el plan desde Administración (correo y fecha de fin) y le entrega el tutorial. El vídeo para otros clientes se hace después del piloto, cuando las pantallas ya no cambien.
10. **Si la sesión se corta,** se reanuda el agente desde donde iba; no se relanza la fase desde cero.

## Buenas prácticas al construir (orden del dueño, 9-12-2026)
Reglas que completan el procedimiento de arriba. Se aplican a toda app nueva o rehecha.

**Producto y uso**
- Se empieza por lo que el cliente hace cada día, no por la configuración; lo diario se resuelve de un toque.
- Alta guiada en 3 pasos como máximo, con valores por defecto; lo que no se sabe del cliente queda configurable.
- Lenguaje llano, sin siglas sin explicar; ayuda «?» junto a cada concepto y una pantalla corta «qué es esto y por qué lo necesito».
- Móvil primero y tablet; botones de 48 px o más; contraste AA; estados vacíos que dicen qué hacer.
- Nada se borra a escondidas: los registros se anulan con motivo y quedan visibles.
- Ninguna app se presenta para un solo sector: textos neutros y ejemplos de varios sectores.

**Datos y seguridad**
- Toda entidad nueva nace aislada por cuenta. El administrador ve cuentas y planes, nunca los datos ni los archivos de los clientes.
- Roles, planes y acciones de administración se comprueban en el servidor, nunca solo en el navegador.
- Archivos privados: se guardan como privados y el servidor da el enlace temporal tras comprobar de quién es el archivo.
- Enlaces públicos (por ejemplo, una carta): código largo imposible de adivinar, apagados por defecto y con lista cerrada de campos visibles.
- Sin datos personales en las direcciones web, sin claves en el código y solo los datos mínimos.
- Antes de publicar una app con datos de clientes, revisión de seguridad con Opus.

**Planes y costes**
- Los planes viven en un único archivo de configuración. El plan Gratis es una muestra limitada con publicidad propia marcada como «Publicidad», sin anuncios de terceros ni rastreo.
- Al caducar un plan o una prueba, la cuenta baja a Gratis sin perder datos; lo que exceda queda en solo lectura.
- Plan «Tester» con todo abierto y fecha de fin, que el dueño activa desde Administración con el correo del cliente.
- Ningún precio se inventa. En Android no se muestran planes ni precios.
- Toda función con coste de uso (IA, SMS, llamadas, tareas programadas) nace tras un interruptor apagado y se mide su gasto antes de ofrecerla.

**Calidad**
- Punto de restauración antes y después de cada fase; build y lint sin errores; consola del navegador sin errores.
- Revisión en pantalla (móvil y tablet) con datos ficticios antes de publicar. «Compila» no es «probado».
- Publicar al terminar, abrir la app publicada y comprobar que carga; si falla, volver al punto de restauración.
- Los informes separan siempre lo comprobado de lo no comprobado.

**Contenido con valor legal dentro de la app**
- La app nunca promete cumplimiento («no garantiza pasar una inspección», «no sustituye a tu asesor»).
- Todo valor normativo lleva su fuente oficial y el cliente puede editarlo; las periodicidades que son consejo se marcan como sugerencia.
- Los documentos que genera la app llevan el aviso de que el titular debe revisarlos.
- La lista legal de la sección 6 («Lista legal para toda app nueva») se repasa antes de entregar.

**Nombre, dirección y tiendas**
- Comprobar coincidencias del nombre (web, tiendas, dominio, marca) antes de decidir.
- En Base44 el nombre y la dirección son independientes; cambiar la dirección rompe enlaces y se coordina.
- El identificador de una app Android queda fijo al publicarla en Google Play: se decide antes de subirla.

**Documentación y entrega**
- Un único documento de plan por proyecto, con cada orden del dueño anotada.
- Al terminar: ficha de la app en esta biblia, Centro de Contenido, web y `hechos_verificados.json` al día el mismo día.
- Tutorial en PDF con capturas reales y datos ficticios, sin correos ni datos reales a la vista.

**Permisos**
- Publicar, crear cuentas, borrar datos y cambiar direcciones son acciones sensibles: si la sesión las bloquea, el agente no las rodea y pide el visto bueno expreso del dueño.

## Lista legal para toda app nueva (orden del dueño, 9-12-2026)
Lista de comprobación interna, contrastada con fuentes oficiales (boe.es, aepd.es, agenciatributaria.gob.es, support.google.com/googleplay) el 9-12-2026; no sustituye al asesoramiento jurídico. Lo que no se pudo confirmar va como «Sin confirmar: consultar con asesoría». Lo ya exigido (textos, cierre de cada trabajo, correcciones) está en los apartados de arriba y abajo; aquí solo se añade lo que falta.
1. **Aviso legal:** nombre o razón social, domicilio, correo, NIF y datos del Registro Mercantil, siempre accesibles, y precios con la indicación de si llevan impuestos (LSSI, art. 10). Titular y correo: ver «Titular y correo legal».
2. **Política de privacidad, al recoger los datos:** quién es el responsable y cómo contactarle, para qué y con qué base jurídica, destinatarios, envíos fuera de la UE, plazo de conservación, derechos, retirada del consentimiento, reclamación ante la AEPD, si dar los datos es obligatorio y si hay decisiones automatizadas (RGPD, art. 13; si los datos vienen de otra fuente, art. 14). Vale dar primero lo básico y enlazar el resto (LOPDGDD, art. 11).
3. **Cookies y almacenamiento en el aparato:** informar y pedir consentimiento antes de usar lo que no sea estrictamente técnico (LSSI, art. 22.2). Según la guía de la AEPD de mayo 2024: seguir navegando no vale, rechazar ha de ser tan fácil como aceptar, sin casillas premarcadas y con retirada igual de sencilla. La guía no nombra el almacenamiento local del navegador: Sin confirmar; por prudencia se declara igual.
4. **Encargado del tratamiento:** si el cliente carga datos de su personal o de sus clientes, Neogest Lab es encargado y necesita contrato de encargo con objeto, duración, finalidad, tipo de datos y obligaciones; los subencargados, con autorización previa por escrito del cliente y las mismas obligaciones (RGPD, art. 28). Los contratos ya hechos están en «Correcciones aplicadas».
5. **Registro, seguridad y brechas:** registro de actividades, también el del encargado; las organizaciones de menos de 250 personas quedan fuera salvo tratamiento no ocasional, con riesgo o con datos especiales, así que las apps lo llevan (RGPD, art. 30). Medidas de seguridad acordes al riesgo (art. 32). Brecha: aviso a la AEPD sin dilación y, si es posible, en 72 horas, salvo riesgo improbable; el encargado avisa antes al responsable (art. 33); a la persona afectada solo si el riesgo es alto (art. 34).
6. **Condiciones y contratación con consumidores (no con empresas):** antes de contratar a distancia, informar de características, identidad y dirección, precio con impuestos, duración, renovación y condiciones de baja (con renovación automática de plazo fijo, avisar 15 días antes de que venza el plazo para no renovar), y de si hay desistimiento (TRLGDCU, arts. 97 y 98). Desistimiento de 14 días naturales sin dar motivo y sin penalización, con excepciones, como el servicio ya prestado con consentimiento expreso previo (arts. 102 a 104). «Sin permanencia» es política comercial, no exigencia legal.
7. **Alta con casilla no premarcada:** el consentimiento exige una acción afirmativa clara; las casillas ya marcadas no valen (LOPDGDD, art. 6.1; RGPD, considerando 32). El responsable debe poder demostrarlo, por eso se guardan versión y fecha (RGPD, art. 7.1); se presenta separado de otros asuntos y se retira tan fácil como se da (art. 7.2 y 7.3). No se condiciona el contrato a consentimientos sin relación con él (LOPDGDD, art. 6.3).
8. **Borrar la cuenta y descargar los datos:** derecho de supresión (RGPD, art. 17) y de portabilidad en formato estructurado y de lectura mecánica cuando el tratamiento se basa en consentimiento o contrato (art. 20). Para Android, además, desde la app y desde una web: punto 16.
9. **Menores:** el consentimiento propio vale desde los 14 años; por debajo, hace falta el de quien tenga la patria potestad o la tutela (LOPDGDD, art. 7).
10. **Salud y otros datos especiales:** tratamiento prohibido salvo excepción, por ejemplo consentimiento explícito (RGPD, art. 9.1 y 9.2.a). Evaluación de impacto antes de empezar si el riesgo es alto, y en particular con tratamiento a gran escala de estos datos (art. 35.1 y 35.3.b).
11. **Inteligencia artificial:** nadie ha de quedar sujeto a una decisión solo automatizada con efectos jurídicos o similares (RGPD, art. 22.1). Reglamento de IA (UE 2024/1689, art. 50): avisar de que se habla con una IA salvo que sea evidente (apdo. 1); marcar de forma legible por máquina el contenido sintético que genere el sistema (apdo. 2); quien lo despliega avisa de las ultrasuplantaciones y de los textos de interés público generados sin revisión editorial (apdo. 4); el aviso va en la primera interacción (apdo. 5). Fecha: aplicable desde el 2-8-2026 (art. 113); el Reglamento (UE) 2026/1744 dio hasta el 2-12-2026 solo para el marcado del apdo. 2 en sistemas ya comercializados antes del 2-8-2026. Si en cada app Neogest Lab es «proveedor» o solo «responsable del despliegue»: Sin confirmar: consultar con asesoría.
12. **Comunicaciones comerciales:** identificables como tales y con remitente identificable (LSSI, art. 20); prohibido enviarlas sin que se hayan pedido o autorizado, salvo a clientes con contrato previo y sobre productos propios similares (art. 21); baja sencilla y gratuita al recoger el dato y en cada envío, con dirección de correo válida (arts. 21.2 y 22.1).
13. **Facturación (Verifactu):** Real Decreto 1007/2023, ampliado por el Real Decreto-ley 43/2026 (24-11-2026). Según la AEAT (nota del 25-11-2026), quienes usen sistemas de facturación deben tenerlos adaptados antes del 6-10-2028; las fechas anteriores (1-1-2027 y 1-7-2027) quedan superadas. Los fabricantes y vendedores de software que no cumpla las especificaciones pueden ser sancionados (Ley General Tributaria, art. 201 bis, citada por la AEAT). Sin confirmar: convalidación del decreto-ley, plazo propio de los productores y excepciones.
14. **Propiedad intelectual y marcas:** licencias de fuentes, imágenes, música y librerías, y ninguna marca ajena (Real Decreto Legislativo 1/1996; Ley 17/2001 de Marcas). Artículos concretos: Sin confirmar.
15. **Accesibilidad:** la ley alcanza a los servicios de comercio electrónico prestados a consumidores (Ley 11/2023, título I, art. 2.2.f), en vigor desde el 28-6-2025. Quedan exentas las microempresas que presten servicios (art. 3.3): menos de 10 personas y hasta 2 millones de euros de facturación o de balance. Si el titular lo es: Sin confirmar: consultar con asesoría. Nivel AA como práctica propia, no como exigencia de la norma.
16. **Google Play:** política de privacidad en la ficha y dentro de la app, formulario de seguridad de los datos exacto (incluidas las librerías), datos solo los necesarios y cifrados al viajar (User Data policy); eliminación de cuenta dentro de la app y con enlace web declarado en el formulario, avisando de lo que se conserve y por qué (política de eliminación de cuentas). Detalle arriba, en «Cierre obligatorio de cada trabajo».
17. **Normativa del sector del cliente:** citar la norma con su fuente oficial y no afirmar que la app sustituye sus obligaciones (ver sección 8, «Contenido con valor legal dentro de la app»).
