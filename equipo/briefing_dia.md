# Briefing del día · 30/12/2026 (Estratega de monetización; lo leen guionista_gemini.py y creador_api.py)
Fuentes: DIRECTIVA §0.9 y §3, revisión del Supervisor 29/12 ~22:15 UTC, estadisticas.json (29/12 22:11 UTC; 30 reels 25–29/12; mediana 127,5 vistas), hechos_verificados.json. Sin medir: pruebas gratuitas, DMs, YouTube privado, euros (solo los confirma el dueño).

## (a) Ganchos de las 3 mejores piezas de la semana (copiar ESTRUCTURA, nunca frases)
Instagram, por vistas (25–29/12):
1. 26/12 08:12: 308 vistas, 14,2 s vistos. «Cuando <llevas días con algo que ibas a devolver>»: consumo con plazo que se alarga.
2. 26/12 01:09: 263 vistas, 11,7 s. «Cuando <te llega un aviso por algo que no has pedido>»: susto cotidiano de móvil o paquete.
3. 25/12 14:55: 197 vistas, 8,5 s. «Cuando <alquilas/contratas algo con una condición absurda>».
Común: «Cuando…» de ≤ 10 palabras, dinero o trámite cotidiano que duele, fotograma 0 legible, «Mándaselo a…» después. Por detrás: «Cuando aplazas pagos…» 171 y los «¿Sabías que…?» 155. Los de ayer (29/12) maduran aún: mejor 115 vistas (Jambo «Cuando…»).
Hoy es miércoles: sin promo de app (toca martes y viernes). Si sale una, abre con «Cuando <conflicto cotidiano de autónomo o pyme>» y lo resuelve en pantalla; nunca con pregunta (la del 29/12 abrió con pregunta: 15 vistas a las 22:11 UTC).

## (b) Enlace medible (https://neogestlab.com/?app=<slug>&src=<canal>)
- Instagram: el pie dice solo «Enlace en el perfil.», sin URL ni dominio; el medible es el de la bio (src=bio, app gestion-integral-7d).
- YouTube: descripción con src=youtube. TikTok: src=tiktok. LinkedIn: src=linkedin. Google: src=google.
- Facebook: el enlace NO va en el texto; solo en el primer comentario con src=facebook.
- Humor sin app: los 3 s finales son de gestion-integral-7d.
- YouTube (§3 a): sin promos de Factura7D, Gestoría7D, Patinete al Día, SaniFacil/APPCC, Copiloto Pro GPS ni Pastillero al Día (youtube.omitir: true).

## (c) Cierre obligatorio
«Todo un mundo de apps, hecho para ti.» (orden del dueño 22/12/2026; también Factura7D). Nunca «pide tu prueba gratuita», «solicita» ni «dos facturas al mes». Sin precios en piezas hasta que lo decida el dueño. Prohibido «comenta X y te envío».

## (d) Experimento de conversión
- Semana 23–29/12 (bio como embudo): DESCARTADO por el Supervisor (visitas al perfil 0,25 % del alcance, umbral 0,5 %; 0 toques de enlace; 0 `solicitar_vista` src=bio de gestion-integral-7d fuera de ráfagas).
- Semana 30/12–05/01: dejar de publicar promos como reel propio y meter gestion-integral-7d como 3 s finales en los reels Jambo con mejor retención. Regla (05/01): se mantiene si hay ≥ 1 `solicitar_vista` de gestion-integral-7d con src=bio o src=instagram fuera de ráfagas e internas, o visitas al perfil ≥ 0,5 % del alcance semanal; si no, el 06/01 se prueba la bio a `/demo?src=bio`.
- Estado: NO aplicado todavía (exige cambiar plan.json, decisión del dueño; PR 94, 95, 97, 98 y 102 siguen abiertos). Hasta entonces no se mide como experimento.

## (e) Corregir hoy (incumplimientos del Supervisor 29/12)
- Promos que abren con pregunta: prohibido; el gancho es «Cuando…» con el dolor primero y la app después, sin escaparate de funciones.
- Fotograma 0 con «Cuando…» y 3 s finales de gestion-integral-7d; el embudo perfil→clic sigue sin convertir (14 visitas, 0 toques).
- Pie de Instagram: nunca dominio ni URL, solo «Enlace en el perfil.».
- Seguidores IG sin crecer (1.595): cada pieza termina con «Mándaselo a…» y la pregunta de una palabra; sin «moraleja».
- Funciones solo de gestion-integral-7d: presupuesto→pedido→albarán numerado (descuenta stock)→factura con IVA por línea; PDF; enlace de pago; cartera ABC; importar catálogo; agentes IA que proponen y el usuario aprueba.
- Nunca (prohibido_afirmar): Verifactu en Gestión Integral 7D, agentes que actúan solos, contabilidad o impuestos, app nativa, ERP, plazos de cobro; Factura7D: envío a la AEAT u homologación.
