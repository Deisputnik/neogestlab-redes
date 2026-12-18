# Briefing del día · 18/12/2026 (Estratega de monetización; lo leen guionista_gemini.py y creador_api.py)
Fuentes: DIRECTIVA §0.9, revisión del Supervisor 17/12 22:13 UTC, estadisticas.json (17/12 23:36 UTC), aprendizaje_semana.md (17/12), hechos_verificados.json. Clic, SolicitudInfo y Zernio no medidos hoy (valen los de la revisión).

## (a) Ganchos de las 3 mejores piezas de la semana (copiar ESTRUCTURA, nunca frases)
Instagram, piezas de más de 24 h (1.599 seguidores; 30 piezas, media 2,95 vistas/h):
1. Tanda de ahorro, 16/12: 228 vistas, 12,6 s. Estructura: «Cuando <grupo cercano> + <organiza algo de dinero en común>».
2. SMS falso del paquete, 15/12: 211 vistas, 17,8 s. Estructura: «Cuando llega <aviso o engaño cotidiano de dinero>».
3. Aplazar pagos, 16/12: 149 vistas, 19,1 s (la mejor retención) y la mejor de YouTube (55,6 vistas/h). Estructura: «Cuando <decisión de dinero que pospones> + <consecuencia absurda>».
Provisional (<24 h): trasto, 17/12, 188 vistas, 12,1 s. Abre igual: «Cuando <compra o trámite cotidiano>».
Común: situación de dinero o casa en ≤ 8 palabras, persona concreta, humor negro, en el fotograma 0. Las 4 promos sin situación en el fotograma 0 (807, 810, 811, 812) dieron 15-114 vistas.
Promos: abrir con «Cuando <conflicto cotidiano de autónomo/pyme>» y resolverlo en pantalla; nunca pregunta sobre una función ni eslogan (812: «¿Y si te saltas…?», 18 vistas, 3 s de media).

## (b) Enlace medible (base https://centro-de-contenido-apps-2f0a3cd6.base44.app/solicitar?app=<slug>&src=<canal>)
- Instagram: el pie NO lleva URL; va «Enlace en el perfil.» (bio: app=gestion-integral-7d&src=bio). Solo en piezas de gestion-integral-7d. Nunca URL de otra app en el pie.
- YouTube: descripción con src=youtube. TikTok: src=tiktok. LinkedIn/Google: src=linkedin / src=google.
- Facebook: el enlace NO va en el texto; solo en el primer comentario con src=facebook (Meta lo rechaza con 403 desde el 22/11: no meterlo en el texto).
- Humor sin app: sus 3 s finales son de gestion-integral-7d.

## (c) Cierre obligatorio
«Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso». Factura7D: «Pruébala gratis: 2 facturas al mes, sin permanencia». Gestoría7D: plan Gratis, sin prometer prueba de X días. Prohibido «comenta X y te envío» y «palabra clave → DM».

## (d) Experimento de conversión (13–19/12, día 6 de 7)
- Variable: cierre con oferta concreta de hechos_verificados (808 Gestoría7D, 812 Factura7D) frente a cierre genérico de control (807 GPS Andaluz, 810 Patinete al Día, 813 Gestión Integral 7D hoy 13:40). 811 Secretario queda fuera.
- Medida: visitas a /solicitar por app en las 24 h siguientes a su promo, sin internas y sin visitas en los 60 s tras publicar (rastreador), más solicitudes nuevas en SolicitudInfo (4 en total, 0 desde el 22/11). Último dato (17/12 22:13 UTC): 0 visitas reales de 807, 808, 810, 811 y 812; la ventana de 812 cierra hoy 13:12 UTC.
- Decisión 19/12: ≥1 solicitud real o ≥3 visitas reales más en las de cierre concreto → se aplica a todas; 1–2 visitas y 0 solicitudes → bajo rendimiento; 0 visitas → se descarta. Muestra pequeña: orientativa.
- Siguiente (20–26/12, escrito de antemano): promos con «Cuando…» en el fotograma 0 frente a las sin situación (media de 807 y 810 ≈ 74 vistas). Si superan el doble (≈148 vistas a 24 h) y el abandono baja de 35 %, se rehacen las aperturas de todas; si no, se descarta y se mejora la bio (primera línea y llamada a la acción).

## (e) Corregir hoy (incumplido según el Supervisor 17/12)
- Promo 813 (hoy 13:40 Madrid) sigue abriendo con pregunta («¿Cambias de programa…?») dentro del vídeo ya renderizado: no se arregla con post.json. Sin re-render con apertura «Cuando <conflicto de autónomo/pyme>» antes del hueco, sacar un Jambo y reprogramar la promo. Toda promo NUEVA: «Cuando…» en el fotograma 0.
- Pie en Instagram: sin ninguna URL; «Enlace en el perfil.» solo si el perfil lleva a la app anunciada. 811 (sin prueba gratuita) y el pie de 810: decisión del dueño, no tocar.
- Embudo: 6.073 alcanzadas, 18 visitas al perfil y 0 toques de enlace; las ráfagas src=youtube a los segundos de publicar no son personas.
- SaniFacil (antes APPCC Fácil): sin promos hasta actualizar hechos_verificados. «Catálogo en PDF» no consta.
- Guionista (Gemini): gancho 3-8 palabras, moraleja 6-9, cambio de estancia (campo set), ≥2 golpes de humor negro con «por_que_incomoda», 80-116 palabras de voz, risa:true solo en giro/remate, primer chiste antes de las 36 palabras, 45-70 s; JSON completo (los 4 rechazos de las 01:09 UTC fueron por humor negro flojo y falta de golpe antes de la palabra 36).
- Solo funciones de hechos_verificados (gestion-integral-7d: presupuesto→pedido→albarán numerado→factura con IVA por línea, PDF, enlace de pago, cartera ABC, importar catálogo). Nunca prohibido_afirmar: Verifactu en Gestión Integral 7D, agentes que actúan solos, contabilidad o impuestos, app nativa, ERP, plazos de cobro; Factura7D: envío a la AEAT u homologación; GPS Andaluz: «gratis», «sin registro».
