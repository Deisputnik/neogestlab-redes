# Atascos de la cola (generado por herramientas/atascos.py; no editar a mano)
Actualizado: 2026-12-25 00:05 UTC · 5 piezas paradas.
Regla (DIRECTIVA §7 bis): cada rol empieza su pasada por SUS filas de aquí, de arriba abajo.

Por rol: Calidad 2, Supervisor 3

| Urgencia | Pieza | Sale | Tipo | Rol | Motivo | Arreglo |
|---|---|---|---|---|---|---|
| sale en < 72 h | 820_te_afecta_verifactu | 2026-12-27T13:40:00+01:00 | sin_nota | Calidad | renderizada hace 0.0 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 72 h | 821_te_afecta_factura_electronica | 2026-12-28T13:40:00+01:00 | sin_nota | Calidad | renderizada hace 0.0 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| más adelante | 822_te_afecta_asistentes_ia | 2026-12-29T13:40:00+01:00 | sin_render | Supervisor | esperando al ciclo (descarga del vídeo externo) | si pasa de 1 h, lanzar ciclo.yml |
| más adelante | 823_te_afecta_mensajes_falsos | 2026-12-30T13:40:00+01:00 | sin_render | Supervisor | esperando al ciclo (descarga del vídeo externo) | si pasa de 1 h, lanzar ciclo.yml |
| más adelante | 824_te_afecta_envases | 2026-12-31T13:40:00+01:00 | sin_render | Supervisor | esperando al ciclo (descarga del vídeo externo) | si pasa de 1 h, lanzar ciclo.yml |
