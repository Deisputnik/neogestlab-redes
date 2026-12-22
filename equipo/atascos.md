# Atascos de la cola (generado por herramientas/atascos.py; no editar a mano)
Actualizado: 2026-12-22 13:10 UTC · 4 piezas paradas.
Regla (DIRECTIVA §7 bis): cada rol empieza su pasada por SUS filas de aquí, de arriba abajo.

Por rol: Calidad 2, Creador 1, Supervisor 1

| Urgencia | Pieza | Sale | Tipo | Rol | Motivo | Arreglo |
|---|---|---|---|---|---|---|
| URGENTE (hora pasada) | 668_promo_todo_un_mundo_voz | 2026-12-22T08:30:00+01:00 | sin_nota | Calidad | renderizada hace 13.9 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| URGENTE (hora pasada) | 663_sabias_que_pringles_inventor_bote | 2026-12-22T11:30:00+01:00 | aprobada_vencida | Supervisor | aprobada y con la hora pasada sin publicar | mirar registro.log (token, cuota) y lanzar ciclo.yml; si no hay hueco, mover «cuando» |
| sale en < 24 h | 671_jambo_zona_bajas_emisiones_portal | 2026-12-22T21:30:00+01:00 | rechazada | Creador | MECÁNICO volumen -15.2 LUFS fuera de −14 ±1 | CREADOR: corregir lo mecánico indicado en motivos (audio/voz, duración, texto del post o campos v7) y volver a render; veredicto del respaldo por reglas en código, sin LLM. |
| sale en < 24 h | 669_promo_menos_papeleo | 2026-12-23T13:00:00+01:00 | sin_nota | Calidad | renderizada hace 13.9 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
