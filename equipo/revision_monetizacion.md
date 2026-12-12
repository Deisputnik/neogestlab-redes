# Revisión de monetización · 12/12/2026 (Supervisor)

## Medido (Instagram 7 días hasta el 12/12 22:13 UTC; Base44 Clic y SolicitudInfo; repo)
- Instagram: 1.599 seguidores (neto 0: 4 altas, 4 bajas); alcance 7.034 (+85,6 % frente a la semana anterior); vistas 9.914 (todas orgánicas, +103,5 %); 50 piezas en 7 días (49 reels y 1 de feed); cuentas que interactúan 153; visitas al perfil 20 (0,28 % del alcance); toques de enlace 0 (website_taps 0, link_taps 0).
- Piezas de hoy (12/12 UTC, 9 reels, todas provisionales por tener menos de 48 h): 150, 134, 144, 253, 125, 144 y 122 vistas los siete Jambo (≈1× lo habitual; el de «dividir la cuenta igual» llega a 253); la promo de Gestoría7D (21:11 UTC) 0 vistas con 1 h de vida (aún sin dato) y el último Jambo (22:00 UTC) 3. Visionado medio de tres de hoy: 28,1 s (derrama del portal), 11,8 s (gotera) y 9,2 s (citas del médico), con 20–34 % de salto.
- Mejor pieza de la semana, medida con `ig_post_stats`: «Cuando te escribe un hijo que no tienes» (07/12 16:08 UTC), 1.275 vistas, 1.064 de alcance, 17,9 s de visionado medio, 24,7 % de salto, 38 «me gusta». Sigue siendo la única con ×9; el resto de la semana está entre 90 y 253 vistas. (El `aprendizaje_semana.md` ordena por vistas/hora y pone arriba piezas de hoy porque sus horas son pocas; no se usa para fijar el gancho.)
- Clic, visitas a `/solicitar` (`solicitar_vista`, sin internas) desde el 06/12: `src=bio` 6 brutas = 4 de la ráfaga del 06/12 08:05–08:06 UTC + 2 reales (07/12 23:12 con referer l.instagram.com; 09/12 18:25); `src=instagram` 2; `src=youtube` 8 = 3 del 06/12 (Secretario) + 5 de hoy (Gestoría7D). Hoy: 0 visitas nuevas con `src=bio`. Las 5 de `src=youtube` entran entre 21:11 y 21:40 UTC sin referer, justo tras publicar la promo de Gestoría7D (21:11 UTC): 3 en 1 segundo (21:11:13–14) con patrón de ráfaga automática y 2 sueltas (21:39:13 y 21:40:45); no se pueden atribuir a personas y no cuentan como visitas reales.
- SolicitudInfo: 4 en total, 0 nuevas desde el 22/11. Euros confirmados: 0 (solo los confirma el dueño).
- YouTube: sigue sin poder medirse desde Buzzfy (`yt_channel`: «No YouTube account is connected»). Dato de respaldo del repo (`aprendizaje_semana.md`, YouTube Data API, 12/12 20:10 UTC): media 5,37 vistas/h (117 piezas) y promos de app 0,1 vistas/h (22 piezas, 0,02× la media). La curva de retención de YouTube sigue sin leerse por falta del alcance `yt-analytics.readonly` en el token (guía en `equipo/youtube_analytics_alcance.md`).
- No medido: altas reales en prueba gratuita de Gestión Integral 7D (no hay registro de altas accesible) y DMs. Primer arreglo pendiente: conectar YouTube a Buzzfy y dar el alcance de analytics al token (ya en `pendiente_usuario.md`, rama del PR #93).

## Incumple §0.9
1. **Promo del Secretario sin el cierre de §3 (pendiente de decisión del dueño):** la 811 (sale el 16/12 13:40, nota 92) cierra con «Solicita información gratuita», igual que la publicada el 11/12. §3 solo exceptúa a Factura7D y la directiva solo fija «Solicita información gratuita» para Recepcionista 24h. No la toco (decisión de oferta de lanzamiento); queda una línea de decisión para el dueño.
2. **Embudo roto en el tramo perfil → clic:** 7.034 de alcance, 20 visitas al perfil (0,28 %) y 0 toques de enlace; la web mide 2 visitas reales con `src=bio` en 7 días. Ni el cierre ni el pie son hoy el cuello: el cuello es que casi nadie abre el perfil.
3. **Gancho de las 3 mejores de la semana:** las 8 piezas Jambo de hoy repiten «Cuando…» + conflicto doméstico + pregunta de una palabra, pero ninguna replica la situación absurda con personaje reconocible de «hijo que no tienes» (17,9 s de visionado medio): el patrón de las demás se queda en ≈1×. La promo de hoy (808) abre con «El trimestre se te echa encima.» (situación real de un autónomo en el fotograma 0, sin el patrón «Cuando…»).

## Cumple
- Las 5 promos de la cola 807, 810, 811, 812 y 813 están renderizadas (12/12 06:57–07:16 UTC, nota 92) y la 808 de Gestoría7D salió hoy a las 21:11 UTC (relevo, nota 93): el atasco del 08–11/12 («sin promo de app renderizada») queda resuelto por otra vía; el PR #93 ya no es la causa. La 808 lleva cierre §3 exacto, «Enlace en el perfil.» sin URL en el pie de Instagram, enlace `src=youtube` en la descripción de YouTube y precios y plan Gratis tomados de `hechos_verificados.json`; Facebook quedó omitido por el tope diario.
- Pie ya publicado en Instagram de las 8 piezas Jambo de hoy: «Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso. Enlace en el perfil.», sin URL.
- Cierre correcto en 807, 808, 812 («Pruébala gratis: 2 facturas al mes, sin permanencia») y 813; la 810 (Patinete al Día) lo lleva en la variante «¿Tienes un negocio? Pide tu prueba gratuita de Gestión Integral 7D: sin tarjeta, sin datos bancarios y sin compromiso».
- Cadencia: 9 reels hoy en UTC (8 Jambo y 1 promo) frente al máximo de 6 por canal. No he podido comprobar cuántos son rehechos, que van por su carril aparte y no cuentan en el máximo (§9 quater), así que no lo marco como incumplimiento.

## Corregido hoy
- `equipo/revision_monetizacion.md` y `equipo/leads.json` (línea del 12/12) subidos a main.
- `equipo/pendiente_usuario.md`, en la rama del PR #93 (no en main): la línea del PR #93 queda anotada como ya no necesaria y se añade la decisión del cierre del Secretario.
- No hay más arreglos a mi alcance: lo demás es código o datos de la cola (fuera del permiso de main) o piezas ya publicadas.

## Experimento de conversión (06–12/12): DECISIÓN
Medido desde el 06/12 (sin ráfaga ni internas): **2 visitas reales con `src=bio`**; 0 solicitudes; 0 toques de enlace en 7 días.
Regla escrita el 06/12: ≥5 visitas y ≥1 solicitud → se extiende a todas; **1–4 visitas y 0 solicitudes → una semana más y se cambia el cierre de la promo**; 0 visitas → se descarta.
Resultado: se aplica la fila «1–4 visitas y 0 solicitudes». El enlace de bio `…/solicitar?app=gestion-integral-7d&src=bio` y el pie «Enlace en el perfil.» (sin URL) se mantienen una semana más.

## Experimento de la semana siguiente (13–19/12)
Cambio de cierre de la promo: las promos de app pasan de cierre genérico a **cierre con oferta concreta** (plan o precio reales de `hechos_verificados.json`). Con concreto: 808 Gestoría7D (ya publicada; «Plan Gratis… desde 3,25 € al mes») y 812 Factura7D (17/12; «2 facturas al mes, sin permanencia»). Con cierre genérico, como control: 807 GPS Andaluz (14/12), 810 Patinete al Día (15/12) y 813 Gestión Integral 7D (18/12). No se re-renderiza ni se gasta voz: las 5 ya están montadas.
Medida: en Clic, visitas a `/solicitar` de cada app en las 24 h siguientes a su promo (`src=youtube`, `src=instagram` y `src=bio`), sin ráfagas ni internas, más las solicitudes nuevas en SolicitudInfo.
Regla de decisión (el 19/12): ≥1 solicitud real o ≥3 visitas reales a las apps con cierre concreto más que a las de control → el cierre concreto se aplica a todas las promos (solo con datos de `hechos_verificados.json`); 1–2 visitas reales en total y 0 solicitudes → el cierre no mueve nada: se declara de bajo rendimiento y la semana siguiente se ataca el tramo perfil → clic (visitas al perfil, hoy 0,28 % del alcance) con el gancho copiado de «hijo que no tienes»; 0 visitas → se descarta.
Aviso de potencia: con 20 visitas al perfil a la semana, la muestra es pequeña; la decisión es orientativa, no estadística.
