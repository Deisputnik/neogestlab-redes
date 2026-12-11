# Briefing del día · 11/12/2026 (Estratega de monetización; lo leen guionista_gemini.py y creador_api.py)
Fuentes: DIRECTIVA §0.9, revisión del Supervisor del 10/12, estadisticas.json (11/12 04:24 UTC, 30 reels), atascos.md (11/12 04:24 UTC), hechos_verificados.json (08/12).

## (a) Ganchos de las 3 mejores piezas (copiar ESTRUCTURA, nunca frases)
Medido: mediana 143 vistas; 5 guardados y 1 compartido en los 30 reels; 1.597 seguidores sin cambio desde el 09/12; 0 toques de enlace. Las piezas del 09-10/12 aún sin lectura fiable.
1. «Cuando te escribe un hijo que no tienes» (07/12): 1.272 vistas (×9 la mediana), 4 guardados. Estructura: «Cuando <te llega algo absurdo>» + «Mándaselo a quien…» + pregunta que se contesta con una palabra.
2. «Cuando el vecino te pide la clave del wifi» (07/12): 247 vistas. Estructura: «Cuando <persona cercana> <pide cosa cotidiana>».
3. «Cuando el cuñado arregla la cisterna» (06/12): 200 vistas. Estructura: «Cuando <figura de casa> <se mete donde no sabe>».
Común: situación doméstica o de dinero en ≤ 10 palabras, persona concreta, humor negro, desde el fotograma 0. Ninguna pieza de los últimos días replica el ×9: probar el ángulo «mensaje/aviso absurdo que llega» con otro remitente.
Promos: abrir con una situación así de autónomo/pyme (datos ficticios) y que la app la resuelva en pantalla. Los reels de facturas con otro arranque (07 y 08/12) fueron de los más flojos (0,65× y 0,83×): no repetir ese formato.

## (b) Enlace medible (base https://centro-de-contenido-apps-2f0a3cd6.base44.app/solicitar?app=<slug>&src=<canal>)
- Instagram: el pie NO lleva URL (no es clicable); el enlace va en el perfil con app=gestion-integral-7d&src=bio. Pie = solo el cierre (c) + «Enlace en el perfil».
- YouTube: descripción con src=youtube (la única red con visitas reales además de bio). TikTok: src=tiktok. LinkedIn/Google: src=linkedin / src=google.
- Facebook: el enlace NO va en el texto; solo en el primer comentario con src=facebook.
- «Enlace en el perfil» solo en promos de gestion-integral-7d; en promos de otra app, cierre con su CTA sin remitir al perfil. Humor sin app: su 3 s final es de gestion-integral-7d.

## (c) Cierre obligatorio
«Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso». Factura7D: «Pruébala gratis: 2 facturas al mes, sin permanencia». Prohibido «comenta X y te envío» y «palabra clave → DM».

## (d) Experimento de conversión (Supervisor 10/12)
- 06-12/12 (día 6 de 7): enlace de bio con src=bio. Medido sin ráfaga ni internas: 2 visitas reales, 0 solicitudes. Se lee el 12/12: ≥5 visitas y ≥1 solicitud → extender; 1-4 visitas y 0 solicitudes → una semana más; 0 → descartar. Lectura provisional: una semana más.
- 13-19/12 (propuesto): mantener el enlace de bio y subir visitas al perfil; la primera promo de app que salga (808, 13/12 13:40, o la que renderice antes) abre con situación real de autónomo/pyme con patrón «Cuando…» y su 3 s final nombra el «Enlace en el perfil» de Gestión Integral 7D. Decisión el 19/12 en Clic con src=bio: ≥5 visitas y ≥1 solicitud → extender a todas; 1-4 y 0 solicitudes → método de bio de bajo rendimiento, siguiente semana un enlace distinto por red; 0 visitas → descartar.
- «Catálogo en PDF» NO está en hechos_verificados: no usarlo como cierre ni como función.

## (e) Corregir hoy
- Incumplido (Supervisor 10/12): las promos 807, 808, 810-813 no se renderizaban (filtro de render_piezas.yml ignoraba `"renderizado": false`; arreglo en rama aparte con PR sin fusionar, pendiente de fusionar según el Supervisor del 10/12). Sin render, 808 (13/12 13:40) incumple su hueco: revisar si ya se renderiza.
- Embudo roto perfil → clic: 7.236 de alcance semanal, 21 visitas al perfil, 0 toques de enlace. Las piezas de humor deben cerrar con 3 s de gestion-integral-7d.
- Sin nota o rechazadas: 902 sin nota; 609 (silencio 0,72 s), 617 y 613 (voz no coincide con el guion) en Rescate de guion; 901 y 903 aprobadas por el dueño, no tocar.
- Guionista Gemini: 0 guardados en las últimas 2 pasadas por validador (falta «resumen» de caso_real de 8-35 palabras, ≤ 3 coletillas por episodio, titulo_fijo ≤ 10 palabras, moraleja 6-9 palabras, 5-8 golpes). Cumplir esas reglas.
- SaniFacil (antes APPCC Fácil): retenida, sin promos hasta actualizar hechos_verificados.
- Solo funciones de hechos_verificados (gestion-integral-7d: presupuesto→pedido→albarán numerado→factura con IVA por línea, PDF, enlace de pago, cartera ABC, importar catálogo). Nunca (prohibido_afirmar): Verifactu en Gestión Integral 7D, agentes que actúan solos, contabilidad o impuestos, app nativa, ERP, plazos de cobro garantizados; Factura7D: envío a la AEAT, homologación, «sin tarjeta, sin datos».
