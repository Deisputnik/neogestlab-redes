# Revisión de monetización · 05/12/2026 (Supervisor)

## Medido (7 días 28/11–05/12)
- Instagram: 1.598 seguidores (neto 0); alcance 3.660 (3.624 no seguidores); vistas 4.611 (+377 %); 39 reels; visitas al perfil 8; toques de enlace 0; toques de web 0; interacciones 112 (0 comentarios, 1 guardado).
- Base44 Clic (sin tráfico interno, 30/11–05/12): 8 visitas a /solicitar con src=youtube; 0 con src=instagram; 1 con src=bio (a /demo, 03/12).
- SolicitudInfo: 4 en total; 0 nuevas desde el 22/11. Las 3 del 22/11 no estaban en leads.json: probable prueba interna, sin confirmar.
- Altas en prueba gratuita de Gestión Integral 7D: no medible. Euros confirmados: 0. DMs: sin hilos nuevos desde el 14/11.
- Episodios de humor: 119–151 vistas cada uno. Promos de app del 04/12: 20–24 vistas, abandono 81–94 %.

## Incumple §0.9
1. La URL con src=instagram va en el pie del reel, donde Instagram no la hace clicable: 0 visitas con src=instagram y 0 toques de enlace. El enlace del perfil lleva a neogestlab.com, no a /solicitar.
2. El reel de las 11:09 UTC (bote del regalo) lleva el cierre sin URL y con `\n` literales en el pie.
3. Las promos de app no igualan el rendimiento del humor (×5–6 menos vistas).
4. Las 8 piezas de hoy están entre 120 y 149 vistas: no hay ganador de gancho estadístico. Mejores (provisional): «La respuesta de Neo…» 151, «Cuando pasas frío en casa y la factura sube» 149, «El vecino que taladra a todas horas» 148.
5. Cierre exacto: presente en humor y en la promo del catálogo; no verificable en Patinete al Día y Neogest Taller (texto truncado).

## Corregido
- `/solicitar` ya registra visitas con src (`solicitar_vista`): el atasco de medición queda resuelto.

## Experimento de la semana (06–12/12)
Estado: ARRANCADO el 06/12/2026. El dueño cambió el enlace del perfil y se verificó en el perfil (primer enlace = `…/solicitar?app=gestion-integral-7d&src=bio`; el perfil muestra un segundo enlace, probablemente neogestlab.com, que puede restar clics).
Cambio: el enlace del perfil de Instagram pasa a `…/solicitar?app=gestion-integral-7d&src=bio`; los 3 s finales dicen «Pide tu prueba gratuita: enlace en el perfil»; se quita la URL del pie.
Regla (se lee el 12/12 en Clic con utm=bio): ≥5 visitas y ≥1 solicitud real → se extiende a todas; 1–4 visitas y 0 solicitudes → una semana más y se cambia el cierre de la promo a la situación «catálogo en PDF»; 0 visitas → se descarta el método.
