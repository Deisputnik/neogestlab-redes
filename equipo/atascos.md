# Atascos de la cola (generado por herramientas/atascos.py; no editar a mano)
Actualizado: 2026-12-22 23:02 UTC · 2 piezas paradas.
Regla (DIRECTIVA §7 bis): cada rol empieza su pasada por SUS filas de aquí, de arriba abajo.

Por rol: Calidad 1, Creador 1

| Urgencia | Pieza | Sale | Tipo | Rol | Motivo | Arreglo |
|---|---|---|---|---|---|---|
| sale en < 24 h | 813_gestion_integral_7d_traer_datos_v2 | 2026-12-23T17:30:00+01:00 | sin_nota | Calidad | renderizada hace 0.0 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 72 h | rec608_gp0_tarifa_luz_precio_amigo | 2026-12-24T10:30:00+01:00 | rechazada | Creador | El título de YouTube en post.json («Cuando tu cuñado cambia la luz (completo) #Shorts») tiene 49 caracteres, superando el máximo de 45 caracteres permitido. | CREADOR: acortar el título de post.json.youtube.titulo a 45 caracteres o menos (por ejemplo, «Cuando tu cuñado cambia la luz #Shorts»). No requiere nuevo renderizado de vídeo. |
