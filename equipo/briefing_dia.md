# Briefing del día · 06/12/2026 (Estratega de monetización; lo leen guionista_gemini.py y creador_api.py)
Fuentes: DIRECTIVA §0.9, aprendizaje_semana.md (05/12 15:57 UTC, sin regenerar), estadisticas.json (06/12 01:54 UTC), revisión del Supervisor del 05/12 (guardada en el proyecto; no llegó a subirse al repo), hechos_verificados.json, atascos.md.

## (a) Ganchos de las 3 mejores piezas (se copia la ESTRUCTURA, nunca las frases)
1. «Paquete entregado» (IG 18 vistas/h, YT 55): «Cuando <el sistema dice que ya está hecho> y tú no tienes nada». Promesa incumplida cotidiana + culpable inesperado + pregunta de una palabra.
2. «Salsas en la nevera» (YT 39/h): «Así empieza: cuando solo hay <objeto absurdo> en <sitio de casa>». Carencia visible desde el fotograma 0, sin explicar.
3. «Cuñado y la cisterna» (IG 5,4/h): «Así empieza: cuando <alguien> arregla <cosa de casa>». Persona + arreglo que sale caro.
Común: situación doméstica o de dinero en ≤ 10 palabras, humor negro. Las promos de app rinden 0,05× la media en YT y las del 04/12 perdieron al 81-94 % en 5 s: la promo de 13:40 abre con una situación así (autónomo/pyme, datos ficticios) y la app lo resuelve en pantalla.
Hoy no hay ganador estadístico nuevo entre los reels de humor (todos 120-150 vistas): no cambiar la estructura.

## (b) Enlace medible (app líder: gestion-integral-7d; base https://centro-de-contenido-apps-2f0a3cd6.base44.app/solicitar?app=gestion-integral-7d&src=<canal>)
- Instagram: el pie de un reel NO es clicable (0 visitas con src=instagram). El enlace va en el perfil con src=bio (lo cambia el dueño; ver pendiente). En el pie, solo el cierre (c); no repetir la URL cruda ni `\n` literales.
- YouTube: en la descripción, src=youtube (única red con visitas: 8 desde el 30/11). Nunca en el comentario fijado.
- TikTok: src=tiktok. Facebook: el enlace NO va en el texto; solo en el primer comentario (lo pone facebook.py) con src=facebook.
- Pieza de humor sin app propia: su 3 s final es de gestion-integral-7d. Cada post.json guarda la app a la que lleva.

## (c) Cierre obligatorio
«Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso». Excepción Factura7D: «Pruébala gratis: 2 facturas al mes, sin permanencia». Los 3 s finales del vídeo: «Pide tu prueba gratuita: enlace en el perfil». Prohibido «comenta X y te envío» y «palabra clave → DM».

## (d) Experimento de conversión de la semana 06-12/12 (regla fijada antes del dato; del Supervisor)
- Cambio: el perfil de Instagram lleva …/solicitar?app=gestion-integral-7d&src=bio; los 3 s finales dicen «Pide tu prueba gratuita: enlace en el perfil»; se quita la URL del pie.
- Lectura el 12/12 en Clic con utm=bio: ≥ 5 visitas y ≥ 1 solicitud real → se extiende a todas las piezas. 1-4 visitas y 0 solicitudes → una semana más y el cierre de la promo pasa a la situación «catálogo en PDF». 0 visitas → se descarta el método.
- Sigue en pie el brazo A/B de la promo 13:40 (situación en el fotograma 0 frente a escaparate; gana por solicitudes con src, nunca por vistas).
- Condición: no empieza a contar hasta que el dueño cambie el enlace del perfil.

## (e) Corregir hoy (Supervisor y atascos.md)
- Pie de reel con URL no clicable y `\n` literales (reel de las 11:09 del 05/12): sin URL y con saltos de línea reales.
- Promos de app: gancho de situación en el fotograma 0; la app resuelve en pantalla; abandono al 81-94 % en 5 s es el problema.
- 572 y 574 (jambo, rechazadas, salen 07-08/12): reescribir solo la 1.ª réplica del gancho como pregunta/acusación de 4-7 palabras con dinero, culpa o plazo, que Neo conteste al final (modelo: estructura 1).
- Pie truncado en Patinete al Día y Neogest Taller: comprobar que el cierre exacto llega entero.
- Solo funciones de hechos_verificados (gestion-integral-7d: presupuesto→pedido→albarán numerado→factura con IVA por línea, PDF, enlace de pago, cartera ABC). Nunca: Verifactu, agentes que actúan solos, contabilidad o impuestos, app nativa, ERP, plazos de cobro garantizados.
