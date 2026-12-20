# Atascos de la cola (generado por herramientas/atascos.py; no editar a mano)
Actualizado: 2026-12-20 10:51 UTC · 7 piezas paradas.
Regla (DIRECTIVA §7 bis): cada rol empieza su pasada por SUS filas de aquí, de arriba abajo.

Por rol: Calidad 5, Supervisor 2

| Urgencia | Pieza | Sale | Tipo | Rol | Motivo | Arreglo |
|---|---|---|---|---|---|---|
| sale en < 24 h | rec560_ex1_paquete_firmado_portal | 2026-12-20T12:30:00+01:00 | sin_nota | Calidad | renderizada hace 0.7 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 24 h | rec567_ex1_decimo_loteria_compartido | 2026-12-20T13:30:00+01:00 | sin_nota | Calidad | renderizada hace 0.7 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 24 h | 814_medicator_pastilla_de_hoy | 2026-12-20T13:40:00+01:00 | sin_render | Supervisor | episodio sin vídeo todavía (sin render) | lo renderiza render_piezas.yml (lo lanza el Controlador) |
| sale en < 24 h | rec578_ex1_piso_turistico_tercero | 2026-12-20T14:30:00+01:00 | sin_nota | Calidad | renderizada hace 0.0 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 24 h | 664_jambo_quien_calla_acepta | 2026-12-20T16:30:00+01:00 | sin_nota | Calidad | renderizada hace 1.7 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 24 h | rec562_ex1_termostato_grados_congelados | 2026-12-20T18:05:00+01:00 | sin_nota | Calidad | renderizada hace 0.0 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 24 h | rec565_gp1_decimo_gordo_compartido_lavadora | 2026-12-20T23:30:00+01:00 | sin_render | Supervisor | esperando al ciclo (descarga del vídeo externo) | si pasa de 1 h, lanzar ciclo.yml |
