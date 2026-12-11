# Revisión de monetización · 11/12/2026 (Supervisor)

## Medido (Instagram 7 días hasta el 11/12 22:12 UTC; Base44 Clic y SolicitudInfo)
- Instagram: 1.598 seguidores (neto +1: 4 altas, 3 bajas); alcance 7.000 (+122 % frente a la semana anterior); vistas 10.098 (todas orgánicas); 49 piezas en 7 días (48 reels y 1 de feed); visitas al perfil 21 (0,3 % del alcance); toques de enlace 0 (website_taps 0, link_taps 0).
- Piezas de hoy (11/12, 7 reels; las 4 últimas aún provisionales): 171, 110, 120, 145, 113 y 131 vistas (0,86×–1,34× la mediana) y la promo del Secretario (14:26 UTC) 18 vistas, 0,14× la mediana, la peor. El Jambo/«¿Sabías que?» se mantiene plano alrededor de 1× y ninguno replica a la mejor.
- Mejor pieza de la semana, medida con `ig_post_stats`: «Cuando te escribe un hijo que no tienes» (07/12 16:08 UTC), 1.273 vistas, 1.064 de alcance, 17,9 s de visionado medio, 24,6 % de salto, 38 «me gusta». Es la única con ×9: el resto de la semana está entre 90 y 189 vistas. (El `top` de `ig_weekly_summary` no la incluye: ese resumen lista 189, 179 y 175 vistas; para el gancho se usa la medida directa.)
- Promo de app de la semana: «Domingo por la noche. Tú, haciendo facturas.» (07/12 08:10 UTC): 90 vistas, 3,2 s de visionado medio, 75 % de salto. Confirma que abrir con tarea de oficina no engancha.
- Clic, visitas a `/solicitar` (`solicitar_vista`, sin tráfico interno) desde el 06/12: `src=bio` 6 brutas = 4 de la ráfaga del 06/12 08:05–08:06 UTC + 2 reales (07/12 23:12 con referer l.instagram.com; 09/12 18:25 sin referer); `src=instagram` 2; `src=youtube` 3. Hoy ninguna visita nueva con `src` (sí 2 visitas a `/solicitar` sin `src`, producto «gestion», directo, 14:40:04 y 14:40:06 UTC, sin referer: no atribuibles a ninguna red, no cuentan).
- SolicitudInfo: 4 en total; 0 nuevas desde el 22/11. Euros confirmados: 0.
- No medido: YouTube (la cuenta sigue sin conectar a Buzzfy: `yt_channel` falla), altas reales en prueba gratuita de Gestión Integral 7D (no hay registro de altas accesible) y DMs. Primer arreglo pendiente: conectar YouTube a Buzzfy (ya está en `pendiente_usuario.md`).

## Incumple §0.9
1. **Sigue sin haber promo de app renderizada: el arreglo del 10/12 no está en main.** El PR #93 (`render_piezas.yml`, 1 línea, mergeable) continúa abierto; en main el filtro sigue ignorando toda pieza con la clave `"renderizado"` aunque valga `false`. Las 6 promos (807, 808, 810–813) siguen con `renderizado: false` y `atascos.md` las marca «sin render»; la 808 sale el 13/12 13:40 (Madrid) y la 807 el 14/12. Yo no puedo fusionar un workflow: requiere al dueño (línea en `pendiente_usuario.md`, rama del PR #93).
2. **Promo del Secretario publicada hoy sin el cierre de §3:** el pie termina en «Solicita información gratuita. By Neogest Lab.», sin «Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso» y sin «Enlace en el perfil». La cola (811) lleva el mismo cierre por la oferta de lanzamiento del Secretario (demostración guiada); §3 solo exceptúa Factura7D y la directiva solo fija «Solicita información gratuita» para Recepcionista 24h. No lo toco (pieza ya publicada y decisión de oferta); queda anotado para decidir si el Secretario tiene excepción escrita. Además rindió 0,14×: no arrancó con el patrón «Cuando…».
3. Gancho de las 3 mejores de la semana: las piezas de hoy usan el patrón «Cuando…» + conflicto doméstico + pregunta de una palabra, pero ninguna replica el de «hijo que no tienes» (situación absurda con un personaje que el espectador reconoce, 17,9 s de visionado medio). El patrón de las demás se queda en ~1×.
4. Embudo roto en el tramo perfil → clic: 7.000 de alcance, 21 visitas al perfil (0,3 %), 0 toques de enlace; 2 visitas reales a `/solicitar` con `src=bio` en 6 días.

## Cumple
- Pie ya publicado en Instagram de las 6 piezas Jambo/«¿Sabías que?» de hoy: «Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso. Enlace en el perfil.» sin URL.
- Las 4 promos de la cola que no son del Secretario llevan el cierre correcto (808 y 813 con la URL `src=instagram` en el `texto`, que es correcto; 812 con «Pruébala gratis: 2 facturas al mes, sin permanencia. Enlace en el perfil.»).

## Corregido hoy
- `equipo/pendiente_usuario.md`: nueva línea en la rama del PR #93 (no en main) para que el dueño fusione el PR; sigue sin fusionar, como manda el permiso.
- `leads.json` con la línea del 11/12.
- No hay más arreglos a mi alcance: el resto es código de workflows (fuera del permiso de main) o publicación ya hecha.

## Experimento de conversión (06–12/12)
Estado: EN CURSO (día 6 de 7; se decide mañana 12/12). Enlace de bio `…/solicitar?app=gestion-integral-7d&src=bio`; pie de Instagram con «Enlace en el perfil.» y sin URL desde el 09/12.
Medido desde el 06/12 (sin ráfaga ni internas): 2 visitas reales con `src=bio`; 0 solicitudes; 0 toques de enlace en 7 días.
Regla (se aplica el 12/12): ≥5 visitas y ≥1 solicitud real → se extiende a todas; 1–4 visitas y 0 solicitudes → una semana más y se cambia el cierre de la promo; 0 visitas → se descarta el método.
Lectura provisional: 2 visitas, 0 solicitudes → «una semana más» (regla de 1–4 visitas). Un día más no puede llevarlo a ≥5 visitas con 0 toques de enlace en la semana: es casi seguro que se aplica esa fila.

## Experimento de la semana siguiente (13–19/12), a aplicar el 12/12 si se cumple la lectura provisional
Cambio: mantener el enlace de bio y subir las visitas al perfil, que es donde se rompe el embudo. La primera promo de app que salga abre con una situación real de autónomo o pyme copiada del patrón «Cuando…» (no con una tarea de oficina) y su 3 s final nombra el «Enlace en el perfil» de Gestión Integral 7D. No se prometen funciones nuevas: antes de usar la idea «catálogo en PDF» hay que comprobar que existe en `equipo/hechos_verificados.json` (hoy no está comprobada).
Condición: depende de que el PR #93 se fusione antes del 13/12 13:40. Si no se fusiona, no hay promo de app y el experimento corre solo con las piezas Jambo (su 3 s final ya nombra «Enlace en el perfil»); la regla de decisión no cambia, pero se anota en la revisión del 19/12 que la variable «promo» no se pudo probar.
Regla de decisión (el 19/12, en Clic con `src=bio`, sin ráfagas ni internas): ≥5 visitas reales y ≥1 solicitud → se mantiene y se extiende a todas las promos; 1–4 visitas y 0 solicitudes → el método de bio se declara de bajo rendimiento y la semana siguiente se prueba un enlace por red distinto (`src=youtube` en la descripción ya funciona: 3 visitas); 0 visitas → se descarta.
