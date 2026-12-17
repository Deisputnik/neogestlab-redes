# Briefing del día · 17/12/2026 (Estratega de monetización; lo leen guionista_gemini.py y creador_api.py)
Fuentes: DIRECTIVA §0.9, revisión del Supervisor 16/12 22:13 UTC, estadisticas.json (17/12 03:31 UTC), aprendizaje_semana.md (16/12 17:38 UTC), hechos_verificados.json (08/12). Clic/SolicitudInfo no medidos hoy (valen los de la revisión).

## (a) Ganchos de las 3 mejores piezas de la semana (copiar ESTRUCTURA, nunca frases)
Instagram, piezas de más de 24 h (1.599 seguidores): 
1. Gimnasio, 13/12: 487 vistas, 13,7 s de media (otra del 12/12: 261, 11,6 s). Estructura: «Cuando <trámite cotidiano de dinero> + <obstáculo absurdo>».
2. Jefa y fichaje, 13/12: 356 vistas, 13,1 s. Estructura: «Cuando <persona con poder> + <abuso pequeño de dinero o tiempo a su favor>».
3. Grupo de vecinos, 12/12: 162 vistas, 13,3 s. Estructura: «Cuando <grupo grande> + <algo te obliga a entrar>».
Recientes (<48 h, provisionales): tanda de ahorro en casa 16/12, 212 vistas; SMS falso del paquete 15/12, 211 vistas y 19,6 s de media, la mejor retención de la semana. Las dos abren «Cuando <situación doméstica de dinero>».
YouTube: «Cuando» + objeto concreto de casa o compra + conflicto con otro (ámbito compras, 4,3× la media). Promos de app en YouTube: 0,11 vistas/h (0,02× la media).
Común: situación de dinero o casa en ≤ 8 palabras, persona concreta, humor negro, en el fotograma 0.
Promos: abrir con «Cuando <conflicto cotidiano de autónomo/pyme>» y resolverlo en pantalla; nunca pregunta sobre una función ni eslogan (807: 52,3 % de abandono; 810: 93,8 %, 3,7 s).

## (b) Enlace medible (base https://centro-de-contenido-apps-2f0a3cd6.base44.app/solicitar?app=<slug>&src=<canal>)
- Instagram: el pie NO lleva URL; va «Enlace en el perfil.» (bio: app=gestion-integral-7d&src=bio). Solo en piezas de gestion-integral-7d. Nunca URL de otra app en el pie.
- YouTube: descripción con src=youtube. TikTok: src=tiktok. LinkedIn/Google: src=linkedin / src=google.
- Facebook: el enlace NO va en el texto; solo en el primer comentario con src=facebook (hoy Meta lo rechaza con 403: no meterlo en el texto).
- Humor sin app: sus 3 s finales son de gestion-integral-7d.

## (c) Cierre obligatorio
«Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso». Factura7D: «Pruébala gratis: 2 facturas al mes, sin permanencia». Gestoría7D: plan Gratis, sin prometer prueba de X días. Prohibido «comenta X y te envío» y «palabra clave → DM».

## (d) Experimento de conversión (13–19/12, día 5 de 7)
- Variable: cierre con oferta concreta de hechos_verificados (Gestoría7D 808 ya salida; Factura7D 812, 17/12) frente a cierre genérico de control (807 GPS Andaluz y 810 Patinete al Día ya salidas; 813 Gestión Integral 7D, 18/12). 811 Secretario (16/12) queda fuera del contraste.
- Medida: visitas a /solicitar por app en las 24 h siguientes a su promo, sin internas y sin visitas en los 60 s tras publicar (rastreador), más solicitudes nuevas en SolicitudInfo (4 en total, 0 desde el 22/11). Hasta hoy: 0 visitas reales de 807, 808, 810 y 811 (811: 7 vistas, 85,7 % de abandono). Hoy 17/12 13:40 sale la 812 (cierre concreto).
- Decisión 19/12: ≥1 solicitud real o ≥3 visitas reales más en las de cierre concreto → se aplica a todas; 1–2 visitas y 0 solicitudes → bajo rendimiento; 0 visitas → se descarta. Muestra pequeña: orientativa.
- Siguiente (20–26/12): promos con «Cuando…» en el fotograma 0 frente a las de pregunta; si dobla las vistas a 24 h (≈135 o más) y el abandono baja de 35 %, se rehacen las aperturas; si no, se mejora la bio.

## (e) Corregir hoy (incumplido según el Supervisor 16/12)
- Gancho de promo: 812 (hoy) y 813 (18/12) abren con pregunta (811 ya salió con eslogan y es la peor pieza: 7 vistas); el gancho está dentro del vídeo ya renderizado (cambiar post.json no lo arregla). Si no hay re-render antes de su fecha, sacar un Jambo en el hueco de las 13:40 antes que una promo con pregunta. Toda promo NUEVA: «Cuando <conflicto de autónomo/pyme>» en el fotograma 0.
- Pie en Instagram: sin ninguna URL (la 810 salió con la de Patinete al Día); «Enlace en el perfil.» solo si el enlace del perfil lleva a la app anunciada.
- 811 Secretario cierra con «Solicita información gratuita» porque no tiene prueba gratuita: decisión del dueño, no tocar.
- Embudo: 20 visitas al perfil por 5.619 cuentas alcanzadas y 0 toques de enlace; las ráfagas src=youtube a los segundos de publicar no son personas y no cuentan.
- SaniFacil (antes APPCC Fácil): sin promos hasta actualizar hechos_verificados. «Catálogo en PDF» no consta.
- Guionista (Gemini): gancho 3-8 palabras, moraleja 6-9, cambio de estancia (campo set), ≥2 golpes de humor negro con «por_que_incomoda», 80-116 palabras de voz, risa:true solo en giro/remate, primer chiste antes de las 36 palabras, 45-70 s; devuelve el JSON completo (los rechazos de hoy son por campos vacíos).
- Solo funciones de hechos_verificados (gestion-integral-7d: presupuesto→pedido→albarán numerado→factura con IVA por línea, PDF, enlace de pago, cartera ABC, importar catálogo). Nunca prohibido_afirmar: Verifactu en Gestión Integral 7D, agentes que actúan solos, contabilidad o impuestos, app nativa, ERP, plazos de cobro; Factura7D: envío a la AEAT u homologación; GPS Andaluz: «gratis», «sin registro».
