# Atascos de la cola (generado por herramientas/atascos.py; no editar a mano)
Actualizado: 2026-11-30 08:54 UTC · 12 piezas paradas.
Regla (DIRECTIVA §7 bis): cada rol empieza su pasada por SUS filas de aquí, de arriba abajo.

Por rol: Calidad 3, Creador 1, Cuota 6, Supervisor 2

| Urgencia | Pieza | Sale | Tipo | Rol | Motivo | Arreglo |
|---|---|---|---|---|---|---|
| sale en < 24 h | 539_jambo_clave_wifi | 2026-11-30T12:40:00+01:00 | sin_nota | Calidad | renderizada hace 12.9 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 24 h | 541_jambo_termostato_invierno | 2026-11-30T16:30:00+01:00 | sin_nota | Calidad | renderizada hace 0.0 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 24 h | 542_jambo_derrama_humedad | 2026-11-30T19:40:00+01:00 | sin_nota | Calidad | renderizada hace 0.0 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 72 h | 540_jambo_suscripcion_gimnasio | 2026-11-30T14:30:00+01:00 | espera_voz | Cuota | gemini: faltan 1 de 9 réplicas del reparto (8 ya aprobadas y guardadas; se completa en las próximas pasadas) | se reintenta solo (cron de render_episodios.yml) cuando cambie el mes, el saldo, la clave o la cuota de Gemini |
| sale en < 72 h | 543_jambo_suscripciones_fantasma | 2026-11-30T21:30:00+01:00 | espera_voz | Cuota | gemini sin voces del reparto (sin cuota o sin clave; se reintenta en la siguiente pasada) | se reintenta solo (cron de render_episodios.yml) cuando cambie el mes, el saldo, la clave o la cuota de Gemini |
| sale en < 72 h | 709_patinete_al_dia_tutorial | 2026-12-01T13:40:00+01:00 | rechazada | Creador | Bloqueo 11 (isotipo obligatorio): en todos los fotogramas inspeccionados, incluidos los de cierre (t=44.9s, 47.7s, 48.65s), solo aparece el texto plano 'By Neogest Lab' sobre fondo degradado. No se ve en ningún momento el isotipo 'N' de circuitos del kit 2026  | CREADOR: (1) Re-renderizar con la plantilla de cierre vigente que incluya el isotipo 2026 completo (N de circuitos + rótulo + 'By Neogest Lab' + 'Enlace en el perfil'), igual que en piezas ya aprobadas con esa tarjeta; revisar también que la insignia pequeña a |
| sale en < 72 h | 544_jambo_cita_previa_medico | 2026-12-01T16:30:00+01:00 | espera_voz | Cuota | gemini sin voces del reparto (sin cuota o sin clave; se reintenta en la siguiente pasada) | se reintenta solo (cron de render_episodios.yml) cuando cambie el mes, el saldo, la clave o la cuota de Gemini |
| sale en < 72 h | 545_jambo_contrasena_wifi_vecino | 2026-12-01T19:40:00+01:00 | espera_voz | Cuota | gemini sin voces del reparto (sin cuota o sin clave; se reintenta en la siguiente pasada) | se reintenta solo (cron de render_episodios.yml) cuando cambie el mes, el saldo, la clave o la cuota de Gemini |
| sale en < 72 h | 546_jambo_devolucion_paquete_ropa | 2026-12-01T21:30:00+01:00 | espera_voz | Cuota | gemini sin voces del reparto (sin cuota o sin clave; se reintenta en la siguiente pasada) | se reintenta solo (cron de render_episodios.yml) cuando cambie el mes, el saldo, la clave o la cuota de Gemini |
| sale en < 72 h | 547_jambo_menu_semanal_caducado | 2026-12-02T12:40:00+01:00 | espera_voz | Cuota | gemini sin voces del reparto (sin cuota o sin clave; se reintenta en la siguiente pasada) | se reintenta solo (cron de render_episodios.yml) cuando cambie el mes, el saldo, la clave o la cuota de Gemini |
| sale en < 72 h | 548_jambo_tupper_lentejas_congelador | 2026-12-02T14:30:00+01:00 | sin_render | Supervisor | pendiente de render del ciclo | si pasa de 1 h, lanzar ciclo.yml |
| sale en < 72 h | 549_jambo_robot_aspirador_billete | 2026-12-02T16:30:00+01:00 | sin_render | Supervisor | pendiente de render del ciclo | si pasa de 1 h, lanzar ciclo.yml |
