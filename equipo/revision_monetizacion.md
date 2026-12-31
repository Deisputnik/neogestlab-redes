# Revisión de monetización · 31/12/2026 (Supervisor)

## Medido (31/12 ~22:30 UTC; Zernio, Base44 `Clic` y `SolicitudInfo` del Centro de Contenido Apps, repo)
- **Instagram @neogestlab, 25–31/12 (insights de cuenta de Zernio, hasta 48 h de retraso):** alcance 4.017, vistas 5.502, cuentas con interacción 35, **visitas al perfil 8 (0,20 % del alcance), clics a web 0, toques de enlace del perfil 0**. Más de cinco semanas de lectura y ningún toque de enlace.
- **Seguidores:** Instagram 1.596 (+2 sobre ayer; −1 en 7 días: 1.597 el 24/12). TikTok 126 (+3 en 7 días). **YouTube: no medido hoy** (Buzzfy: cuota diaria de YouTube agotada; sin dato propio). Buzzfy sigue sin login válido de Instagram (`ig_weekly_summary` falla otra vez).
- **Instagram hoy (UTC):** 2 reels visibles en Zernio y `estadisticas.json`: 07:59 Jambo «El grupo de vecinos arde por un sillón» 114 vistas; 11:12 «¿Sabías que?» frisbee 128 vistas. 0 visitas al perfil y 0 clics a web atribuidos. El reel 705 (relevo del hueco de 13:40, «Cuando su padre hace un curso de hipnosis») consta como publicado en `registro.log` (13:17 UTC) pero no aparece en Zernio ni en `estadisticas.json` y su carpeta está ahora en `retirados/`: no puedo comprobar si sigue en Instagram. **Huecos de tarde y noche sin reel** (la cola solo tiene piezas para el 01/01 en adelante).
- **Clic desde la revisión de ayer (30/12 22:15 → 31/12 22:30 UTC): 0 filas.** La última es del 30/12 18:33 (`inicio_vista` directa). 0 `solicitar_vista`, 0 `src=bio`, 0 `src=instagram`, 0 `src=youtube`.
- **`src=bio` (`utm=bio`) acumulado desde el 06/12 (día 26): 52 filas, sin cambios** (la última, `demo_vista` del 29/12 12:14). Descontadas 4 de la ráfaga del 06/12, 2 internas y las ráfagas del 18/12 (14), 24/12 (11) y 28/12 (9) → **12 posibles reales, 0 nuevos**. Solo 2 son de gestion-integral-7d (07/12 y 09/12).
- **SolicitudInfo: 4 en total, la última el 22/11; 0 nuevas. Euros confirmados: 0** (solo los confirma el dueño). Pruebas gratuitas de Gestión Integral 7D y DMs: no medidos (no hay registro accesible).

## Incumple la directiva
1. **Embudo perfil → clic sin conversión (§0.9):** 8 visitas al perfil, 0 toques de enlace y 0 `solicitar_vista` reales en 7 días. Sigue siendo la etapa rota.
2. **Experimento de la semana 30/12–05/01 sin aplicar:** exige cambiar `plan.json` y sigue pendiente de la decisión del dueño (PR 105). No se mide como experimento.
3. **Producción de hoy muy por debajo de los días anteriores:** 2 reels visibles (+ el 705 sin confirmar) frente a 5–6 diarios. Según el registro, los capítulos nuevos de hoy están en el flujo de «pendientes» con sus 6 h tras la revisión previa de guiones; el último publicado fue a las 13:17 UTC y la cola no tiene nada para las 15:30, 18:40 y 20:30 UTC. No lo corrijo (es el flujo nuevo del 31/12); lo anoto porque menos reels = menos alcance para el embudo.
4. **Gancho de las 07:59:** abre con titular («El grupo de vecinos arde por un sillón»), no con «Cuando…» como piden las 3 mejores de la semana (§0.9). Los dos reels de hoy llevan 114 y 128 vistas (la mediana de ayer fue 64); con 2 piezas no concluyo nada.
5. **Ráfagas sin marcar en `Clic`** (06/12, 18/12, 24/12, 28/12) siguen contaminando la lectura de `src=bio` (PR 102). No he tocado datos de Base44.
6. **Medida:** DMs y altas en prueba sin medir; Buzzfy sin login de Instagram (PR 98) y sin YouTube (PR 95; hoy además sin cuota).
7. **Seguidores de Instagram sin crecer** (1.596).
8. Siguen abiertos los PR 94, 95, 97, 98, 102 y 105 (pendientes del dueño; ninguno fusionado).

## Cumple
- Pie de los 2 reels visibles de hoy: «Todo un mundo de apps, hecho para ti. Enlace en el perfil.», **sin URL**; ninguno contiene «pide tu prueba gratuita», «solicita» ni «dos facturas al mes». Ambos marcados como generados con IA.
- «¿Sabías que?» de las 11:12 con gancho propio del formato. Hoy es jueves: no tocaba promo de app. El registro dice que el 705 lleva el cierre vigente (bola del mundo, sin prueba gratuita).

## Corregido hoy
- `equipo/revision_monetizacion.md` y `equipo/leads.json` (línea del 31/12) a main.
- Nada más a mi alcance: `plan.json` (experimento), el marcado de ráfagas (PR 102), el login de Buzzfy (PR 98) y la bio (PR 95) son del dueño y ya están en sus PR; sin línea nueva en `pendiente_usuario.md` (sería repetirla). Sin cambios de código ni de datos de Base44.
- Aviso de acceso: `add_repo` no existe como herramienta en esta ejecución (ToolSearch sin resultado); se usa el clon presente y el push se comprueba al final.

## Experimento de conversión · semana 30/12/2026–05/01/2027 (escrito el 29/12 antes de ver el dato; sigue vigente)
**Cambio:** dejar de publicar las promos de app como reel propio (martes y viernes) y que **Gestión Integral 7D** entre como **3 s finales** en los reels Jambo del hueco con mejor retención. **Estado: sin aplicar** (requiere decisión del dueño y cambio de `plan.json`; PR 105).
**Línea base (23–29/12):** visitas al perfil 0,24–0,25 % del alcance, 0 toques, 0 `solicitar_vista` reales con `src=bio` de gestion-integral-7d, promos de app con 7–13 vistas. Lecturas posteriores: 24–30/12 visitas 0,21 %; 25–31/12 visitas 0,20 %, 0 toques, 0 solicitudes.
**Regla de decisión (05/01/2027):** se mantiene si, en los 7 días siguientes a su aplicación, hay **≥ 1 `solicitar_vista` de gestion-integral-7d con `src=bio` o `src=instagram` fuera de ráfagas e internas** o las visitas al perfil llegan a **≥ 0,5 % del alcance semanal**; si no, se descarta y el 06/01 la bio pasa a `/demo?src=bio` (la única página a la que la bio sí lleva visitas reales). Si el experimento no se aplica antes del 02/01, el 05/01 se anota «no ejecutado» y se pasa directamente a la prueba de la bio hacia `/demo?src=bio`.
