# Briefing del día · 21/12/2026 (Estratega de monetización; lo leen guionista_gemini.py y creador_api.py)
Fuentes: DIRECTIVA §0.9 y §3, revisión del Supervisor 20/12 22:13 UTC, estadisticas.json (20/12 23:31 UTC), hechos_verificados.json (08/12). No medido hoy: Clic, SolicitudInfo, Zernio (valen los de la revisión).

## (a) Ganchos de las 3 mejores piezas de la semana (copiar ESTRUCTURA, nunca frases)
Instagram, piezas de más de 24 h:
1. Décimo a medias, 19/12: 209 vistas. «Cuando <grupo> + <comparte dinero sin dejarlo por escrito>».
2. Trasto, 17/12: 188 vistas. «Cuando <compra cotidiana que no vas a usar>».
3. Primer banner, 17/12: 167 vistas. «¿Sabías que <algo de uso diario> ya <hacía algo que hoy molesta>?» (solo formato ¿Sabías que?).
Común en humor y promos: situación concreta de dinero o casa en el fotograma 0, ≤ 8 palabras. Promos sin situación: 807 114 vistas, 810 34, 812 23, 813 21, 811 15.
Promo: abrir con «Cuando <conflicto cotidiano de autónomo/pyme>» y resolverlo en pantalla. Nunca pregunta ni eslogan.

## (b) Enlace medible (https://centro-de-contenido-apps-2f0a3cd6.base44.app/solicitar?app=<slug>&src=<canal>)
- Instagram: post.json lleva la URL con src=instagram; publicar_gh.py la cambia por «Enlace en el perfil.» (bio: src=bio).
- YouTube: descripción con src=youtube. TikTok: src=tiktok. LinkedIn: src=linkedin. Google: src=google.
- Facebook: el enlace NO va en el texto; solo en el primer comentario con src=facebook (en la 814 ya salió «publicado»).
- Humor sin app: los 3 s finales son de gestion-integral-7d.
- YouTube (§3 a): no recibe promos de Factura7D, Gestoría7D, Patinete al Día, SaniFacil/APPCC, GPS Andaluz ni MEDICATOR (youtube.omitir: true).

## (c) Cierre obligatorio
«Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso». Factura7D: «Pruébala gratis: 2 facturas al mes, sin permanencia». Gestoría7D: plan Gratis, sin prometer prueba de X días. Prohibido «comenta X y te envío».

## (d) Experimento de conversión (20–26/12, del Supervisor)
- Variable: promo con situación «Cuando…» en el fotograma 0 frente a las sin situación.
- Regla: si supera 148 vistas a 24 h y el abandono baja de 35 % → se rehacen las aperturas de todas las promos; si no, se descarta y se mejora la bio.
- Corte 22/12 22:12 UTC: si no ha salido ninguna promo con «Cuando…», el experimento pasa a la bio (la primera línea la cambia el dueño) y se mide hasta el 26/12: ≥ 0,5 % de visitas al perfil sobre alcance semanal o ≥ 1 toque de enlace → se mantiene; si no, otra primera línea.
- Excluir tráfico no orgánico (recorrido multi-app, ráfagas tras publicar, rastreadores, internas). Muestra pequeña: orientativa.

## (e) Corregir hoy (Supervisor 20/12)
- PRIORIDAD: la promo de hoy (13:40 Madrid) abre con «Cuando…» en el fotograma 0, a ser posible de gestion-integral-7d. Sin ella, mañana se cierra el experimento de gancho sin dato.
- La 814 (MEDICATOR) abrió con pregunta: no repetir. Ya salió (20/12 23:27 UTC; PR 93 fusionado, render desbloqueado); cuenta como control, sin métricas todavía.
- Embudo: 5.465 alcanzadas, 16 visitas al perfil (0,29 %), 0 toques de enlace. El fallo está en perfil → clic.
- gestion-integral-7d, solo: presupuesto→pedido→albarán numerado (descuenta stock)→factura con IVA por línea; PDF; enlace de pago; cartera ABC; importar catálogo; agentes IA que proponen y el usuario aprueba.
- Nunca: Verifactu en Gestión Integral 7D, agentes que actúan solos, contabilidad o impuestos, app nativa, ERP, plazos de cobro; Factura7D: envío a la AEAT u homologación.
