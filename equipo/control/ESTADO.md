# Estado del Controlador (automático; no editar a mano)
Última pasada: 2026-12-01 19:09 UTC · semáforo: ROJO · reserva: ALERTA (1 aprobadas)

## Piezas paradas
| Pieza | Tipo | Rol | Sale (h) | Acción automática |
|---|---|---|---|---|
| rec541_gancho0_termostato_invierno | rechazada | Creador | 13.3 | ninguna |
| rec542_remate7_derrama_humedad | rechazada | Creador | 17.3 | ninguna |
| 554_jambo_grupo_whatsapp_vecinos | espera_voz | Cuota | 16.5 | ESPERA |
| 548_jambo_tupper_lentejas_congelador | espera_voz | Cuota | 18.3 | ESPERA |
| 549_jambo_robot_aspirador_billete | espera_voz | Cuota | 20.3 | ESPERA |
| 550_jambo_deberes_mates_ia | espera_voz | Cuota | 23.5 | ESPERA |
| 551_jambo_paquete_vecino_misterioso | sin_render | Supervisor | 25.3 | R7 |
| 552_jambo_factura_agua_cisterna | sin_render | Supervisor | 40.5 | R7 |
| 553_jambo_menu_nevera_vacia | sin_render | Supervisor | 42.3 | R7 |
| 555_jambo_deberes_colegio_ia | sin_render | Supervisor | 44.3 | R7 |
| 556_jambo_fichar_turno_rotativo | sin_render | Supervisor | 47.5 | R7 |
| 546_jambo_devolucion_paquete_ropa | espera_voz | Cuota | 49.3 | ESPERA |

## Acciones de esta pasada
- 2026-12-01T19:09:41Z · R9 · expirar cola/709_patinete_al_dia_tutorial · borrada: rechazada por Calidad (nota 82) y su hora pasó hace 6.5 h

## Últimas 10 acciones
- 2026-12-01T15:02:52Z · R2 · lanzar calidad_api.yml · lanzado
- 2026-12-01T15:02:52Z · R4 · lanzar ciclo.yml · lanzado
- 2026-12-01T15:02:52Z · R7 · lanzar render_episodios.yml · lanzado
- 2026-12-01T15:53:50Z · R12 · reprogramar 554_jambo_grupo_whatsapp_vecinos · movida: 2026-12-01T19:40:00+01:00 -> 2026-12-02T12:40:00+01:00 · capacidad de voz: no cabe a su hora con la cuota real de las claves
- 2026-12-01T15:53:50Z · R12 · reprogramar 546_jambo_devolucion_paquete_ropa · movida: 2026-12-01T21:30:00+01:00 -> 2026-12-03T21:30:00+01:00 · capacidad de voz: no cabe a su hora con la cuota real de las claves
- 2026-12-01T15:53:50Z · R4 · lanzar ciclo.yml · lanzado
- 2026-12-01T15:53:50Z · R7 · lanzar render_episodios.yml · lanzado
- 2026-12-01T15:53:50Z · R11 · lanzar render_recortes.yml · lanzado
- 2026-12-01T18:10:19Z · R11 · lanzar render_recortes.yml · lanzado
- 2026-12-01T19:09:41Z · R9 · expirar cola/709_patinete_al_dia_tutorial · borrada: rechazada por Calidad (nota 82) y su hora pasó hace 6.5 h

## Expiradas (R9, últimas 5)
- 2026-11-29T18:34:32Z · 537_jambo_suscripciones_fantasma · rechazada por Calidad (nota 84) y su hora pasó hace 11.1 h
- 2026-11-29T18:54:06Z · 708_patinete_al_dia_promo · rechazada por Calidad (nota 70) y su hora pasó hace 6.2 h
- 2026-12-01T06:07:56Z · 540_jambo_suscripcion_gimnasio · episodio sin vídeo renderizado y su hora pasó hace 16.6 h
- 2026-12-01T09:09:11Z · 543_jambo_suscripciones_fantasma · episodio sin vídeo renderizado y su hora pasó hace 12.7 h
- 2026-12-01T19:09:41Z · 709_patinete_al_dia_tutorial · rechazada por Calidad (nota 82) y su hora pasó hace 6.5 h

## Reprogramadas (R12: movidas al siguiente hueco en vez de expirar, últimas 6)
- 2026-12-01T15:53:50Z · 554_jambo_grupo_whatsapp_vecinos · 2026-12-01T19:40:00+01:00 -> 2026-12-02T12:40:00+01:00 · capacidad de voz: no cabe a su hora con la cuota real de las claves
- 2026-12-01T15:53:50Z · 546_jambo_devolucion_paquete_ropa · 2026-12-01T21:30:00+01:00 -> 2026-12-03T21:30:00+01:00 · capacidad de voz: no cabe a su hora con la cuota real de las claves

## Capacidad de voz de Gemini (hoy / mañana)
- Hoy (hasta el reinicio de cuota, 2026-12-02 08:00 UTC): 1 peticiones libres = 0 episodios típicos con voz · Mañana: 60 peticiones = 6 episodios
- Por clave (libres hoy): clave 1: 0, clave 2: 0 (no sirve 3 voces), clave 3: 1 (no sirve 3 voces)
- Voces que sirve cada clave: conchaqueton → 1; felipe → 1; jambo → 1; rosa → 1,2,3; sindy → 1
- Episodios en cola con voz pendiente: 10 (37.0 peticiones); fuera de capacidad a su hora: ninguno

## En espera de voz (sin cuota ElevenLabs/Gemini; nunca se usa otra voz)
- 546_jambo_devolucion_paquete_ropa · gemini: faltan 2 de 9 réplicas del reparto (7 ya aprobadas y guardadas; se completa en las próximas pasadas) · desde 2026-12-01T08:30:13+00:00
- 548_jambo_tupper_lentejas_congelador · gemini: faltan 6 de 9 réplicas del reparto (3 ya aprobadas y guardadas; se completa en las próximas pasadas) · desde 2026-11-30T21:18:48+00:00
- 549_jambo_robot_aspirador_billete · gemini: faltan 6 de 9 réplicas del reparto (3 ya aprobadas y guardadas; se completa en las próximas pasadas) · desde 2026-12-01T09:17:21+00:00
- 550_jambo_deberes_mates_ia · gemini: faltan 9 de 9 réplicas del reparto (0 ya aprobadas y guardadas; se completa en las próximas pasadas) · desde 2026-12-01T17:11:04+00:00
- 554_jambo_grupo_whatsapp_vecinos · gemini: faltan 1 de 9 réplicas del reparto (8 ya aprobadas y guardadas; se completa en las próximas pasadas) · desde 2026-12-01T08:30:12+00:00

## Sin solución automática
- (ninguna)
