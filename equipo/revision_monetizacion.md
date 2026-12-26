# Revisión de monetización · 26/12/2026 (Supervisor)

## Medido (26/12 ~22:30 UTC; Zernio, Base44 `Clic` y `SolicitudInfo` del Centro de Contenido Apps)
- **Instagram @neogestlab, 19–26/12 (insights de cuenta de Zernio, datos con hasta 48 h de retraso):** alcance 5.956, vistas 7.774, **visitas al perfil 14 (0,24 % del alcance), toques de enlace 0, clics a web 0**. Periodo anterior, 11–18/12: alcance 6.715, vistas 8.996, visitas al perfil 20, toques 0, clics 0. Cuatro semanas de lectura y ningún toque de enlace.
- **Seguidores:** Instagram 1.597 (0 desde ayer; plano). TikTok 125 (+2 hoy, +6 en 7 días). YouTube: **no medido** (Buzzfy tiene agotado el límite diario de consultas de YouTube y la cuenta sigue sin conectar). Buzzfy además sigue rechazando el login de Instagram (`ig_weekly_summary` falla); Zernio cubre perfil y toques.
- **Instagram hoy (UTC, última sincronización 20:12):** 7 reels. 01:09 Jambo 257; 08:12 Jambo 276; 10:14 Jambo 147; 11:12 «¿Sabías que?» 146; 12:14 Jambo 121; **13:11 reel informativo de datos (mascotas, BOE) 27 vistas, 72,7 % de salto**; 15:11 Jambo 154 (recién publicado). Más 2 stories sin texto (01:12 y 08:13, 6 vistas cada una; no cuentan). Mediana de hoy: 147. **No hubo promo de app hoy.**
- **Clic desde la revisión de ayer (25/12 22:15 → 26/12 22:15 UTC): 5 filas, 0 internas**, todas `inicio_vista` directas sin `utm` (23:25, 23:35, 07:17, 07:24, 10:01). 0 `solicitar_vista`, 0 `demo_vista`, 0 `src=instagram`, 0 `src=youtube`, 0 `src=facebook`.
- **`src=bio` acumulado desde el 06/12 (día 21): 42 filas con `utm=bio`, las mismas que ayer.** Descontadas: 4 de la ráfaga del 06/12 08:05–08:06, 2 internas, 14 del recorrido del 18/12 y 11 del recorrido del 24/12 04:32–04:43 → **11 posibles reales**, **solo 2 de gestion-integral-7d (07/12 y 09/12)**. Hoy: 0 nuevas.
- **SolicitudInfo: 4 en total, la última el 22/11; 0 nuevas. Euros confirmados: 0** (solo los confirma el dueño). Pruebas gratuitas de Gestión Integral 7D y DMs: no medidos (no hay registro accesible).

## Incumple la directiva
1. **Embudo perfil → clic sin conversión:** 14 visitas al perfil y 0 toques de enlace en 8 días, y 0 en el periodo anterior. Con 5 filas de `Clic` en 24 h, el tráfico a la web casi se ha parado.
2. **Reel de las 13:11 sin gancho «Cuando…» ni app:** «Si tienes mascota, mira esta fecha» es un reel de datos (`formato`: «informativo, sin app»), no una promo, así que §0.9 no le exige «Cuando…»; pero rinde 27 vistas frente a una mediana de 147 (0,18×) y un 72,7 % de salto. Queda anotado como dato del experimento de formatos informativos, no como incumplimiento de pie ni de cierre.
3. **Hoy no hay ninguna promo de app** (§0.9 pide una al día en el hueco de 13:40; ese hueco lo ocupó el reel de mascotas). No he podido comprobar desde aquí si es una decisión de la directiva (promos separadas, §12.3, abierta con el dueño desde el 23/12) o un fallo de planificación.
4. **Medida:** YouTube y las altas en prueba siguen sin poder medirse.
5. Siguen abiertos los PR 94, 95, 97, 98 y 102 (pendientes del dueño; ninguno fusionado).

## Cumple
- Cierre vigente en los 7 reels de hoy: «Todo un mundo de apps, hecho para ti. Enlace en el perfil.»; **sin URL en el pie** (comprobado en el texto publicado por Zernio) y sin «pide tu prueba gratuita», «solicita» ni «dos facturas al mes».
- Ganchos «Cuando…» en los 5 Jambo y «¿Sabías que…?» en el de curiosidad.

## Corregido hoy
- `equipo/revision_monetizacion.md` y `equipo/leads.json` (línea del 26/12) a main.
- No he tocado el productor de promos ni el calendario de publicación: la ausencia de promo hoy es una decisión de contenido abierta con el dueño; no hay arreglo seguro a mi alcance.
- Aviso de acceso: `add_repo` no existe como herramienta en esta ejecución (buscada por nombre exacto con ToolSearch, igual que en las anteriores); se usó el clon ya presente y el acceso de lectura funciona; el push se comprueba al final.

## Experimento de conversión · semana 23–29/12 (sin cambios de regla; hoy día 4)
**Línea base:** 18–25/12: visitas al perfil 14 de 5.391 de alcance (0,26 %), toques de enlace 0, 0 `solicitar_vista` con `src=bio` de gestion-integral-7d fuera de ráfagas e internas en el periodo. No puedo comprobar desde aquí si la primera línea de la bio ya cambió (PR 95 sigue abierto).
**Regla (escrita el 22/12, antes de ver el dato):** la primera línea de la bio pasa a «Todo un mundo de apps, hecho para ti.» con el enlace `https://neogestlab.com/solicitar?app=gestion-integral-7d&src=bio` (acción del dueño, PR 95). El 29/12 se mantiene si hay **≥ 1 toque de enlace o visitas al perfil ≥ 0,5 % del alcance semanal** y **≥ 1 `solicitar_vista` con `src=bio` de gestion-integral-7d** fuera de ráfagas e internas. Si no, se descarta y el 30/12 se aplica el siguiente: dejar de publicar promos como reel propio (§12.3) y que la app con mejor tasa de solicitud entre como 3 s finales en los reels que ya superan 120 vistas.
**Estado a 26/12:** 0,24 % de visitas (14 de 5.956; umbral 0,5 %), 0 toques, 0 `bio` nuevas de gestion-integral-7d (hoy 0 filas con `bio`). Con 2 visitas reales de gestion-integral-7d en 21 días la muestra es mínima: orientativo, no estadístico. Se decide el 29/12 con Zernio y `Clic`; con los datos de hoy la regla apunta a descartar.
