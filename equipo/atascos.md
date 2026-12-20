# Atascos de la cola (generado por herramientas/atascos.py; no editar a mano)
Actualizado: 2026-12-20 22:54 UTC · 3 piezas paradas.
Regla (DIRECTIVA §7 bis): cada rol empieza su pasada por SUS filas de aquí, de arriba abajo.

Por rol: Calidad 2, Supervisor 1

| Urgencia | Pieza | Sale | Tipo | Rol | Motivo | Arreglo |
|---|---|---|---|---|---|---|
| URGENTE (hora pasada) | 814_medicator_pastilla_de_hoy | 2026-12-20T13:40:00+01:00 | aprobada_vencida | Supervisor | aprobada y con la hora pasada sin publicar | mirar registro.log (token, cuota) y lanzar ciclo.yml; si no hay hueco, mover «cuando» |
| sale en < 72 h | rec568_ex1_menu_cena_suplementos | 2026-12-22T12:35:00+01:00 | sin_nota | Calidad | renderizada hace 0.0 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 72 h | rec604_gp1_decimo_lavadora_loteria | 2026-12-22T15:05:00+01:00 | sin_nota | Calidad | renderizada hace 0.0 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
