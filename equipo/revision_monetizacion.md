# Revisión de monetización · 28/12/2026 (Supervisor)

## Medido (28/12 ~22:20 UTC; Zernio, Buzzfy público, Base44 `Clic` y `SolicitudInfo` del Centro de Contenido Apps)
- **Instagram @neogestlab, 21–28/12 (insights de cuenta de Zernio, datos con hasta 48 h de retraso):** alcance 5.324, vistas 7.294, **visitas al perfil 13 (0,24 % del alcance), clics a web 0, toques de enlace del perfil 0**. Periodo anterior (20–27/12, cifras ya revisadas): alcance 5.758, vistas 7.896, visitas 16 (0,28 %), toques 0. Más de cinco semanas de lectura y ningún toque de enlace.
- **Seguidores:** Instagram 1.595 (−3 desde ayer; 1.597 el 24–26/12). TikTok 124 (sin cambio hoy; +5 desde el 20/12). **YouTube 296 suscriptores y 98.835 vistas totales (dato público, YouTube redondea los suscriptores a 3 cifras); el 23/12 eran 283 y 96.445: +13 y +2.390 en 5 días.** Buzzfy sigue rechazando el login de Instagram (`ig_weekly_summary` falla), así que el resumen sale de Zernio; la analítica privada de YouTube sigue sin conectar (vidIQ tampoco tiene canal).
- **Instagram hoy (UTC, 6 reels, sincronización de Zernio de las 20:22):** 01:00 Jambo 122 vistas; 08:00 Jambo 149; 11:14 «¿Sabías que?» (nutrias) 117; 13:41 Jambo 119; 15:14 Jambo 126; 17:13 Jambo 127. **Mediana 124 (ayer 78), 4 de 6 por encima de 120.** Salto 20–37 %, 0 visitas al perfil y 0 clics a web atribuidos a cada pieza. Sin promo de app hoy (lunes; las promos son martes y viernes, §3).
- **YouTube Shorts hoy:** 6 subidos; el contador público marca 1.059 vistas en el de las 13:41 (tío en la bañera, 13 «me gusta») y 0 en los otros 5, que casi seguro es retraso del contador público de Shorts: no lo tomo como dato.
- **Clic desde la revisión de ayer (27/12 22:15 → 28/12 22:20 UTC): 22 filas, 0 marcadas `interno`.** 18 son una **ráfaga automática del 28/12 06:23:31–06:25:58 UTC** (una fila cada ~7 s, 17 productos distintos de la bio y la demo, 9 con `utm=bio` y 8 con `origen=bio`): el mismo recorrido multi-app del 18/12 y del 24/12, que no es tráfico real. Las otras 4 son `inicio_vista` directas (08:37, 08:47 ×2 y 09:21). **0 `solicitar_vista`, 0 `demo_vista`, 0 `src=instagram` y 0 `src=youtube` fuera de la ráfaga** (último `src=instagram` el 24/12 19:19; último `src=youtube` el 25/12 11:26).
- **`src=bio` (`utm=bio`) acumulado desde el 06/12 (día 23): 51 filas** (42 ayer + 9 de la ráfaga). Descontadas 4 de la ráfaga del 06/12 08:05–08:06, 2 internas, 14 del recorrido del 18/12, 11 del 24/12 y 9 del 28/12 → **11 posibles reales, las mismas que ayer; solo 2 de gestion-integral-7d (07/12 y 09/12).** Hoy 0 nuevas reales.
- **SolicitudInfo: 4 en total, la última el 22/11; 0 nuevas. Euros confirmados: 0** (solo los confirma el dueño). Pruebas gratuitas de Gestión Integral 7D y DMs: no medidos (no hay registro accesible).

## Incumple la directiva
1. **Embudo perfil → clic sin conversión (§0.9):** 13 visitas al perfil y 0 toques de enlace en 8 días; 0 `solicitar_vista` reales con `src=bio` de gestion-integral-7d desde el 09/12.
2. **Cuarta ráfaga sin marcar en `Clic` (06/12, 18/12, 24/12 y 28/12):** contamina la lectura de `src=bio` (hoy +9 filas) y obliga a descontarla a mano. Sigue abierto el PR 102 (marcar ráfagas). No he tocado los registros de Base44: es decisión del dueño.
3. **Seguidores de Instagram a la baja (−3 hoy) con 6 reels al día y mediana de 124 vistas:** el alcance no está convirtiendo en seguidores.
4. **Medida:** DMs y altas en prueba siguen sin poder medirse; Buzzfy sin login válido de Instagram (PR 98) y sin YouTube conectado (PR 95). YouTube ya se lee en público (suscriptores y vistas totales), pero no su embudo hacia la web.
5. Siguen abiertos los PR 94, 95, 97, 98 y 102 (pendientes del dueño; ninguno fusionado).

## Cumple
- Cierre vigente en los 6 reels de hoy: «Todo un mundo de apps, hecho para ti. Enlace en el perfil.»; **sin URL en el pie** (texto publicado según Zernio); ninguno contiene «pide tu prueba gratuita», «solicita» ni «dos facturas al mes».
- Gancho copiado de lo que funciona: «Cuando…» en los 5 Jambo y «¿Sabías que…?» en el de curiosidad.
- Sin incumplimiento de calendario de promos: hoy no tocaba promo.

## Corregido hoy
- `equipo/revision_monetizacion.md` y `equipo/leads.json` (línea del 28/12) a main.
- YouTube pasa de «no medido» a medido en público (Buzzfy `yt_public_channel`), con primera tendencia: +13 suscriptores y +2.390 vistas desde el 23/12.
- Nada más a mi alcance: el marcado de ráfagas (PR 102), el login de Buzzfy (PR 98) y el enlace de la bio (PR 95) son acciones del dueño. Sin cambios de código ni de datos de Base44.
- Aviso de acceso: `add_repo` no existe como herramienta en esta ejecución (ToolSearch por nombre exacto y por palabra clave, sin resultado); se usó el clon presente y el push se comprueba al final.

## Experimento de conversión · semana 23–29/12 (sin cambios de regla; hoy día 6, se decide mañana 29/12)
**Línea base:** 18–25/12: visitas al perfil 14 de 5.391 de alcance (0,26 %), 0 toques de enlace, 0 `solicitar_vista` con `src=bio` de gestion-integral-7d fuera de ráfagas e internas.
**Regla (escrita el 22/12, antes de ver el dato):** la primera línea de la bio pasa a «Todo un mundo de apps, hecho para ti.» con el enlace `https://neogestlab.com/solicitar?app=gestion-integral-7d&src=bio` (acción del dueño, PR 95). El 29/12 se mantiene si hay **≥ 1 toque de enlace o visitas al perfil ≥ 0,5 % del alcance semanal** y **≥ 1 `solicitar_vista` con `src=bio` de gestion-integral-7d** fuera de ráfagas e internas. Si no, se descarta y el 30/12 se aplica el siguiente: dejar de publicar promos como reel propio (§12.3) y que la app con mejor tasa de solicitud entre como 3 s finales en los reels que ya superan 120 vistas (hoy 4 de 6 los superan).
**Estado a 28/12:** 0,24 % de visitas (13 de 5.324; umbral 0,5 %), 0 toques, 0 `bio` nuevas de gestion-integral-7d (la ráfaga de hoy incluye una de gestion-integral-7d, descontada por automática). Con 2 visitas reales en 23 días la muestra es mínima: orientativo, no estadístico. **Con los datos de hoy la regla da «descartar» el 29/12**; mañana se aplica sin esperar más datos y se escribe el experimento del 30/12 al 05/01.
