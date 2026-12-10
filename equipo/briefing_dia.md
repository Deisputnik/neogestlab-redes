# Briefing del día · 10/12/2026 (Estratega de monetización; lo leen guionista_gemini.py y creador_api.py)
Fuentes: DIRECTIVA §0.9, revisión del Supervisor del 09/12, estadisticas.json (10/12 01:30 UTC, 30 reels), atascos.md (10/12 04:40 UTC), hechos_verificados.json.

## (a) Ganchos de las 3 mejores piezas (copiar ESTRUCTURA, nunca frases)
Medido: mediana 143 vistas; 5 guardados y 1 compartido en los 30 reels; 1.597 seguidores (−1 en 7 días); 0 toques de enlace.
1. «Cuando te escribe un hijo que no tienes» (07/12): 1.272 vistas (×9 sobre la mediana), 4 guardados, alcance 1.064. Estructura: «Cuando <te llega algo absurdo>» + «Mándaselo a ese de tu casa que siempre lo lía» + pregunta con un personaje concreto.
2. «Cuando dicen de dividir la cuenta igual» (06/12): 444 vistas. Estructura: «Cuando <alguien> propone <reparto injusto de dinero>».
3. «Cuando el vecino te pide la clave del wifi» (07/12): 247 vistas. Estructura: «Cuando <persona cercana> <pide cosa cotidiana>» + «Mándaselo a…».
Las del 09/12 (8-12 h) van a 11-15 vistas/h frente a 5 de la 2.ª: vigilar si repiten el patrón. Común: situación doméstica o de dinero en ≤ 10 palabras, persona concreta, humor negro. Promos: abrir con una situación así (autónomo/pyme, datos ficticios) y que la app la resuelva en pantalla.

## (b) Enlace medible (base https://centro-de-contenido-apps-2f0a3cd6.base44.app/solicitar?app=<slug>&src=<canal>)
- Instagram: el pie de un reel NO es clicable; el enlace va en el perfil con src=bio (gestion-integral-7d). Pie = solo el cierre (c), sin URL (`publicar_gh.py` ya lo aplica).
- YouTube: descripción con src=youtube. TikTok: src=tiktok. Facebook: el enlace NO va en el texto; solo en el primer comentario con src=facebook.
- Promo de otra app: el enlace del perfil lleva a Gestión Integral 7D; el cierre «Enlace en el perfil» solo vale en promos de esa app. Pieza de humor sin app: su 3 s final es de gestion-integral-7d.

## (c) Cierre obligatorio
«Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso». Factura7D: «Pruébala gratis: 2 facturas al mes, sin permanencia». Prohibido «comenta X y te envío» y «palabra clave → DM».

## (d) Experimento de la semana 06-12/12 (regla fijada antes del dato; Supervisor 09/12)
- Cambio: enlace del perfil de Instagram = …/solicitar?app=gestion-integral-7d&src=bio; pie sin URL (activo desde el 09/12).
- Lectura el 12/12 en Clic (src=bio, sin la ráfaga del 06/12 ni visitas internas): ≥ 5 visitas y ≥ 1 solicitud real → se extiende a todas; 1-4 visitas y 0 solicitudes → una semana más y el cierre de la promo pasa a «catálogo en PDF»; 0 visitas → se descarta el método.
- Estado 09/12: 2 visitas reales (1 con referer Instagram), 0 solicitudes nuevas desde el 22/11 → lectura provisional: una semana más.

## (e) Corregir hoy
- INCUMPLIDO del Supervisor: promos de otras apps dicen «Enlace en el perfil» con el perfil apuntando a Gestión Integral 7D → en promos de otra app, cierre con su CTA sin remitir al perfil, o priorizar promos de gestion-integral-7d.
- Gancho de las mejores piezas sin replicar: las piezas nuevas abren con «Cuando…» + conflicto doméstico/dinero concreto + «Mándaselo a…» + pregunta de una palabra.
- Paradas (16): 603, 594, 598, 599, 608, 609, 612 por gancho R1 (1.ª réplica = pregunta/acusación de 4-7 palabras con dinero, culpa o plazo, que Neo conteste; nada de anuncios ni indignación); 589 una risa débil; 597 y 607 la voz dice «Neo Guest Lab» (pronunciar «neogestlab»); promos 808, 810, 811, 812, 813 huecos de voz > 1,5 s (A1); 807 radar real en pantalla (B4).
- SaniFacil (antes APPCC Fácil): retenida, sin promos hasta actualizar hechos_verificados (809 retenida).
- Solo funciones de hechos_verificados (gestion-integral-7d: presupuesto→pedido→albarán numerado→factura con IVA por línea, PDF, enlace de pago, cartera ABC, importar catálogo). Nunca (prohibido_afirmar): Verifactu en Gestión Integral 7D, agentes que actúan solos, contabilidad o impuestos, app nativa, ERP, plazos de cobro garantizados; en Factura7D: envío a la AEAT, homologación, «sin tarjeta, sin datos».
