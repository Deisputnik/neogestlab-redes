# Revisión de monetización · 01/01/2027 (Supervisor)

## Medido (01/01 ~22:15 UTC; Zernio, Base44 `Clic` y `SolicitudInfo` del Centro de Contenido Apps, repo)
- **Instagram @neogestlab, 26/12–01/01 (insights de cuenta de Zernio, hasta 48 h de retraso):** alcance 3.583, vistas 4.907, cuentas con interacción 27, **visitas al perfil 7 (0,20 % del alcance), clics a web 0, toques de enlace del perfil 0**. Más de cinco semanas de lectura y ningún toque de enlace.
- **Seguidores:** Instagram 1.597 (+1 sobre ayer; 0 en 8 días: 1.597 el 24/12). TikTok 126 (+3 desde el 24/12). **YouTube: no medido** (Buzzfy sigue sin YouTube conectado y el límite diario de consultas públicas está agotado; último dato propio: 298 el 30/12). Buzzfy sigue sin login válido de Instagram (`ig_weekly_summary` falla otra vez).
- **Instagram hoy (UTC), 3 reels = cadencia de hoy (1 capítulo + «¿Sabías que?» + promo):** 11:15 «¿Sabías que?» píldoras de tomate, 117 vistas (salto 26,9 %); 13:11 promo PlaymoCustoms, 23 vistas (salto 65 %); 21:12 Jambo «Cuando te sales del grupo familiar», 3 vistas (1 h de vida). Más 2 historias (13 y 15 vistas). 0 visitas al perfil y 0 clics a web atribuidos a ninguna pieza.
- **Clic desde la revisión de ayer (31/12 22:00 → 01/01 22:15 UTC): 10 filas, todas de hoy.** 9 `inicio_vista` (3 directas, 3 con `utm=youtube`, 3 con `utm=facebook`) y 1 `solicitar_vista` con `utm=demo` (12:12 UTC, desde la página /demo). **0 `solicitar_vista` con `src=bio`, `src=instagram` o `src=youtube`.** Las 3 filas `utm=youtube` (13:11 y 13:19) llegan a la portada, no a /solicitar.
- **`src=bio` (`utm=bio`) acumulado desde el 06/12 (día 27): 52 filas, sin cambios** (la última, `demo_vista` del 29/12 12:14). Descontadas 4 de la ráfaga del 06/12, 2 internas y las ráfagas del 18/12 (14), 24/12 (11) y 28/12 (9) → **12 posibles reales, 0 nuevos**. Solo 2 son de gestion-integral-7d (07/12 y 09/12).
- **SolicitudInfo: 4 en total, la última el 22/11; 0 nuevas. Euros confirmados: 0** (solo los confirma el dueño). Pruebas gratuitas de Gestión Integral 7D y DMs: no medidos (no hay registro accesible).

## Incumple la directiva
1. **Embudo perfil → clic sin conversión (§0.9):** 7 visitas al perfil, 0 toques de enlace y 0 `solicitar_vista` reales con `src=bio`/`instagram`/`youtube` en 7 días. La única visita a /solicitar de las últimas 24 h viene de /demo (`utm=demo`) y no deja solicitud. Sigue siendo la etapa rota.
2. **Promo del viernes (PlaymoCustoms, 13:11 UTC) con gancho de pregunta**, «¿Y si tu foto fuera una figura de juguete?», en vez del «Cuando…» de las 3 mejores de la semana (§0.9): 23 vistas y 65 % de salto. Además no es Gestión Integral 7D, la métrica que manda (PlaymoCustoms es la última de la prioridad del catálogo). Funciones (foto → figura/dibujo con IA, guía de pintura, «Mis Proyectos») y cierre sí coinciden con `hechos_verificados.json`.
3. **Posible reel duplicado el 31/12:** Instagram tiene dos reels con el mismo texto («Cuando haces un curso de hipnosis», 36 s) publicados a las 22:58 y a las 23:15 UTC (125 y 117 vistas). `registro.log` solo recoge la publicación de las 23:16 UTC (pieza 707); la de las 22:58 no consta. Borrar una es decisión del dueño (va en `pendiente_usuario.md`, PR aparte).
4. **Experimento de la semana 30/12–05/01 sin aplicar** (día 3): exige cambiar `plan.json` y sigue pendiente de la decisión del dueño (PR 105). Hoy se sigue publicando la promo como reel propio.
5. **Medida:** DMs y altas en prueba sin medir; Buzzfy sin login de Instagram (PR 98) y sin YouTube (PR 95; hoy además sin cuota).
6. **Ráfagas sin marcar en `Clic`** (06/12, 18/12, 24/12, 28/12) siguen contaminando la lectura de `src=bio` (PR 102). No he tocado datos de Base44.
7. **Seguidores de Instagram sin crecer** (1.597, igual que hace 8 días).
8. **Comentarios de Rosendo en YouTube** fallan con `insufficientPermissions` desde ayer (varias veces en `registro.log` hoy). No es del embudo; lo anoto porque la directiva exige comentario en cada vídeo.
9. Siguen abiertos los PR 94, 95, 97, 98, 102 y 105 (pendientes del dueño; ninguno fusionado).

## Cumple
- Pie de los 3 reels de hoy: «Todo un mundo de apps, hecho para ti. Enlace en el perfil.», **sin URL**; ninguno contiene «pide tu prueba gratuita», «solicita» ni «dos facturas al mes». Los 3 marcados como generados con IA.
- Capítulo de las 21:12 con gancho «Cuando…» (§0.9); «¿Sabías que?» de las 11:15 con el gancho propio del formato.
- Cadencia de hoy cumplida: 3 reels = 1 capítulo + «¿Sabías que?» + promo (viernes). **Corrijo la revisión de ayer:** comparar con 5–6 diarios ya no vale; desde el 31/12 la cadencia vigente es de 3 (la de 6 está preparada y apagada).

## Corregido hoy
- `equipo/revision_monetizacion.md` y `equipo/leads.json` (línea del 01/01) a main.
- Línea nueva en `equipo/pendiente_usuario.md` (rama aparte + PR sin fusionar): decidir qué hacer con el reel duplicado del 31/12.
- Nada más a mi alcance: `plan.json` (experimento), el marcado de ráfagas (PR 102), el login de Buzzfy (PR 98) y la bio (PR 95) son del dueño y ya están en sus PR. Sin cambios de código ni de datos de Base44.
- Aviso de acceso: `add_repo` no existe como herramienta en esta ejecución (ToolSearch sin resultado); se usa el clon presente y el push se comprueba al final.

## Experimento de conversión · semana 30/12/2026–05/01/2027 (escrito el 29/12 antes de ver el dato; sigue vigente)
**Cambio:** dejar de publicar las promos de app como reel propio (martes y viernes) y que **Gestión Integral 7D** entre como **3 s finales** en los reels Jambo del hueco con mejor retención. **Estado: sin aplicar** (requiere decisión del dueño y cambio de `plan.json`; PR 105).
**Línea base (23–29/12):** visitas al perfil 0,24–0,25 % del alcance, 0 toques, 0 `solicitar_vista` reales con `src=bio` de gestion-integral-7d, promos de app con 7–13 vistas. Lecturas posteriores: 24–30/12 visitas 0,21 %; 25–31/12 0,20 %; 26/12–01/01 0,20 % (7 de 3.583), 0 toques, 0 solicitudes. La promo de hoy (PlaymoCustoms) sumó 23 vistas, en la misma línea.
**Regla de decisión (05/01/2027):** se mantiene si, en los 7 días siguientes a su aplicación, hay **≥ 1 `solicitar_vista` de gestion-integral-7d con `src=bio` o `src=instagram` fuera de ráfagas e internas** o las visitas al perfil llegan a **≥ 0,5 % del alcance semanal**; si no, se descarta y el 06/01 la bio pasa a `/demo?src=bio` (la única página a la que la bio sí lleva visitas reales). Si el experimento no se aplica antes del 02/01, el 05/01 se anota «no ejecutado» y se pasa directamente a la prueba de la bio hacia `/demo?src=bio`.
