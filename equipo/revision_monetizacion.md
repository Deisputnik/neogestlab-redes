# Revisión de monetización · 27/12/2026 (Supervisor)

## Medido (27/12 ~22:15 UTC; Zernio, Base44 `Clic` y `SolicitudInfo` del Centro de Contenido Apps)
- **Instagram @neogestlab, 20–27/12 (insights de cuenta de Zernio, datos con hasta 48 h de retraso):** alcance 5.651, vistas 7.700, **visitas al perfil 16 (0,28 % del alcance), clics a web 0**. Periodo anterior (19–26/12): alcance 5.956, vistas 7.774, visitas 14, toques 0. Cinco semanas de lectura y ningún toque de enlace.
- **Seguidores:** Instagram 1.598 (+1 hoy). TikTok 124 (−1 hoy; +5 desde el 20/12). YouTube: **no medido** (Buzzfy: «No YouTube account is connected»). Buzzfy sigue rechazando el login de Instagram (`ig_weekly_summary` falla), así que el resumen semanal sale de Zernio.
- **Instagram hoy (UTC; las piezas de la tarde aún acumulan):** 6 reels y 4 stories sin texto (5–10 vistas cada una; no cuentan). Reels: 08:13 Jambo 130 vistas; 11:15 «¿Sabías que?» (Post-it) 148; 13:11 reel de datos (Verifactu, 6-10-2028, con fuente BOE) 31 y 66,7 % de salto; 16:37 **promo Gestoría7D 13 vistas, 100 % de salto**; 17:03 Jambo 56; 19:13 Jambo 100 (con 1 h de vida). Mediana de los 6: 78 (ayer 147); las dos últimas piezas aún no han madurado.
- **Clic desde la revisión de ayer (26/12 22:15 → 27/12 22:15 UTC): 6 filas, 0 internas**, todas `inicio_vista`: 5 directas y 1 con referer facebook.com (16:37). 0 `solicitar_vista`, 0 `demo_vista`, 0 `src=instagram`, 0 `src=youtube`.
- **`src=bio` acumulado desde el 06/12 (día 22): 42 filas, las mismas que ayer.** Descontadas 4 de la ráfaga del 06/12 08:05–08:06, 2 internas, 14 del recorrido del 18/12 y 11 del recorrido del 24/12 04:32–04:43 → **11 posibles reales**, **solo 2 de gestion-integral-7d (07/12 y 09/12)**. Hoy: 0 nuevas.
- **SolicitudInfo: 4 en total, la última el 22/11; 0 nuevas. Euros confirmados: 0** (solo los confirma el dueño). Pruebas gratuitas de Gestión Integral 7D y DMs: no medidos (no hay registro accesible).

## Incumple la directiva
1. **Embudo perfil → clic sin conversión:** 16 visitas al perfil y 0 clics a web en 8 días; 0 `solicitar_vista` con `src=bio` de gestion-integral-7d desde el 09/12.
2. **Promo de Gestoría7D (16:37 UTC): 13 vistas y 100 % de salto**, la peor pieza de hoy (mediana 78; 0,17×). Lleva gancho «Cuando…» y el cierre vigente, pero el vídeo no retiene. Salió antes de que `cupo_promos.py` (promos martes y viernes, commit de las 21:46 UTC de hoy) estuviera en vigor, así que no es incumplimiento de calendario.
3. **Medida:** YouTube (cuenta sin conectar en Buzzfy), DMs y altas en prueba siguen sin poder medirse.
4. Siguen abiertos los PR 94, 95, 97, 98 y 102 (pendientes del dueño; ninguno fusionado).

## Cumple
- Cierre vigente en los 6 reels de hoy: «Todo un mundo de apps, hecho para ti. Enlace en el perfil.»; **sin URL en el pie** (texto publicado según Zernio); ninguno contiene «pide tu prueba gratuita», «solicita» ni «dos facturas al mes».
- Ganchos «Cuando…» en los 4 Jambo/promo y «¿Sabías que…?» en el de curiosidad; el reel de datos lleva fuente oficial.

## Corregido hoy
- `equipo/revision_monetizacion.md` y `equipo/leads.json` (línea del 27/12) a main.
- Nada más a mi alcance: la promo floja la decide el productor de promos (ya a 2 por semana desde hoy) y el enlace de la bio es acción del dueño (PR 95). Sin cambios de código.
- Aviso de acceso: `add_repo` no existe como herramienta en esta ejecución (ToolSearch por nombre exacto y por palabra clave, sin resultado); se usó el clon presente y el push se comprueba al final.

## Experimento de conversión · semana 23–29/12 (sin cambios de regla; hoy día 5, se decide el 29/12)
**Línea base:** 18–25/12: visitas al perfil 14 de 5.391 de alcance (0,26 %), 0 toques de enlace, 0 `solicitar_vista` con `src=bio` de gestion-integral-7d fuera de ráfagas e internas.
**Regla (escrita el 22/12, antes de ver el dato):** la primera línea de la bio pasa a «Todo un mundo de apps, hecho para ti.» con el enlace `https://neogestlab.com/solicitar?app=gestion-integral-7d&src=bio` (acción del dueño, PR 95). El 29/12 se mantiene si hay **≥ 1 toque de enlace o visitas al perfil ≥ 0,5 % del alcance semanal** y **≥ 1 `solicitar_vista` con `src=bio` de gestion-integral-7d** fuera de ráfagas e internas. Si no, se descarta y el 30/12 se aplica el siguiente: dejar de publicar promos como reel propio (§12.3) y que la app con mejor tasa de solicitud entre como 3 s finales en los reels que ya superan 120 vistas.
**Estado a 27/12:** 0,28 % de visitas (16 de 5.651; umbral 0,5 %), 0 toques, 0 `bio` nuevas de gestion-integral-7d. Con 2 visitas reales en 22 días la muestra es mínima: orientativo, no estadístico. La regla apunta a descartar el 29/12 con los datos de hoy; la promo de Gestoría7D de hoy (13 vistas) refuerza que el reel de promo propio no capta.
