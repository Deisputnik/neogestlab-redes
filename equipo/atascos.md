# Atascos de la cola (generado por herramientas/atascos.py; no editar a mano)
Actualizado: 2026-12-21 23:15 UTC · 4 piezas paradas.
Regla (DIRECTIVA §7 bis): cada rol empieza su pasada por SUS filas de aquí, de arriba abajo.

Por rol: Calidad 2, Supervisor 2

| Urgencia | Pieza | Sale | Tipo | Rol | Motivo | Arreglo |
|---|---|---|---|---|---|---|
| URGENTE (hora pasada) | 666_jambo_cena_casera_codigo_de_barras | 2026-12-21T16:30:00+01:00 | aprobada_vencida | Supervisor | aprobada y con la hora pasada sin publicar | mirar registro.log (token, cuota) y lanzar ciclo.yml; si no hay hueco, mover «cuando» |
| URGENTE (hora pasada) | 667_jambo_jamon_oler_a_euro | 2026-12-21T19:40:00+01:00 | aprobada_vencida | Supervisor | aprobada y con la hora pasada sin publicar | mirar registro.log (token, cuota) y lanzar ciclo.yml; si no hay hueco, mover «cuando» |
| sale en < 24 h | 668_promo_todo_un_mundo_voz | 2026-12-22T13:00:00+01:00 | sin_nota | Calidad | renderizada hace 0.0 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 72 h | 669_promo_menos_papeleo | 2026-12-23T13:00:00+01:00 | sin_nota | Calidad | renderizada hace 0.0 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
