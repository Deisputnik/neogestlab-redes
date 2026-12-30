# Revisión de monetización · 30/12/2026 (Supervisor)

## Medido (30/12 ~22:15 UTC; Zernio, Base44 `Clic` y `SolicitudInfo` del Centro de Contenido Apps, Buzzfy público)
- **Instagram @neogestlab, 24–30/12 (insights de cuenta de Zernio, hasta 48 h de retraso):** alcance 4.235, vistas 5.765, cuentas con interacción 39, **visitas al perfil 9 (0,21 % del alcance), clics a web 0, toques de enlace del perfil 0**. Ventana 23–29/12 (cerrada ayer): alcance 4.635, visitas 11 (0,24 %), toques 0. Más de cinco semanas de lectura y ningún toque de enlace.
- **Seguidores:** Instagram 1.594 (−1 hoy; −3 en 7 días). TikTok 125 (sin cambio hoy; +2 en 7 días). **YouTube 298 suscriptores (redondeo de YouTube) y 93.150 vistas totales (dato público).** Ayer anoté 95.992: el contador público vuelve a bajar (−2.842); no se usa para tendencia. Buzzfy sigue sin login válido de Instagram (`ig_weekly_summary` falla otra vez) y sin YouTube conectado; el resumen sale de Zernio.
- **Instagram hoy (UTC, sincronización de Zernio 21:54; 5 reels y 2 historias):** 08:11 Jambo «Cuando tu cuñado cambia la luz…» 112 vistas (salto 23,8 %); 11:12 «¿Sabías que?» plástico de burbujas 10 (50 %); 16:39 Jambo «Cuando el de tu bañera…» (parte 2) 124 (36 %); 17:13 «¿Sabías que?» código de barras 6 (sin madurar); 19:12 Jambo «Cuando hay reventa de citas…» 64 (33,9 %). Mediana 64. 0 visitas al perfil y 0 clics a web atribuidos a cada pieza. El hueco de 21:30 no aparecía en la sincronización. Hoy es miércoles: no tocaba promo.
- **Clic desde la revisión de ayer (29/12 22:00 → 30/12 22:15 UTC): 2 filas**, ambas `inicio_vista` directas (11:26 y 18:33), 0 internas, 0 ráfagas. **0 `solicitar_vista`, 0 `src=bio`, 0 `src=instagram`, 0 `src=youtube`** (último `src=instagram` 24/12; último `src=youtube` 25/12).
- **`src=bio` (`utm=bio`) acumulado desde el 06/12 (día 25): 52 filas, sin cambios** (comprobado: 72 en total menos 20 anteriores al 06/12). Descontadas 4 de la ráfaga del 06/12 08:05–08:06, 2 internas y las ráfagas automáticas del 18/12 (14), 24/12 (11) y 28/12 (9) → **12 posibles reales, 0 nuevos hoy**. Solo 2 son de gestion-integral-7d (07/12 y 09/12).
- **SolicitudInfo: 4 en total, la última el 22/11; 0 nuevas. Euros confirmados: 0** (solo los confirma el dueño). Pruebas gratuitas de Gestión Integral 7D y DMs: no medidos (no hay registro accesible).

## Incumple la directiva
1. **Embudo perfil → clic sin conversión (§0.9):** 9 visitas al perfil, 0 toques de enlace y 0 `solicitar_vista` reales en 7 días. Es la etapa rota; el contenido llega (5.765 vistas) pero nada empuja a la web.
2. **Experimento de la semana 30/12–05/01 sin empezar:** exige cambiar `plan.json` (promos como reel propio fuera, 3 s finales de Gestión Integral 7D en Jambo) y sigue pendiente de la decisión del dueño (PR 105). Hoy no se mide como experimento.
3. **Dos «¿Sabías que?» hoy** (11:12 y 17:13) frente a uno diario fijado en la directiva (11:30). Los 17:13 vienen del relevo/rehecho; lo anoto sin corregir: no hay regla clara de si un rehecho cuenta como «¿Sabías que?» extra.
4. **Ráfagas sin marcar en `Clic` (06/12, 18/12, 24/12, 28/12)** siguen contaminando la lectura de `src=bio` (PR 102 abierto). No he tocado datos de Base44: decisión del dueño.
5. **Medida:** DMs y altas en prueba sin medir; Buzzfy sin login de Instagram (PR 98) ni YouTube (PR 95).
6. **Seguidores de Instagram sin crecer** (1.594, con 5-6 reels al día).
7. Siguen abiertos los PR 94, 95, 97, 98, 102 y 105 (pendientes del dueño; ninguno fusionado).

## Cumple
- Pie de los 5 reels de hoy: «Todo un mundo de apps, hecho para ti. Enlace en el perfil.», **sin URL**; ninguno contiene «pide tu prueba gratuita», «solicita» ni «dos facturas al mes». Los 5 marcados como generados con IA.
- Gancho «Cuando…» en los 3 Jambo (los dos con más vistas del día, 112 y 124) y «¿Sabías que…?» en los 2 de curiosidad.

## Corregido hoy
- `equipo/revision_monetizacion.md` y `equipo/leads.json` (línea del 30/12) a main.
- Nada más a mi alcance: `plan.json`, el marcado de ráfagas (PR 102), el login de Buzzfy (PR 98) y la bio (PR 95) quedan para el dueño. Sin cambios de código ni de datos de Base44; la decisión del experimento sigue recogida en el PR 105, sin línea nueva en `pendiente_usuario.md` (sería repetirla).
- Aviso de acceso: `add_repo` no existe como herramienta en esta ejecución (ToolSearch por nombre y por palabra clave, sin resultado); se usa el clon presente y el push se comprueba al final.

## Experimento de conversión · semana 30/12/2026–05/01/2027 (escrito el 29/12 antes de ver el dato; sigue vigente)
**Cambio:** dejar de publicar las promos de app como reel propio (martes y viernes) y que **Gestión Integral 7D** entre como **3 s finales** en los reels Jambo del hueco con mejor retención. **Estado: sin aplicar** (requiere decisión del dueño y cambio de `plan.json`; PR 105).
**Línea base (23–29/12):** visitas al perfil 0,24–0,25 % del alcance, 0 toques, 0 `solicitar_vista` reales con `src=bio` de gestion-integral-7d, promos de app con 7–13 vistas. Lectura 24–30/12: visitas 0,21 %, 0 toques, 0 solicitudes.
**Regla de decisión (05/01/2027):** se mantiene si, en los 7 días siguientes a su aplicación, hay **≥ 1 `solicitar_vista` de gestion-integral-7d con `src=bio` o `src=instagram` fuera de ráfagas e internas** o las visitas al perfil llegan a **≥ 0,5 % del alcance semanal**; si no, se descarta y el 06/01 la bio pasa a `/demo?src=bio` (la única página a la que la bio sí lleva visitas reales). Si el experimento no se aplica antes del 02/01, el 05/01 se anota «no ejecutado» y se pasa directamente a la prueba de la bio hacia `/demo?src=bio`.
