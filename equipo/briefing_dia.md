# Briefing del día · 12/12/2026 (Estratega de monetización; lo leen guionista_gemini.py y creador_api.py)
Fuentes: DIRECTIVA §0.9, revisión del Supervisor 11/12, Buzzfy ig_weekly_summary (12/12 05:04 UTC), estadisticas.json (12/12 00:36 UTC, 30 reels), Clic de Base44 (12/12 05:05 UTC), hechos_verificados.json.

## (a) Ganchos de las 3 mejores piezas de la semana (copiar ESTRUCTURA, nunca frases)
Medido (7 días): alcance 7.073, vistas 10.170, 21 visitas al perfil, 0 toques de enlace, 1.598 seguidores (neto +1). Mediana de los 30 reels: 138,5 vistas.
1. «Cuando te escribe un hijo que no tienes» (07/12): 1.273 vistas (×9,2), 4 guardados. Estructura: «Cuando <te llega un mensaje/aviso absurdo>» + «Mándaselo a quien…» + pregunta que se contesta con una palabra.
2. «Cuando el vecino te pide la clave del wifi» (07/12): 247 vistas (×1,8). Estructura: «Cuando <persona cercana> <pide cosa cotidiana>».
3. «El grupo de vecinos arde por un sillón» (07/12): 241 vistas (×1,7). Estructura: «<colectivo del barrio> <conflicto doméstico por un objeto>».
Común: situación doméstica o de dinero en ≤ 10 palabras, persona concreta, humor negro, desde el fotograma 0. Nada posterior repite el ×9: lo mejor del 10-11/12 ronda ×1,4 (báscula 190, multa 175, gimnasio 175). Probar «mensaje/aviso absurdo que llega» con otro remitente.
Promos: abrir con situación real de autónomo o pyme (datos ficticios) en patrón «Cuando…» y resolverla en pantalla. Dos promos medidas fallaron: la del Secretario (11/12) 35 vistas (×0,27) y «Domingo por la noche. Tú, haciendo facturas.» (07/12) 90 vistas: no abrir con tarea de oficina ni con descripción de producto.

## (b) Enlace medible (base https://centro-de-contenido-apps-2f0a3cd6.base44.app/solicitar?app=<slug>&src=<canal>)
- Instagram: el pie NO lleva URL; el enlace va en la bio con app=gestion-integral-7d&src=bio. Pie = cierre (c) + «Enlace en el perfil».
- YouTube: descripción con src=youtube. TikTok: src=tiktok. LinkedIn/Google: src=linkedin / src=google.
- Facebook: el enlace NO va en el texto; solo en el primer comentario con src=facebook.
- «Enlace en el perfil» solo en promos de gestion-integral-7d; en promos de otra app, cierre con su CTA sin remitir al perfil. Humor sin app: su 3 s final es de gestion-integral-7d.

## (c) Cierre obligatorio
«Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso». Factura7D: «Pruébala gratis: 2 facturas al mes, sin permanencia». Prohibido «comenta X y te envío» y «palabra clave → DM».

## (d) Experimento de conversión
- Cierra hoy 06-12/12 (día 7). Medido en Clic desde el 06/12 sin internas ni la ráfaga del 06/12 08:05-08:06: 2 visitas reales a /solicitar con src=bio (07/12 23:12 desde l.instagram.com; 09/12 18:25), 0 solicitudes (SolicitudInfo sigue en 4, ninguna desde el 22/11), 0 toques de enlace. Regla: 1-4 visitas y 0 solicitudes → una semana más.
- 13-19/12: mantener el enlace de bio y subir las visitas al perfil (21 en 7 días = 0,3 % del alcance). La primera promo de app que salga abre con situación de autónomo/pyme en patrón «Cuando…» y su 3 s final nombra el «Enlace en el perfil» de Gestión Integral 7D. Decisión el 19/12 en Clic con src=bio: ≥5 visitas y ≥1 solicitud → extender a todas; 1-4 y 0 solicitudes → bio de bajo rendimiento y la semana siguiente un enlace distinto por red (src=youtube ya dio 3 visitas); 0 visitas → descartar.
- Si no hay promo renderizada antes del 13/12 13:40, corre solo con Jambo/humor (su 3 s final ya nombra «Enlace en el perfil») y se anota que la variable «promo» no se pudo probar.
- «Catálogo en PDF» NO está en hechos_verificados: no usarlo.

## (e) Corregir hoy (incumplido según el Supervisor 11/12)
- Sin promo de app renderizada: PR #93 (render_piezas.yml) sigue abierto sin fusionar; 807, 808, 810-813 siguen «sin render» y la 808 sale el 13/12 13:40. Necesita al dueño (línea en pendiente_usuario.md).
- Promo del Secretario publicada sin el cierre de §3 y con 0,27×: la 811 (16/12) debe abrir con «Cuando…» y llevar el cierre (c) salvo excepción escrita del dueño para el Secretario.
- Embudo perfil → clic roto: las piezas de humor cierran con 3 s de gestion-integral-7d.
- Guionista Gemini: 0-1 guardados por pasada; cumplir el validador: «resumen» de caso_real 8-35 palabras, «set» con cambio de estancia, siembra, pregunta_final, gancho_favorito, 80-116 palabras de voz, ≥2 golpes de humor negro con «por_que_incomoda», risa:true solo en giro/humor negro/remate, muletilla del Pintas ≥3.
- SaniFacil (antes APPCC Fácil): retenida sin promos hasta actualizar hechos_verificados.
- Solo funciones de hechos_verificados (gestion-integral-7d: presupuesto→pedido→albarán numerado→factura con IVA por línea, PDF, enlace de pago, cartera ABC, importar catálogo). Nunca (prohibido_afirmar): Verifactu en Gestión Integral 7D, agentes que actúan solos, contabilidad o impuestos, app nativa, ERP, plazos de cobro garantizados; Factura7D: envío a la AEAT, homologación.
