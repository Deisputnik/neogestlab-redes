# Revisión de monetización · 29/12/2026 (Supervisor)

## Medido (29/12 ~22:15 UTC; Zernio, Buzzfy público, Base44 `Clic` y `SolicitudInfo` del Centro de Contenido Apps)
- **Instagram @neogestlab, 22–29/12 (insights de cuenta de Zernio, datos con hasta 48 h de retraso):** alcance 4.969, vistas 6.991, cuentas con interacción 49, **visitas al perfil 14 (0,28 % del alcance), clics a web 0, toques de enlace del perfil 0**. Ventana exacta del experimento, 23–29/12: alcance 4.408, vistas 6.042, **visitas al perfil 11 (0,25 %)**, clics a web 0, toques 0. Semana anterior (21–28/12): alcance 5.324, visitas 13, toques 0. Más de cinco semanas de lectura y ningún toque de enlace.
- **Seguidores:** Instagram 1.595 (sin cambio hoy; −2 en los últimos 6 días). TikTok 125 (+1 hoy, +6 desde el 20/12). **YouTube 297 suscriptores (redondeo de YouTube) y 95.992 vistas totales (dato público).** Ojo: ayer anoté 98.835 vistas y hoy el contador marca 2.843 menos; YouTube puede restar vistas al depurarlas, así que no saco tendencia de las vistas totales (suscriptores: 296 → 297). Buzzfy sigue rechazando el login de Instagram (`ig_weekly_summary` falla), así que el resumen sale de Zernio; la analítica privada de YouTube sigue sin conectar.
- **Instagram hoy (UTC, 6 reels, sincronización de Zernio de las 19:32; los de 15:14 y 16:52 tienen pocas horas):** 00:51 Jambo 115 vistas (salto 31 %); 08:12 Jambo 36 (38 %); 11:12 «¿Sabías que?» pulpo 57 (30 %); **13:11 promo Pastillero al Día 13 vistas, salto 87,5 %**; 15:14 Jambo 14 (45 %); 16:52 Jambo 39 (32 %). Mediana 38 (ayer 124), con las dos últimas aún sin madurar. 0 visitas al perfil y 0 clics a web atribuidos a cada pieza.
- **Clic desde la revisión de ayer (28/12 22:20 → 29/12 ~22:15 UTC): 7 filas, 0 internas, 0 ráfagas.** 28/12 23:05 `solicitar_vista` (`utm=directo`, sin app) y 23:20 `demo_vista` (directo); 29/12 08:29, 11:12 y 13:11 `inicio_vista` con `utm=facebook` (2 con referer facebook.com), 09:31 `inicio_vista` directo y 12:14 `demo_vista` con `utm=bio`. **0 `solicitar_vista` con `src=bio`, 0 `src=instagram` y 0 `src=youtube`** (último `src=instagram` el 24/12 19:19; último `src=youtube` el 25/12 11:26).
- **`src=bio` (`utm=bio`) acumulado desde el 06/12 (día 24): 52 filas.** Descontadas 4 de la ráfaga del 06/12 08:05–08:06, 2 internas y las ráfagas automáticas del 18/12 (14), 24/12 (11) y 28/12 (9) → **12 posibles reales** (11 de ayer + la `demo_vista` de hoy). **Solo 2 son de gestion-integral-7d (07/12 y 09/12)**; desde el 23/12 el único `solicitar_vista` con `utm=bio` fuera de ráfaga es de Secretario (25/12 20:01). Las `demo_vista` con `utm=bio` fuera de ráfaga son 3 (24/12 13:12, 25/12 10:25, 29/12 12:14): lo poco que mueve la bio va a la demo, no a la solicitud.
- **SolicitudInfo: 4 en total, la última el 22/11; 0 nuevas. Euros confirmados: 0** (solo los confirma el dueño). Pruebas gratuitas de Gestión Integral 7D y DMs: no medidos (no hay registro accesible).

## Incumple la directiva
1. **La promo de hoy no copia el gancho que funciona (§0.9):** el reel de 13:11 (Pastillero al Día) abre con una pregunta («¿Le das un móvil a tu madre y se agobia?»), no con «Cuando…»; rinde 13 vistas con 87,5 % de salto frente a 115 y 31 % del Jambo de las 00:51. Es el mismo patrón de las promos del 23/12 (7 y 4 vistas) y el 21/12 ya se dejó escrito que las que abren con pregunta no cuentan como «Cuando…».
2. **Embudo perfil → clic sin conversión (§0.9):** 14 visitas al perfil y 0 toques de enlace en 8 días; 0 `solicitar_vista` reales con `src=bio` de gestion-integral-7d desde el 09/12.
3. **Cuarta ráfaga sin marcar en `Clic` (06/12, 18/12, 24/12 y 28/12):** hoy no hay ráfaga nueva, pero las anteriores siguen contaminando la lectura de `src=bio` y obligan a descontarlas a mano. Sigue abierto el PR 102. No he tocado los registros de Base44: es decisión del dueño.
4. **Seguidores de Instagram sin crecer** (1.595 con 6 reels al día).
5. **Medida:** DMs y altas en prueba siguen sin poder medirse; Buzzfy sin login válido de Instagram (PR 98) y sin YouTube conectado (PR 95).
6. Siguen abiertos los PR 94, 95, 97, 98 y 102 (pendientes del dueño; ninguno fusionado).

## Cumple
- Cierre vigente en los 6 reels de hoy: «Todo un mundo de apps, hecho para ti. Enlace en el perfil.»; **sin URL en el pie** (texto publicado según Zernio); ninguno contiene «pide tu prueba gratuita», «solicita» ni «dos facturas al mes». Los 6 salen marcados como generados con IA.
- Gancho «Cuando…» en los 4 Jambo y «¿Sabías que…?» en el de curiosidad.
- Calendario: hoy es martes y tocaba promo (salió la de Pastillero al Día, una sola app, sin sector único).

## Corregido hoy
- `equipo/revision_monetizacion.md` y `equipo/leads.json` (línea del 29/12) a main.
- Decisión del experimento de la bio aplicada hoy con la regla escrita el 22/12 (abajo).
- Línea nueva en `equipo/pendiente_usuario.md` (rama aparte, PR sin fusionar) con la decisión y lo que solo puede hacer el dueño.
- Nada más a mi alcance: el cambio de la parrilla de promos (`plan.json`), el marcado de ráfagas (PR 102), el login de Buzzfy (PR 98) y el enlace de la bio (PR 95) quedan para el dueño o para una rama aparte. Sin cambios de código ni de datos de Base44.
- Aviso de acceso: `add_repo` no existe como herramienta en esta ejecución (ToolSearch por nombre exacto y por palabra clave, sin resultado); se usó el clon presente, que sí permite `git fetch`, y el push se comprueba al final.

## Experimento de conversión · semana 23–29/12 — DECISIÓN: DESCARTADO
**Regla (escrita el 22/12, antes de ver el dato):** se mantiene si hay **≥ 1 toque de enlace o visitas al perfil ≥ 0,5 % del alcance semanal** y **≥ 1 `solicitar_vista` con `src=bio` de gestion-integral-7d** fuera de ráfagas e internas.
**Resultado 23–29/12:** visitas al perfil 11 de 4.408 de alcance = **0,25 %** (umbral 0,5 %); toques de enlace **0**; `solicitar_vista` con `src=bio` de gestion-integral-7d fuera de ráfagas e internas: **0**. No se cumple ninguna de las dos condiciones → **se descarta**. Con 11 visitas la muestra es mínima: orientativo, no estadístico, pero la regla era esta y se aplica sin esperar más datos.

## Experimento de conversión · semana 30/12/2026–05/01/2027 (escrito antes de ver el dato)
**Cambio (siguiente de la regla del 22/12 y §12.3 de `serie_jambo.md`):** dejar de publicar las promos de app como reel propio (los martes y viernes) y que **Gestión Integral 7D** (la métrica que manda; con 4 solicitudes totales no hay datos para elegir otra app «con mejor tasa») entre como **3 s finales** en los reels Jambo del hueco con mejor retención. No se puede aplicar solo desde esta tarea: exige cambiar `plan.json` y es la decisión que el dueño tiene abierta desde el 23/12 (`equipo/pendiente_usuario.md`). Hasta que se aplique, el experimento no ha empezado y no se mide como tal.
**Línea base (23–29/12):** visitas al perfil 0,25 % del alcance, 0 toques, 0 `solicitar_vista` reales con `src=bio` de gestion-integral-7d, promos de app en Instagram con 7–13 vistas.
**Regla de decisión (05/01/2027):** se mantiene si, en los 7 días siguientes a su aplicación, hay **≥ 1 `solicitar_vista` de gestion-integral-7d con `src=bio` o `src=instagram` fuera de ráfagas e internas** o las visitas al perfil llegan a **≥ 0,5 % del alcance semanal**; si no, se descarta y el 06/01 se prueba llevar la bio directamente a `/demo?src=bio` (la única página a la que la bio sí lleva visitas reales: 3 `demo_vista` en 6 días frente a 0 `solicitar_vista` de gestion-integral-7d).
