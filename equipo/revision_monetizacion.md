# Revisión de monetización · 09/12/2026 (Supervisor)

Nota: las revisiones del 07, 08 y 09/12 no llegaron al repo porque la sesión del Supervisor no tenía acceso de escritura (push 403). Esta revisión recoge las cifras que el Supervisor midió el 09/12 y se sube el mismo día desde una conversación del dueño, junto con las líneas de `leads.json` del 07, 08 y 09/12.

## Medido (Instagram 7 días; Base44 Clic desde el 06/12)
- Instagram: 1.597 seguidores (neto −1); alcance 7.380; toques de enlace 0.
- Clic, visitas a /solicitar desde el 06/12: `src=bio` 6 (2 si se descartan las 4 de la ráfaga del 06/12 08:05–08:06 UTC, probable verificación del cambio de enlace); `src=instagram` 2; `src=youtube` 3.
- SolicitudInfo: 4 en total; 0 nuevas desde el 22/11. Euros confirmados: 0.
- No medido: altas en prueba gratuita de Gestión Integral 7D (no hay registro de altas accesible), YouTube y DMs.

## Incumple §0.9
1. Los reels de hoy y las piezas de la cola llevaban la URL `src=instagram` en el pie, donde Instagram no la hace clicable (0 toques de enlace en toda la semana). El experimento pedía quitarla desde el 06/12.
2. Las promos de otras apps dicen «Enlace en el perfil», pero el enlace del perfil lleva a la solicitud de Gestión Integral 7D (visto el 08/12 con Factura7D).
3. Gancho de las 3 mejores piezas sin replicar en las piezas del día (última lectura, 08/12: «Cuando te escribe un hijo que no tienes» 1.271 vistas, ×8 sobre la mediana; «Cuando el vecino te pide la clave del wifi» 247; «El grupo de vecinos arde por un sillón» 241. Patrón: título «Cuando…» con conflicto doméstico concreto y pregunta de una palabra).

## Corregido hoy
- El pie de Instagram ya sale sin URL y con «Enlace en el perfil.»: `publicar_gh.py` (`pie_instagram`) lo cambia al publicar. Vale para toda la cola sin tocar ningún `post.json`; YouTube y Facebook conservan su enlace clicable. Con prueba (`herramientas/test_pie_instagram.py`) y anotado en la directiva (§3 y registro de cambios).
- `leads.json` al día con las líneas del 07, 08 y 09/12.

## Experimento de la semana (06–12/12)
Estado: EN CURSO (día 4 de 7). Visitas con `src=bio` acumuladas desde el 06/12: 6 brutas, 2 descontando la ráfaga de verificación; solicitudes reales: 0.
Cambio: el enlace del perfil de Instagram es `…/solicitar?app=gestion-integral-7d&src=bio`; el cierre dice «Enlace en el perfil»; la URL se quita del pie (hecho el 09/12; hasta entonces el pie la llevaba, así que los días 06–09 midieron el enlace de la bio con la URL todavía en el pie).
Regla (se aplica el 12/12 en Clic con utm=bio, descontando la ráfaga del 06/12 y las visitas internas): ≥5 visitas y ≥1 solicitud real → se extiende a todas; 1–4 visitas y 0 solicitudes → una semana más y se cambia el cierre de la promo a la situación «catálogo en PDF»; 0 visitas → se descarta el método.
Lectura provisional: 2 visitas reales y 0 solicitudes → una semana más.
