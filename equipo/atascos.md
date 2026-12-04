# Atascos de la cola (generado por herramientas/atascos.py; no editar a mano)
Actualizado: 2026-12-04 14:34 UTC · 19 piezas paradas.
Regla (DIRECTIVA §7 bis): cada rol empieza su pasada por SUS filas de aquí, de arriba abajo.

Por rol: Calidad 3, Creador 3, Supervisor 13

| Urgencia | Pieza | Sale | Tipo | Rol | Motivo | Arreglo |
|---|---|---|---|---|---|---|
| URGENTE (hora pasada) | rec552_golpe6_factura_agua_cisterna | 2026-12-04T13:30:00+01:00 | sin_nota | Calidad | renderizada hace 22.4 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| URGENTE (hora pasada) | 566_jambo_devolucion_compras_online | 2026-12-04T14:20:00+01:00 | rechazada | Creador | Bloqueo H5 / voz con errores: control_audio.json (whisper vs guion) no aprueba: en el gancho la voz dice 'me cobran la chaqueta del bebedo' en vez de 'del pedido' (confirmado visualmente en el subtítulo del fotograma t=0.3s: 'FELIPE ME COBRAN'); es una palabra | CREADOR: regenerar solo esas dos frases de voz (gancho de Rosa 'Felipe, me cobran la chaqueta del pedido' y el golpe de Sindy 'Esa prenda apesta a perfume barato') con el motor voz_disenada, y volver a montar/renderizar el episodio con herramientas/montar_epis |
| sale en < 24 h | rec557_gancho0_bote_cumpleanos_concha | 2026-12-05T09:30:00+01:00 | sin_nota | Calidad | renderizada hace 20.4 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 24 h | rec557_remate7_bote_cumpleanos_concha | 2026-12-05T11:30:00+01:00 | sin_nota | Calidad | renderizada hace 19.9 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 24 h | 560_jambo_paquete_firmado_portal | 2026-12-05T12:40:00+01:00 | sin_render | Supervisor | pendiente de render del ciclo | si pasa de 1 h, lanzar ciclo.yml |
| sale en < 24 h | 561_jambo_ropa_tenida_lavadora | 2026-12-05T14:30:00+01:00 | sin_render | Supervisor | pendiente de render del ciclo | si pasa de 1 h, lanzar ciclo.yml |
| sale en < 24 h | rec564_golpe3_taladro_vecino_ruido_portal | 2026-12-05T15:30:00+01:00 | rechazada | Creador | Golpe sacado de contexto: el recorte arranca con Felipe diciendo «¡Con todo el respeto: no!» sin que se vea ni se lea qué le piden o qué está pasando (el taladro prestado, quién lo pide); el remate «la broca entra en el tabique como mantequilla» tampoco se ent | Dos arreglos independientes: (1) CREADOR ajusta el recorte.json a un tramo que incluya la pregunta/orden previa de Rosa o Sindy que provoca el «no» de Felipe (mover lo=2 o incluir la réplica anterior), y re-renderiza el mp4 con recortes.py para que el golpe se |
| sale en < 72 h | 562_jambo_termostato_grados_congelados | 2026-12-05T16:30:00+01:00 | sin_render | Supervisor | pendiente de render del ciclo | si pasa de 1 h, lanzar ciclo.yml |
| sale en < 72 h | rec564_pregunta7_taladro_vecino_ruido_portal | 2026-12-05T18:05:00+01:00 | rechazada | Creador | El recorte abre con el texto-gancho de la pregunta de Sindy desde el fotograma 0, pero el audio tarda ~10 s en llegar a esa réplica: primero suenan el remate y el cierre de Neo sobre un caso distinto y ya resuelto del episodio ("ese taladro de la pared lo pres | ver calidad.json |
| sale en < 72 h | 563_jambo_sms_paquete_falso_euro | 2026-12-05T19:40:00+01:00 | sin_render | Supervisor | pendiente de render del ciclo | si pasa de 1 h, lanzar ciclo.yml |
| sale en < 72 h | 546_jambo_devolucion_paquete_ropa | 2026-12-05T21:30:00+01:00 | sin_render | Supervisor | pendiente de render del ciclo | si pasa de 1 h, lanzar ciclo.yml |
| sale en < 72 h | 559_jambo_wifi_vecino | 2026-12-06T12:40:00+01:00 | sin_render | Supervisor | pendiente de render del ciclo | si pasa de 1 h, lanzar ciclo.yml |
| sale en < 72 h | 711_patinete_al_dia_demo | 2026-12-06T13:40:00+01:00 | sin_render | Supervisor | episodio sin vídeo todavía (sin render) | lo renderiza render_piezas.yml (lo lanza el Controlador) |
| sale en < 72 h | 554_jambo_grupo_whatsapp_vecinos | 2026-12-06T14:30:00+01:00 | sin_render | Supervisor | pendiente de render del ciclo | si pasa de 1 h, lanzar ciclo.yml |
| sale en < 72 h | 568_jambo_menu_cena_suplementos | 2026-12-06T16:30:00+01:00 | sin_render | Supervisor | pendiente de render del ciclo | si pasa de 1 h, lanzar ciclo.yml |
| sale en < 72 h | 569_jambo_baliza_v16_coche | 2026-12-06T19:40:00+01:00 | sin_render | Supervisor | pendiente de render del ciclo | si pasa de 1 h, lanzar ciclo.yml |
| sale en < 72 h | 713_gestion_integral_7d_domingo_facturas | 2026-12-07T13:40:00+01:00 | sin_render | Supervisor | episodio sin vídeo todavía (sin render) | lo renderiza render_piezas.yml (lo lanza el Controlador) |
| más adelante | 714_gestion_integral_7d_catalogo_pdf_ia | 2026-12-08T13:40:00+01:00 | sin_render | Supervisor | episodio sin vídeo todavía (sin render) | lo renderiza render_piezas.yml (lo lanza el Controlador) |
| más adelante | 715_factura7d_verifactu_retencion_a_ojo | 2026-12-09T13:40:00+01:00 | sin_render | Supervisor | episodio sin vídeo todavía (sin render) | lo renderiza render_piezas.yml (lo lanza el Controlador) |
