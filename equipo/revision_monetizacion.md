# Revisión de monetización · 19/12/2026 (Supervisor)

## Medido (Instagram 7 días hasta el 19/12 22:12 UTC; Base44 Clic y SolicitudInfo del Centro de Contenido Apps; Zernio; repo)
- Instagram: 1.597 seguidores (1 alta y 3 bajas en 7 días: neto −2; Zernio marca 1.598, se refresca una vez al día); alcance 5.781 (−21,8 %) y vistas 7.463 (−27,8 %, todas orgánicas); cuentas que interactúan 83 (−47,8 %); interacciones 118 (−47,1 %); 51 reels y 0 de feed; visitas al perfil 16 (0,28 % del alcance, −20 %); toques de enlace 0 (website_taps 0, link_taps 0). Instagram retrasa hasta 48 h los datos.
- Piezas de hoy en Instagram (19/12 UTC, 6 reels, todas provisionales): 07:48 138 vistas; 09:11 155; ¿Sabías que? 10:45 143; 12:02 148; 14:11 163; 17:12 115. Todas entre 0,92× y 1,30× la mediana. **Hoy no ha salido ninguna promo de app** (el hueco de las 13:40 Madrid lo ocupó un Jambo; `cola/` tiene 7 piezas y ninguna es promo).
- Cierre de la promo 813 Gestión Integral 7D (18/12 13:11 UTC): **21 vistas, 19 de alcance y 1 like a las 33 h** (0,17× la mediana; a las 9 h eran 8). Resto de promos de la semana: 807 GPS Andaluz 114 vistas, 810 Patinete al Día 34, 811 Secretario 15, 812 Factura7D 23. Las tres mejores de la semana (Buzzfy, 12–19/12) siguen siendo piezas de humor: trasto 188, ¿Sabías que? del banner 167, décimo a medias 163.
- Clic, `solicitar_vista` desde el 06/12: `src=bio` 21 brutas = 4 de la ráfaga del 06/12 08:05–08:06 UTC (referer Facebook) + 2 internas + 10 del recorrido multi-app del 18/12 (10:24–10:38 UTC) + 5 posibles reales; `src=youtube` 12 (todas en ráfagas tras publicar, última 13/12); `src=instagram` 2; `src=ig` 2. **Desde la revisión de ayer (18/12 22:12 UTC): 1 `solicitar_vista` con `src` (bio, hoy 12:38 UTC, slug `aj-reparacion-web`, sin referer), 0 con `src=youtube` y 0 con `src=instagram`.** Además 1 `bio` de `studio-beats-pro` a las 17:31 UTC (tras una `demo_abierta` directa 3 s antes; no es `solicitar_vista`), y 3 `inicio_vista` directas (09:18, 17:29, 20:36). Ya no hay las tandas de visitas directas de ayer.
- **`src=bio` reales acumuladas desde el 06/12 (sin ráfaga, sin internas y sin el recorrido de 10 apps): 5** (07/12 con referer l.instagram.com, 09/12, 18/12 ×2 y la de hoy). Contando el recorrido serían 15. Solo las dos primeras (07/12 y 09/12) son de Gestión Integral 7D; las otras tres son de `studio-beats-pro` (2) y `aj-reparacion-web` (1).
- SolicitudInfo: 4 en total, la última el 22/11; 0 nuevas. Euros confirmados: 0 (solo los confirma el dueño).
- Otros canales: TikTok 119 seguidores (sin cambio desde el 15/12). YouTube: sin lectura en directo (Buzzfy: sin cuenta de YouTube conectada); lo último es la foto de Studio del 19/12 (últimos 28 días hasta el 17/12): audiencia mensual 21,7 mil, +55 suscriptores, 98 % usuarios nuevos, México 29,2 %. Facebook: el primer comentario con el enlace de prueba sigue fallando con `HTTP 403 pages_manage_engagement`: **90 archivos `resultado.json` con ese error** (88 ayer).
- No medido: altas reales en prueba gratuita de Gestión Integral 7D (no hay registro accesible) y DMs. Primer arreglo pendiente: conectar YouTube a Buzzfy y dar el alcance `yt-analytics.readonly` al token.

## Incumple §0.9
1. **No hay promo en cola ni salió hoy:** el hueco de las 13:40 lo cubrió un Jambo. Sin promo no hay nada que cumpla el cierre §3 ni se pueda medir con `src`; la única promo de la semana con cierre completo y precios (813) rindió 0,17× la mediana. Los vídeos los hace el flujo de Actions, no esta tarea.
2. **813 abrió con una pregunta, no con «Cuando…»** («¿Cambias de programa y empiezas de cero?»): sin cambios, el gancho está dentro del vídeo renderizado. Las 6 piezas de hoy, en cambio, abren con «Cuando…» (5) o «¿Sabías que…?» (1) y rinden 0,92–1,30×.
3. **811 Secretario sin el cierre de §3** (el producto no tiene prueba gratuita) y **pie de la 810 con URL** (PR 94 sin fusionar, decisión del dueño). Sin cambios.
4. **Embudo roto en el tramo perfil → clic:** 5.781 cuentas alcanzadas, 16 visitas al perfil (0,28 %), 0 toques de enlace; `src=bio` real: 5 en 14 días. El cuello es que casi nadie abre el perfil.
5. **Facebook sin enlace de prueba desde el 22/11** (403 `pages_manage_engagement`). Solo lo resuelve el dueño.
6. **Medida contaminada:** el recorrido de 10 apps con `src=bio` del 18/12 y las ráfagas `src=youtube` tras publicar siguen dentro de `Clic` sin marcar `interno`. Hoy no se repiten, pero la medida sigue sin estar limpia.

## Cumple
- Pie ya publicado en Instagram de las 6 piezas de hoy (07:48, 09:11, 10:45, 12:02, 14:11 y 17:12 UTC; comprobado con `ig_posts`): «Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso. Enlace en el perfil.», sin URL.
- Ganchos de hoy: 5 «Cuando…» con situación cotidiana y 1 «¿Sabías que…?».
- Cadencia de hoy en Instagram: 6 piezas (tope diario), la última a las 17:12 UTC.

## Corregido hoy
- `equipo/revision_monetizacion.md` y `equipo/leads.json` (línea del 19/12) subidos a main (estado del push al final del resumen).
- `equipo/pendiente_usuario.md`: tres líneas nuevas (bio de Instagram, permiso de Facebook y YouTube en Buzzfy) en rama aparte con PR sin fusionar.
- Nada más a mi alcance con este permiso: el vídeo de una promo lo hace Actions y marcar `interno` en `Clic` es un cambio de la app.
- Aviso de acceso: en esta ejecución `add_repo` no existe como herramienta (buscada por nombre exacto y por palabra); el clon ya estaba y `gh api` confirma permiso de escritura (se verifica con el push).

## Experimento de conversión (13–19/12): cerrado hoy, decisión
Cierre con oferta concreta frente a cierre genérico. Salidas: 807 GPS Andaluz (control), 808 Gestoría7D (concreto), 810 Patinete al Día (control), 811 Secretario (fuera del contraste), 812 Factura7D (concreto) y 813 Gestión Integral 7D (control; ventana cerrada el 19/12 13:11 UTC).
Resultado final: **0 visitas reales atribuibles a ninguna de las 6 promos** (la única `solicitar_vista` con `src` desde ayer es de `aj-reparacion-web`, no de una promo del experimento) y **0 solicitudes nuevas**.
**Decisión (regla escrita el 13/12): 0 visitas → se descarta.** El cierre concreto no se generaliza; no hay evidencia a favor ni en contra con esta muestra.

## Experimento de la semana siguiente (20–26/12)
Atacar el tramo perfil → clic con el gancho. Cada promo nueva que salga abre con una situación «Cuando…» en el fotograma 0 y se compara con las promos sin situación ya medidas: 807 (114 vistas), 810 (34), 811 (15), 812 (23) y 813 (21). **Regla:** si la promo con «Cuando…» supera 148 vistas a las 24 h (el doble de la media de 807 y 810) y baja el abandono por debajo del 35 %, se rehacen las aperturas de todas las promos; si no, se descarta y se pasa a mejorar la bio (primera línea y llamada a la acción).
**Condición previa:** hoy no hay promo en cola. Si el 22/12 no ha salido ninguna, el experimento pasa a la bio: el dueño cambia la primera línea de la bio (línea en `pendiente_usuario.md`) y se mide hasta el 26/12; **regla:** visitas al perfil ≥ 0,5 % del alcance semanal (unas 29 por semana con el alcance de hoy) o ≥ 1 toque de enlace → se mantiene; por debajo → se descarta y se prueba otra primera línea.
Antes de leer visitas se excluyen las de patrones no orgánicos (recorrido multi-app sin referer, ráfagas de pocos segundos tras publicar, internas).
Aviso de potencia: con 16 visitas al perfil a la semana la muestra es pequeña; la decisión es orientativa, no estadística.
