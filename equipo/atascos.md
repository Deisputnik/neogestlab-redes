# Atascos de la cola (generado por herramientas/atascos.py; no editar a mano)
Actualizado: 2026-12-19 01:57 UTC · 5 piezas paradas.
Regla (DIRECTIVA §7 bis): cada rol empieza su pasada por SUS filas de aquí, de arriba abajo.

Por rol: Calidad 2, Creador 2, Supervisor 1

| Urgencia | Pieza | Sale | Tipo | Rol | Motivo | Arreglo |
|---|---|---|---|---|---|---|
| sale en < 24 h | rec539_ex0_clave_wifi | 2026-12-19T10:00:00+01:00 | rechazada | Creador | MECÁNICO control_audio.json aprobado=false (el audio no coincide con el guion o incumple medidas): voz distinta del guion: faltan ['tranquila', 'rosa', 'eso', 'cae', 'por', 'satelite', 'lo', 'se', 'seguro', 'cono', 'rosa', 'llevas', 'seis', 'meses', 'chupando' | CREADOR: corregir lo mecánico indicado en motivos (audio/voz, duración, texto del post o campos v7) y volver a render; veredicto del respaldo por reglas en código, sin LLM. |
| sale en < 24 h | rec563_gp0_sms_paquete_falso_euro | 2026-12-19T12:35:00+01:00 | rechazada | Creador | El título de YouTube ('Cuando tu cuñado paga un euro (completo) #Shorts') tiene 48 caracteres, superando el límite máximo establecido de 45 caracteres. | CREADOR: acortar el título de YouTube en post.json a 45 caracteres o menos (por ejemplo, 'Cuando tu cuñado paga un euro #Shorts'). Basta con actualizar post.json, no hace falta rehacer el vídeo. |
| sale en < 24 h | rec576_ex0_decimo_de_palabra | 2026-12-19T15:05:00+01:00 | sin_nota | Calidad | renderizada hace 0.0 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 24 h | 655_jambo_balcon_web_bulos | 2026-12-19T16:30:00+01:00 | sin_nota | Calidad | renderizada hace 0.0 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 24 h | 656_jambo_derrama_cafe_devuelto | 2026-12-19T19:40:00+01:00 | sin_render | Supervisor | pendiente de render del ciclo | si pasa de 1 h, lanzar ciclo.yml |
