# Atascos de la cola (generado por herramientas/atascos.py; no editar a mano)
Actualizado: 2026-11-30 19:10 UTC · 18 piezas paradas.
Regla (DIRECTIVA §7 bis): cada rol empieza su pasada por SUS filas de aquí, de arriba abajo.

Por rol: Calidad 2, Creador 1, Cuota 5, Supervisor 10

| Urgencia | Pieza | Sale | Tipo | Rol | Motivo | Arreglo |
|---|---|---|---|---|---|---|
| sale en < 24 h | rec542_golpe4_derrama_humedad | 2026-12-01T10:00:00+01:00 | sin_nota | Calidad | renderizada hace 0.0 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 24 h | 709_patinete_al_dia_tutorial | 2026-12-01T13:40:00+01:00 | rechazada | Creador | Bloqueo 11 (isotipo obligatorio): en todos los fotogramas inspeccionados, incluidos los de cierre (t=44.9s, 47.7s, 48.65s), solo aparece el texto plano 'By Neogest Lab' sobre fondo degradado. No se ve en ningún momento el isotipo 'N' de circuitos del kit 2026  | CREADOR: (1) Re-renderizar con la plantilla de cierre vigente que incluya el isotipo 2026 completo (N de circuitos + rótulo + 'By Neogest Lab' + 'Enlace en el perfil'), igual que en piezas ya aprobadas con esa tarjeta; revisar también que la insignia pequeña a |
| sale en < 24 h | rec541_golpe5_termostato_invierno | 2026-12-01T15:30:00+01:00 | sin_nota | Calidad | renderizada hace 0.0 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 24 h | rec539_golpe4_clave_wifi | 2026-12-01T17:55:00+01:00 | sin_render | Supervisor | esperando al ciclo (descarga del vídeo externo) | si pasa de 1 h, lanzar ciclo.yml |
| sale en < 72 h | 540_jambo_suscripcion_gimnasio | 2026-11-30T14:30:00+01:00 | espera_voz | Cuota | gemini sin cuota hoy (429/agotado; se reinicia a las 09:00 de Madrid): faltan 1 de 9 réplicas del reparto (8 ya guardadas) | se reintenta solo (cron de render_episodios.yml) cuando cambie el mes, el saldo, la clave o la cuota de Gemini |
| sale en < 72 h | 543_jambo_suscripciones_fantasma | 2026-11-30T21:30:00+01:00 | espera_voz | Cuota | gemini sin cuota hoy (429/agotado; se reinicia a las 09:00 de Madrid): faltan 7 de 7 réplicas del reparto (0 ya guardadas) | se reintenta solo (cron de render_episodios.yml) cuando cambie el mes, el saldo, la clave o la cuota de Gemini |
| sale en < 72 h | 544_jambo_cita_previa_medico | 2026-12-01T16:30:00+01:00 | espera_voz | Cuota | gemini sin cuota hoy (429/agotado; se reinicia a las 09:00 de Madrid): faltan 9 de 9 réplicas del reparto (0 ya guardadas) | se reintenta solo (cron de render_episodios.yml) cuando cambie el mes, el saldo, la clave o la cuota de Gemini |
| sale en < 72 h | rec542_gancho0_derrama_humedad | 2026-12-01T20:35:00+01:00 | sin_render | Supervisor | esperando al ciclo (descarga del vídeo externo) | si pasa de 1 h, lanzar ciclo.yml |
| sale en < 72 h | 546_jambo_devolucion_paquete_ropa | 2026-12-01T21:30:00+01:00 | espera_voz | Cuota | gemini sin cuota hoy (429/agotado; se reinicia a las 09:00 de Madrid): faltan 9 de 9 réplicas del reparto (0 ya guardadas) | se reintenta solo (cron de render_episodios.yml) cuando cambie el mes, el saldo, la clave o la cuota de Gemini |
| sale en < 72 h | rec541_gancho0_termostato_invierno | 2026-12-02T09:30:00+01:00 | sin_render | Supervisor | esperando al ciclo (descarga del vídeo externo) | si pasa de 1 h, lanzar ciclo.yml |
| sale en < 72 h | rec539_gancho0_clave_wifi | 2026-12-02T11:30:00+01:00 | sin_render | Supervisor | esperando al ciclo (descarga del vídeo externo) | si pasa de 1 h, lanzar ciclo.yml |
| sale en < 72 h | 547_jambo_menu_semanal_caducado | 2026-12-02T12:40:00+01:00 | espera_voz | Cuota | gemini sin cuota hoy (429/agotado; se reinicia a las 09:00 de Madrid): faltan 9 de 9 réplicas del reparto (0 ya guardadas) | se reintenta solo (cron de render_episodios.yml) cuando cambie el mes, el saldo, la clave o la cuota de Gemini |
| sale en < 72 h | 548_jambo_tupper_lentejas_congelador | 2026-12-02T14:30:00+01:00 | sin_render | Supervisor | pendiente de render del ciclo | si pasa de 1 h, lanzar ciclo.yml |
| sale en < 72 h | 549_jambo_robot_aspirador_billete | 2026-12-02T16:30:00+01:00 | sin_render | Supervisor | pendiente de render del ciclo | si pasa de 1 h, lanzar ciclo.yml |
| sale en < 72 h | 550_jambo_deberes_mates_ia | 2026-12-02T19:40:00+01:00 | sin_render | Supervisor | pendiente de render del ciclo | si pasa de 1 h, lanzar ciclo.yml |
| sale en < 72 h | 551_jambo_paquete_vecino_misterioso | 2026-12-02T21:30:00+01:00 | sin_render | Supervisor | pendiente de render del ciclo | si pasa de 1 h, lanzar ciclo.yml |
| sale en < 72 h | 552_jambo_factura_agua_cisterna | 2026-12-03T12:40:00+01:00 | sin_render | Supervisor | pendiente de render del ciclo | si pasa de 1 h, lanzar ciclo.yml |
| sale en < 72 h | 553_jambo_menu_nevera_vacia | 2026-12-03T14:30:00+01:00 | sin_render | Supervisor | pendiente de render del ciclo | si pasa de 1 h, lanzar ciclo.yml |
