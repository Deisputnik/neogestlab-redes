<!-- Categoría de la Biblia de Neogest Lab. Índice: BIBLIA_NEOGEST_LAB.md -->

(22-12-2026, orden del dueño: se retira "Pide tu prueba gratuita" de todos los sitios)
## 3 (continuación). Catálogo de aplicaciones: fichas

### 3.2 Fichas

#### Gestión Integral 7D
- **Qué es:** gestión comercial para autónomos y pymes de cualquier sector.
- **Para quién:** autónomos y pymes.
- **Estado:** factura; aloja el kit de marca 2026.
- **Funciones comprobadas:** clientes, agenda y ruta del día con GPS y control de visitas; presupuesto→pedido→albarán→factura con PDF; cobros online (Stripe, TPV con Bizum, transferencia); compras/stock/márgenes; agentes IA que proponen y el usuario aprueba; importación de catálogo con IA (PDF/Excel); chat de soporte; marca propia en documentos.
- **Lo diferencial:** sin dato en promos_diferenciales (solo «sacar de hechos_verificados»: IA, cámara, enlaces de pago, automatizaciones).
- **Planes y precios:** 19 €/usuario/mes; 15 €/usuario/mes anual (180 €/usuario/año); soporte prioritario y formación 49 €/empresa/mes; implantación opcional 690 €; máx. 50 usuarios; prueba 7 días sin tarjeta ni permanencia.
- **Prohibido afirmar:** Verifactu/certificado (su FAQ dice que NO sustituye a un sistema certificado); planes múltiples.
- **CTA:** «Todo un mundo de apps, hecho para ti.»
- **Android:** dentro de una app de Android (paquete `com.neogestlab.*`) no se muestran planes ni precios. Aún no hay app de Android publicada: no afirmar que existe.
- **Notas:** métrica que manda: altas en prueba. Precios en `src/lib/planes.js`.

#### Factura7D (antes Factura7D Verifactu)
- **Qué es:** facturación para autónomos y pymes; no envía registros a la AEAT.
- **Para quién:** autónomos y pymes.
- **Estado:** operativa, PWA/Android.
- **Funciones comprobadas:** facturas con huella SHA-256 encadenada; «Verificar integridad»; rectificativas, tickets F2 y sustitución F3; retención IRPF y exenciones de IVA; clientes; exportación CSV/JSON; envío opcional a Gestoría7D.
- **Lo diferencial:** huella encadenada y verificación en un clic.
- **Planes y precios (sin IVA):** Gratis 2 facturas completas/mes; Autónomo 14,90 €/mes (12,90 anual) + alta 29 €; Pro 29,90 (24,90) + alta 49 €. Sin prueba de X días: el gancho es el plan Gratis.
- **Prohibido afirmar:** que las facturas son «Verifactu» o llevan QR; «envía a la AEAT» (`ENVIO_AEAT_ACTIVO = false`); «certificada/homologada»; integración con 7D como hecho («próximamente»); pagos online; precios 5,90/12,90; «10 facturas».
- **CTA:** plan Gratis (sin dato de fórmula literal).
- **Material retirado (24-12-2026):** en la web se han retirado el vídeo corto de la ficha y la voz del primer paso de la demo porque mencionaban QR y VERI*FACTU; no reutilizar ese material hasta regrabarlo. Siguen valiendo las reglas de arriba: no afirmar envío a la AEAT, leyenda VERI*FACTU ni QR.
- **Notas:** Google Play: no hay constancia de publicación. Obligación futura (Verifactu): antes del 6-10-2028 (categoría 8b, «Lista legal», punto 13); no citar fechas de 2027.

#### Gestoría7D
- **Qué es:** «tu gestoría en una app»: calcula y prepara, presenta el usuario.
- **Para quién:** particulares, autónomos, sociedades/pymes y gestorías.
- **Estado:** operativa; se promociona desde 15-11-2026.
- **Funciones comprobadas:** libros con lectura IA que el usuario confirma; modelos 303, 130, 111, 115, 390 (347, 180, 190 informativos); calendario fiscal; Renta, alquileres, trámites; sociedades (202, 200); nóminas (hasta 5 trabajadores); banco; multicliente (50 clientes) y portal; importa de Factura7D.
- **Calendario laboral:** festivos nacionales de 2026 y de 2027 (2027: 10 fechas, Resolución de 8-10-2026 de la Dirección General de Trabajo, BOE-A-2026-21254). No lleva festivos autonómicos ni locales: no afirmar que los incluye.
- **Lo diferencial:** lectura IA de facturas/tickets; notificaciones oficiales con resumen, plazo y borrador; conciliación de extracto (CSV, Excel, Norma 43).
- **Planes y precios (sin IVA):** Gratis (modo prueba con topes); Particular 3,90 €/mes (3,25 anual); Autónomo 9,90 (8,25), 60 lecturas IA; Sociedad/Pyme 24,90 (20,75), 150; Gestoría desde 49 (40,75), 500, activación manual.
- **Prohibido afirmar:** presentar ante AEAT/SS/SEPE; sustituir al gestor; que la AEAT acepta sus ficheros; Google Play; pago con tarjeta.
- **CTA:** «prueba el plan Gratis sin tarjeta, sin datos bancarios y sin compromiso».
- **Notas:** Android sin contratación (política de pagos).

#### Neogest Secretario
- **Qué es:** panel del asistente de voz y texto «secretario total» del dueño del negocio.
- **Para quién:** autónomos y pymes (no atiende al público: eso es Neogest Recepcionista 24h).
- **Estado:** en lanzamiento con demostración guiada de 30 min; sin prueba gratuita; panel en desarrollo; probado solo en pruebas propias.
- **Funciones comprobadas:** Inicio, Chat, Aprobaciones, Bandeja con triaje, Contactos y leads, Agenda, Aprendizaje, Configuración; MFA; nada externo sale sin proponer, leer literal y confirmar; permisos 0-3.
- **Lo diferencial:** sin dato.
- **Planes y precios (sin IVA, sin cobro implementado):** Esencial 79 €/mes (69 anual), alta 290 €; Pro 129 (109), alta 490 €; Negocio desde 199 (169), alta desde 1.190 €; A medida con presupuesto.
- **Prohibido afirmar:** WhatsApp/Gmail operativos sin conectar; envío autónomo; funcionamiento sin motor; prueba gratuita; verificado con clientes reales.
- **CTA:** «Quiero conocerla» (neogestlab.com).
- **Notas:** motor externo (Pipecat). Prueba de voz real pendiente.

#### Neogest Oficios (antes Neogest Taller)
- **Qué es:** gestión de talleres pequeños, multi-taller.
- **Para quién:** talleres pequeños.
- **Estado:** sin planes, precios, Stripe ni prueba; demo en preparación (encargo 712).
- **Funciones comprobadas:** órdenes con estados (Recibido a Entregado); clientes; mano de obra y material con IVA 21 % configurable; presupuesto imprimible/factura; aviso por WhatsApp prellenado; panel; MFA.
- **Lo diferencial:** sin dato.
- **Planes y precios:** sin precio definido.
- **Prohibido afirmar:** Verifactu («facturas simples… todavía no homologadas»); multi-trabajador; stock; citas; cámara/IA; precios.
- **CTA:** «Probar ahora» (landing).
- **Notas:** solo con demo y ficha.

#### Neogest Bandeja (antes Bandeja Autónoma)
- **Qué es:** clasifica y procesa correos y formularios y ejecuta la acción.
- **Para quién:** negocios con correo y formularios entrantes (sin dato de segmento).
- **Estado:** la más madura de las nuevas; sin cobro online.
- **Funciones comprobadas:** entrada por Gmail, formulario embebible o webhook (Zapier/Make/n8n); extrae importe, fecha, nombre, correo; registra, responde con plantilla o avisa; pide aprobación si la confianza es baja; reglas, plantillas, RGPD.
- **Lo diferencial:** sin dato.
- **Planes y precios (sin IVA, aprobados 6-12-2026):** Demo gratis 15 mensajes/mes; Esencial 24 €/mes (240/año) 300 msg; Profesional 49 (490) 1.500 + IA 300; Negocio 99 (990) 5.000 + IA 1.500.
- **Android:** dentro de una app de Android (paquete `com.neogestlab.*`) no se muestran planes ni precios. Aún no hay app de Android publicada: no afirmar que existe.
- **Prohibido afirmar:** cobro online; lectura de WhatsApp; IA sin aprobación en dudosos; cifras de ahorro.
- **CTA:** «Prueba» = plan Demo, no la frase «prueba gratuita sin tarjeta».
- **Notas:** ficha de repo sin la URL rellenada.

#### Patinete al Día
- **Qué es:** utilidad gratuita de una pantalla sobre el registro de patinetes.
- **Para quién:** propietarios de patinete.
- **Estado:** publicada (v2.0 permanente).
- **Funciones comprobadas:** cuenta atrás al 22-1-2027; checklist de 4 pasos (certificado, registro DGT, etiqueta, seguro); ficha del patinete; «Mis vencimientos» (hasta 50); datos solo en el navegador.
- **Lo diferencial:** sin dato.
- **Planes y precios:** gratuita.
- **Prohibido afirmar:** oficial/DGT o asesoría legal; avisos o notificaciones; nube; que registre el patinete; cifras de propietarios.
- **CTA:** bloque a la prueba de 7D (sin tarjeta, sin datos bancarios y sin compromiso).
- **Notas:** ventana fuerte hasta 22-1-2027; luego pieza post-plazo.

#### Copiloto Pro GPS (antes GPS Andaluz / GPS Libre; 24-12-2026)
- **Qué es:** navegador con OpenStreetMap + OSRM e interfaz tipo Google Maps.
- **Nombre:** el visible en la app y en la web es «Copiloto Pro GPS». En la plataforma la app figura como «GPS Libre» y sus archivos de marca como «gps-andaluz». Pendiente de que el dueño decida el nombre definitivo; hasta entonces, en textos y vídeos se usa «Copiloto Pro GPS».
- **Para quién:** conductores; tono de ocio y humor.
- **Estado:** v2 publicada el 7-12-2026; se puede promocionar.
- **Funciones comprobadas (7-12-2026):** búsqueda de sitios y rutas; favoritos; voz andaluza (3 acentos); modo guía turístico; compartir el viaje en directo; avisos de radares y de tráfico; avisos de otros conductores; aviso de zonas de bajas emisiones y de descanso; recuerda dónde aparcaste; música y radio; mapas y capas; rutas privadas con login y consentimiento RGPD. Detalle literal en `equipo/hechos_verificados.json` (`apps.gps-andaluz`).
- **Comprobado en el código (24-12-2026; `src/lib/avisos.js`, `src/lib/capasExtra.js`, `src/hooks/useAvisos.js`):** navegación GPS con indicaciones por voz; avisos por voz de radares fijos y de tramo (datos de OpenStreetMap) y de radares móviles que marca la comunidad.
- **Lo diferencial:** sin dato.
- **Planes y precios:** gratuita.
- **Prohibido afirmar:** «sin registro» (nunca); «gasolina más barata»; multas u horarios de zonas de bajas emisiones; comparaciones con marcas o «el mejor»; que avisa de TODOS los radares, que evita multas o cualquier cifra o cobertura de radares.
- **CTA:** «Todo un mundo de apps, hecho para ti.»
- **Notas:** gancho viral. SÍ se puede decir «gratis» (es gratuita pero pide cuenta) y NUNCA «sin registro» (nota de la ficha del producto, 24-12-2026).

#### Pastillero al Día (antes MEDICATOR)
- **Qué es:** citas médicas y medicación para personas mayores.
- **Para quién:** mayores y cuidadores.
- **Estado:** operativa; demo con usuario ficticio «Carmen».
- **Funciones comprobadas:** Mis pastillas, calendario de citas (imprimir mes), hoja para el médico, escáner de código de barras, lectura de parte, farmacia, constantes, copia de seguridad, alergias, consentimiento RGPD.
- **Lo diferencial:** cámara escanea la caja y trae datos de CIMA (AEMPS); lectura de recetas e informes en el móvil (en las promos no se dice «IA»: lo manda la directiva, sección 7); alerta roja de alergias y de componentes repetidos; modo «Muy fácil».
- **Avisos:** GitHub Actions no sirve de reloj para esta cuenta: el 24-12-2026 no disparó ni una vez lo programado en más de 5 horas. Por decisión del dueño («base44 cada 20 min»), el reloj está en Base44: flujo «Avisos Pastillero al Día» cada 20 minutos y «Avisos Casa al Día» una vez al día a las 08:10 (Europe/Madrid). Verificado con dos ejecuciones programadas reales el 24-12-2026 (19:00 y 19:20 UTC). Coste medido: 0,2 créditos por ejecución (unos 440 al mes Pastillero, unos 6 Casa al Día). El repositorio `Deisputnik/avisos-apps` queda de respaldo. Falta ver llegar un aviso real a un móvil: hasta entonces, no prometer avisos en publicidad.
- **Planes y precios:** gratuita.
- **Prohibido afirmar:** diagnóstico, «sustituye al médico», promesas de salud; modo cuidador como función disponible; avisos garantizados al móvil o a familiares; el ciclo no es método anticonceptivo.
- **CTA:** sin dato.

#### Casa al Día (antes GH PLUS · Gestión Hogar)
- **Qué es:** finanzas del hogar.
- **Para quién:** particulares y parejas.
- **Estado:** PWA v1.0.0.
- **Funciones comprobadas:** saldo y dinero disponible, gastos fijos, nóminas/pagas extra/embargos, préstamos, importación CSV, recibos, escaneo, gasto de hijos, hogar compartido con código, MFA.
- **Lo diferencial:** sin dato.
- **Avisos:** el reloj está en Base44 (flujo «Avisos Casa al Día», una vez al día a las 08:10, Europe/Madrid) desde el 24-12-2026. Falta ver llegar un aviso real a un móvil: hasta entonces, no prometer avisos en publicidad.
- **Planes y precios:** gratis, sin precio definido.
- **Prohibido afirmar:** conexión bancaria (solo CSV).
- **CTA:** sin dato.
- **Notas:** datos financieros reales: capturas solo con cuenta de pruebas ficticia (crear usuario demo requiere visto bueno del dueño).

#### SaniFacil
- **Qué es:** registros de autocontrol APPCC.
- **Para quién:** hostelería y alimentación.
- **Estado:** en rehacer (orden del dueño, 9-12-2026). No se producen promos ni se prometen funciones hasta que `equipo/hechos_verificados.json` (`apps.appcc-facil`) tenga las funciones nuevas.
- **Funciones comprobadas:** sin dato.
- **Lo diferencial:** sin dato.
- **Planes y precios (sin IVA):** Gratis; Local 14,99 €/mes (12,49 anual), confirmado el 10-12-2026.
- **Prohibido afirmar:** garantía de inspección; que sustituye al plan APPCC.
- **CTA:** sin dato.
- **Notas:** la dirección actual dejará de funcionar al pasar a la de SaniFacil: habrá que cambiar el enlace en la web, el Centro, las bios y las descripciones.

#### Neogest Studio (interna)
- **Qué es:** estudio de vídeo interno con login.
- **Para quién:** uso interno de Neogest Lab.
- **Estado:** sin planes; no se vende.
- **Funciones comprobadas:** editor por escenas y plantillas, voces (Piper, propia, subida, ElevenLabs), subtítulos Whisper, música con ducking, MP4 1080x1920/1920x1080 solo desde Chrome/Edge de escritorio.
- **Lo diferencial:** no aplica.
- **Planes y precios:** ninguno.
- **Prohibido afirmar:** que se vende; exporta desde móvil; IA generativa de vídeo.
- **CTA:** no aplica.
- **Notas:** regla de voz: ElevenLabs solo en guiones definitivos; borradores con Piper. Pendiente: cambiar la taza «NL» al logo 2026.

#### Insultator
- **Qué es:** soundboard de humor.
- **Para quién:** público general, sin cuenta.
- **Lema:** «Humor sin anestesia» (recuperado el 24-12-2026).
- **Estado:** operativa; 6 capturas reales.
- **Funciones comprobadas:** categorías, buscador, favoritos, atajos, volumen, packs, Loop Studio, voz del navegador; admin sube voces.
- **Lo diferencial:** sin dato.
- **Planes y precios:** gratuita.
- **Prohibido afirmar:** voces grabadas sin comprobar.
- **CTA:** sin dato.
- **Notas:** frases de humor negro muy duras: nunca en promoción.

#### Studio Beats PRO
- **Qué es:** estudio musical.
- **Para quién:** sin dato.
- **Estado:** pausado comercialmente.
- **Funciones comprobadas:** SongStudio (Suno), multipista, DJ, vocal, biblioteca, exportación WAV/stems.
- **Lo diferencial:** sin dato.
- **Planes y precios:** todo gratis hoy (`FREE_FOR_ALL = true`); «Gratis» y «Pro» sin precio.
- **Prohibido afirmar:** precio o plan de pago.
- **CTA:** sin dato.
- **Notas:** no usar su logo como referencia de marca.

#### Neogest a Medida (antes AJ Sistema; AjReparacion Gestión)
- **Qué es:** sistema de gestión del taller, comercializado como sistema a medida.
- **Para quién:** negocios que quieran un sistema a medida.
- **Estado:** en uso real con datos sensibles.
- **Funciones comprobadas:** sin dato (sacar de `hechos_verificados`).
- **Lo diferencial:** sin dato.
- **Planes y precios:** sistema a medida desde 2.900 € (ver 5).
- **Prohibido afirmar:** nada sacado de la original.
- **CTA:** «Quiero conocerla» (neogestlab.com).
- **Notas:** original intocable; demos, capturas y marca solo en AJ Sistema DEMO.

#### Centro de Contenido Apps y AJ Web
- Son las webs de la sección 4. Centro: pública, entidad Producto con ficha por app; 18 apps con icono neón. AJ Web: no tocar.

#### CajaSegura IA, Son Nasi Gestión
- **Qué es:** apps por documentar; funciones sin inspeccionar.
- **Estado:** estilo 2026 aplicado el 6-12-2026; sin demo; en pruebas, no promocionar.
- **Prohibido afirmar:** cualquier función hasta inspeccionar vía MCP.
Notas internas de riesgo: en la Biblia privada de Neogest Lab (no se publican en este repositorio).

#### Neogest Recepcionista 24h (antes Recepcionista 24h; servicio)
- **Qué es:** asistente telefónico con IA (IONOS) contratado, configurado y mantenido por Neogest Lab para cada cliente.
- **Para quién:** negocios que quieren que les cojan el teléfono.
- **Estado:** precios propuestos por Claude, pendientes de confirmar por el dueño. Producto del Centro 6afb421703366f1f7ba05d58.
- **Funciones comprobadas:** las que anuncia IONOS (24/7, desvío, calendario, resumen por correo); asistente de demostración del taller.
- **Planes y precios:** sin precio fijado; no inventar. Propuesta: alta 290 €; Ilimitado 190 €/mes; 100 llamadas 150 €/mes; pack con web alta 990 € y 229 €/mes.
- **Prohibido afirmar:** nombrar al proveedor; usar el número directo del asistente (+34 941 681 571); llamadas de clientes.
- **CTA:** «Quiero conocerla» (neogestlab.com).
- **Notas:** contrato a nombre del cliente. Sin confirmar si IONOS permite revender.

#### Soporte por tickets (módulo común)
- **Qué es:** botón flotante de ayuda en las apps; ticket y chat con aviso por correo a ajreparcion@gmail.com.
- **Estado:** publicado el 15-11-2026 en las apps del Centro (no en AjReparacion Gestión, DEMO, copias ni pruebas); Gestoría7D tiene sistema propio.
- **Precio:** ninguno; no es producto de venta.
- **Notas:** los correos a clientes solo llegan si están registrados en la app. Panel en `/soporte-admin`.
