# Briefing del día · 07/12/2026 (Estratega de monetización; lo leen guionista_gemini.py y creador_api.py)
Fuentes: DIRECTIVA §0.9, revisión del Supervisor del 05/12 (equipo/revision_monetizacion.md, con el experimento arrancado el 06/12), estadisticas.json (07/12 04:12 UTC), atascos.md (07/12 01:14 UTC), hechos_verificados.json.

## (a) Ganchos de las 3 mejores piezas (se copia la ESTRUCTURA, nunca las frases)
Medido en estadisticas.json, vistas por hora desde la publicación (30 reels de 7 días; solo hay 1 compartido y 2 guardados en toda la semana).
1. «Cuando el vecino te pide la clave del wifi» (05/12 21:09): 1.284 vistas en 31 h, la mejor con diferencia. Estructura: «Cuando <vecino/persona cercana> <pide cosa cotidiana>» + «Mándaselo al <vecino> que ya sabes» + pregunta de una palabra sobre un detalle concreto.
2. «Cuando dicen de dividir la cuenta igual» (06/12 09:09): 392 vistas en 19 h. Estructura: «Cuando <alguien> propone <reparto injusto de dinero>»; el dinero entre personas cercanas.
3. «Cuando el cuñado arregla la cisterna» (06/12 17:09): 180 vistas en 11 h. Estructura: persona + arreglo doméstico que sale caro.
Provisional (solo 6 h): «Cuando la nevera es un experimento bacteriológico» (168 vistas, 26,7/h). Común: situación doméstica o de dinero en ≤ 10 palabras, persona concreta, humor negro. Las promos de app siguen perdiendo al 81-94 % en 5 s: abren con una situación así (autónomo/pyme, datos ficticios) y la app la resuelve en pantalla.

## (b) Enlace medible (app líder gestion-integral-7d; base https://centro-de-contenido-apps-2f0a3cd6.base44.app/solicitar?app=gestion-integral-7d&src=<canal>)
- Instagram: el pie de un reel NO es clicable (0 visitas con src=instagram). El enlace va en el perfil con src=bio (ya cambiado el 06/12). En el pie, solo el cierre (c), sin URL y con saltos de línea reales.
- YouTube: descripción con src=youtube (única red con visitas: 8 entre 30/11 y 05/12). Nunca en el comentario fijado.
- TikTok: src=tiktok. Facebook: el enlace NO va en el texto; solo en el primer comentario (lo pone facebook.py) con src=facebook.
- Pieza de humor sin app propia: su 3 s final es de gestion-integral-7d. Cada post.json guarda la app a la que lleva.

## (c) Cierre obligatorio
«Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso». Excepción Factura7D: «Pruébala gratis: 2 facturas al mes, sin permanencia». Los 3 s finales del vídeo: «Pide tu prueba gratuita: enlace en el perfil». Prohibido «comenta X y te envío» y «palabra clave → DM».

## (d) Experimento de conversión de la semana 06-12/12 (regla fijada antes del dato; del Supervisor)
- Cambio: perfil de Instagram con …/solicitar?app=gestion-integral-7d&src=bio (arrancado 06/12); 3 s finales «Pide tu prueba gratuita: enlace en el perfil»; se quita la URL del pie.
- Lectura el 12/12 en Clic con utm=bio: ≥ 5 visitas y ≥ 1 solicitud real → se extiende a todas las piezas. 1-4 visitas y 0 solicitudes → una semana más y el cierre de la promo pasa a la situación «catálogo en PDF». 0 visitas → se descarta el método.
- Sigue el brazo A/B de la promo 13:40 (situación en el fotograma 0 frente a escaparate; gana por solicitudes con src, nunca por vistas).
- Aviso: el perfil muestra un segundo enlace (probablemente neogestlab.com) que puede restar clics.

## (e) Corregir hoy
- INCUMPLIDO: los 25 de 30 reels de la semana, incluidos los de 06/12 21:10 y 21:55 (ya con el experimento en marcha), siguen llevando la URL con src=instagram en el pie. Quitarla: solo el cierre (c), sin URL.
- 572 (sale hoy 19:40) y 574 (08/12 12:40), rechazadas por gancho: reescribir solo la 1.ª réplica como pregunta/acusación de 4-7 palabras con dinero, culpa o plazo, que Neo conteste al final (modelo: «¡Cincuenta euros por yoga! ¿Quién autorizó esto?», pieza 590, aprobada con 92-93). Lo mismo en 582 y 585; 583: la locución no dice lo que el guion («Mío. Regalo sostenible…»): regrabar; 589: falta una segunda risa con mecanismo.
- Promos de app: gancho de situación en el fotograma 0; la app resuelve en pantalla.
- Pie truncado en Patinete al Día y Neogest Taller: comprobar que el cierre exacto llega entero.
- Solo funciones de hechos_verificados (gestion-integral-7d: presupuesto→pedido→albarán numerado→factura con IVA por línea, PDF, enlace de pago, cartera ABC, importar catálogo). Nunca: Verifactu, agentes que actúan solos, contabilidad o impuestos, app nativa, ERP, plazos de cobro garantizados.
