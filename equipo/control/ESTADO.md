# Estado del Controlador (automático; no editar a mano)
Última pasada: 2026-12-02 08:34 UTC · semáforo: ROJO · reserva: ALERTA (0 aprobadas)

## Piezas paradas
| Pieza | Tipo | Rol | Sale (h) | Acción automática |
|---|---|---|---|---|
| rec541_gancho0_termostato_invierno | rechazada | Creador | -0.1 | R4 |
| rec542_remate7_derrama_humedad | rechazada | Creador | 3.9 | ninguna |
| rec544_golpe5_cita_previa_medico | rechazada | Creador | 8.3 | ninguna |
| 550_jambo_deberes_mates_ia | sin_render | Supervisor | 10.1 | R4 |
| 557_jambo_bote_cumpleanos_concha | sin_render | Supervisor | 11.9 | R7 |
| 554_jambo_grupo_whatsapp_vecinos | espera_voz | Cuota | 3.1 | ESPERA |
| rec547_golpe5_menu_semanal_caducado | rechazada | Creador | 25.9 | ninguna |
| 552_jambo_factura_agua_cisterna | sin_render | Supervisor | 27.1 | R7 |
| 553_jambo_menu_nevera_vacia | sin_render | Supervisor | 28.9 | R7 |
| 555_jambo_deberes_colegio_ia | sin_render | Supervisor | 30.9 | R7 |
| 556_jambo_fichar_turno_rotativo | sin_render | Supervisor | 34.1 | R7 |
| 546_jambo_devolucion_paquete_ropa | espera_voz | Cuota | 35.9 | ESPERA |
| 551_jambo_paquete_vecino_misterioso | sin_render | Supervisor | 51.1 | R7 |

## Acciones de esta pasada
- 2026-12-02T08:34:32Z · R12 · reprogramar 551_jambo_paquete_vecino_misterioso · movida: 2026-12-02T21:30:00+01:00 -> 2026-12-04T12:40:00+01:00 · capacidad de voz: no cabe a su hora con la cuota real de las claves
- 2026-12-02T08:34:32Z · R6 · montar_episodio.py · montado
- 2026-12-02T08:34:32Z · R7 · lanzar render_episodios.yml · lanzado

## Últimas 10 acciones
- 2026-12-01T18:10:19Z · R11 · lanzar render_recortes.yml · lanzado
- 2026-12-01T19:09:41Z · R9 · expirar cola/709_patinete_al_dia_tutorial · borrada: rechazada por Calidad (nota 82) y su hora pasó hace 6.5 h
- 2026-12-01T21:09:35Z · R11 · lanzar render_recortes.yml · lanzado
- 2026-12-02T02:12:45Z · R11 · lanzar render_recortes.yml · lanzado
- 2026-12-02T04:39:30Z · R7 · lanzar render_episodios.yml · lanzado
- 2026-12-02T04:39:30Z · R11 · lanzar render_recortes.yml · lanzado
- 2026-12-02T07:09:27Z · R11 · lanzar render_recortes.yml · lanzado
- 2026-12-02T08:34:32Z · R12 · reprogramar 551_jambo_paquete_vecino_misterioso · movida: 2026-12-02T21:30:00+01:00 -> 2026-12-04T12:40:00+01:00 · capacidad de voz: no cabe a su hora con la cuota real de las claves
- 2026-12-02T08:34:32Z · R6 · montar_episodio.py · montado
- 2026-12-02T08:34:32Z · R7 · lanzar render_episodios.yml · lanzado

## Expiradas (R9, últimas 5)
- 2026-11-29T18:34:32Z · 537_jambo_suscripciones_fantasma · rechazada por Calidad (nota 84) y su hora pasó hace 11.1 h
- 2026-11-29T18:54:06Z · 708_patinete_al_dia_promo · rechazada por Calidad (nota 70) y su hora pasó hace 6.2 h
- 2026-12-01T06:07:56Z · 540_jambo_suscripcion_gimnasio · episodio sin vídeo renderizado y su hora pasó hace 16.6 h
- 2026-12-01T09:09:11Z · 543_jambo_suscripciones_fantasma · episodio sin vídeo renderizado y su hora pasó hace 12.7 h
- 2026-12-01T19:09:41Z · 709_patinete_al_dia_tutorial · rechazada por Calidad (nota 82) y su hora pasó hace 6.5 h

## Reprogramadas (R12: movidas al siguiente hueco en vez de expirar, últimas 6)
- 2026-12-01T15:53:50Z · 554_jambo_grupo_whatsapp_vecinos · 2026-12-01T19:40:00+01:00 -> 2026-12-02T12:40:00+01:00 · capacidad de voz: no cabe a su hora con la cuota real de las claves
- 2026-12-01T15:53:50Z · 546_jambo_devolucion_paquete_ropa · 2026-12-01T21:30:00+01:00 -> 2026-12-03T21:30:00+01:00 · capacidad de voz: no cabe a su hora con la cuota real de las claves
- 2026-12-02T08:34:32Z · 551_jambo_paquete_vecino_misterioso · 2026-12-02T21:30:00+01:00 -> 2026-12-04T12:40:00+01:00 · capacidad de voz: no cabe a su hora con la cuota real de las claves

## Capacidad de voz de Gemini (hoy / mañana)
- Hoy (hasta el reinicio de cuota, 2026-12-03 08:00 UTC): 43 peticiones libres = 1 episodios típicos con voz · Mañana: 60 peticiones = 6 episodios
- Por clave (libres hoy): clave 1: 3, clave 2: 20 (no sirve 1 voces), clave 3: 20 (no sirve 1 voces)
- Voces que sirve cada clave: conchaqueton → 1; felipe → 1; jambo → 1; rosa → 1,2,3; sindy → 1
- Episodios en cola con voz pendiente: 8 (30.0 peticiones); fuera de capacidad a su hora: 557_jambo_bote_cumpleanos_concha

## En espera de voz (sin cuota ElevenLabs/Gemini; nunca se usa otra voz)
- 546_jambo_devolucion_paquete_ropa · gemini: faltan 2 de 9 réplicas del reparto (7 ya aprobadas y guardadas; se completa en las próximas pasadas) · desde 2026-12-01T08:30:13+00:00
- 554_jambo_grupo_whatsapp_vecinos · gemini: faltan 1 de 9 réplicas del reparto (8 ya aprobadas y guardadas; se completa en las próximas pasadas) · desde 2026-12-01T08:30:12+00:00

## Sin solución automática
- (ninguna)
