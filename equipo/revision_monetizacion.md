# Revisión de monetización · 10/12/2026 (Supervisor)

## Medido (Instagram 7 días hasta el 10/12 22:12 UTC; Base44 Clic y SolicitudInfo)
- Instagram: 1.597 seguidores (neto −1: 2 altas, 3 bajas); alcance 7.236 (+203 % frente a la semana anterior, empujado por un solo reel); vistas 10.188; 53 piezas publicadas en 7 días; visitas al perfil 21; toques de enlace 0 (website_taps 0).
- Reels de hoy (10/12, 13:12, 16:12 y 21:11 UTC): 164, 155 y 119 vistas (1,18×, 1,12× y 0,86× la mediana; las dos últimas aún provisionales). Ninguna replica «Cuando te escribe un hijo que no tienes» (1.272 vistas el 07/12, ×9,15 la mediana).
- Clic, visitas a `/solicitar` (`solicitar_vista`, sin tráfico interno) desde el 06/12: `src=bio` 6 brutas = 4 de la ráfaga del 06/12 08:05–08:06 UTC + 2 reales (07/12 23:12 con referer l.instagram.com; 09/12 18:25 sin referer); `src=instagram` 2; `src=youtube` 3. Sin visitas nuevas con `src=bio`, `instagram` ni `youtube` el 10/12 (solo 1 visita interna con `src=bio` a APPCC Fácil, descartada).
- SolicitudInfo: 4 en total; 0 nuevas desde el 22/11 (las 4 ya figuran como «contactada»). Euros confirmados: 0.
- No medido: YouTube (la cuenta no está conectada a Buzzfy: `yt_channel` falla), altas reales en prueba gratuita de Gestión Integral 7D (no hay registro de altas accesible) y DMs. Primer arreglo pendiente: conectar YouTube a Buzzfy.

## Incumple §0.9
1. **Las 6 promos de app de la cola (807, 808, 810–813) no se renderizan: fallo de código.** En Instagram no consta ninguna promo de app desde el 08/12. El filtro de `render_piezas.yml` ignora toda pieza cuyo `post.json` contenga la clave `"renderizado"`, aunque valga `false` (= pendiente de re-render, que es lo que dejó el rescate de montaje del 10/12 15:36). `render/orquestar.mjs` sí lo interpreta bien (`!p.renderizado`), pero el filtro da `n=0` y salta el render: en la última pasada (22:10 UTC) los pasos de render salieron «skipped» con `n=0`. Las promos esperan con ElevenLabs en 25.867 caracteres (cuenta darbishf, leído en el log de Actions) y la más cercana (808) sale el 13/12 13:40. Los dos reels de facturas para autónomos (07/12 08:10 y 08/12 13:09 UTC) fueron de los más flojos de la semana (0,65× y 0,83× la mediana): la promo debe abrir con el patrón «Cuando…», no repetir ese formato.
2. Gancho de las 3 mejores de la semana: las piezas de hoy ya usan el patrón «Cuando…» + conflicto doméstico + pregunta de una palabra, pero ninguna replica el de la mejor. Sigue siendo el único tema con ×9.
3. Embudo roto en el tramo perfil → clic: 7.236 de alcance, 21 visitas al perfil (0,3 %) y 0 toques de enlace; solo 2 visitas reales a `/solicitar` con `src=bio` en 5 días.

## Cumple
- Pie ya publicado en Instagram de las 3 piezas de hoy: cierre «Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso. Enlace en el perfil.» sin URL (el 09/12 todavía llevaban la URL `src=instagram`).

## Corregido hoy
- `render_piezas.yml`: el filtro pasa a leer el JSON y considerar renderizada solo la pieza con `renderizado` verdadero; así las 6 promos paradas se renderizan en la siguiente pasada de las `:07/:37`. Va en una rama aparte con PR sin fusionar (es código, fuera del permiso de main).
- `leads.json` con la línea del 10/12.

## Experimento de conversión (06–12/12)
Estado: EN CURSO (día 5 de 7). Enlace de bio `…/solicitar?app=gestion-integral-7d&src=bio`; pie de Instagram con «Enlace en el perfil.» y sin URL desde el 09/12.
Medido desde el 06/12 (sin ráfaga ni internas): 2 visitas reales con `src=bio`; 0 solicitudes.
Regla (se aplica el 12/12): ≥5 visitas y ≥1 solicitud real → se extiende a todas; 1–4 visitas y 0 solicitudes → una semana más y se cambia el cierre de la promo; 0 visitas → se descarta el método.
Lectura provisional: 2 visitas, 0 solicitudes → «una semana más» (la regla de 1–4 visitas).

## Experimento de la semana siguiente (13–19/12), propuesto para aplicar el 12/12 si se cumple la lectura provisional
Cambio: mantener el enlace de bio y subir las visitas al perfil, que es donde se rompe el embudo: la primera promo de app que salga (808, 13/12 13:40, o la que renderice antes) abre con una situación real de autónomo/pyme copiada del patrón «Cuando…» y su 3 s final nombra el «Enlace en el perfil» de Gestión Integral 7D. No se prometen funciones nuevas: antes de usar la idea «catálogo en PDF» hay que comprobar que existe en `equipo/hechos_verificados.json` (hoy no está comprobada).
Regla de decisión (el 19/12, en Clic con `src=bio`, sin ráfagas ni internas): ≥5 visitas reales y ≥1 solicitud → se mantiene y se extiende a todas las promos; 1–4 visitas y 0 solicitudes → el método de bio se declara de bajo rendimiento y la semana siguiente se prueba un enlace por red distinto (`src=youtube` en la descripción ya funciona: 3 visitas); 0 visitas → se descarta.
