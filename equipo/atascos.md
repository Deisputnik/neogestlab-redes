# Atascos de la cola (generado por herramientas/atascos.py; no editar a mano)
Actualizado: 2026-11-29 19:10 UTC · 6 piezas paradas.
Regla (DIRECTIVA §7 bis): cada rol empieza su pasada por SUS filas de aquí, de arriba abajo.

Por rol: Calidad 2, Creador 2, Supervisor 2

| Urgencia | Pieza | Sale | Tipo | Rol | Motivo | Arreglo |
|---|---|---|---|---|---|---|
| sale en < 24 h | 539_jambo_clave_wifi | 2026-11-30T12:40:00+01:00 | rechazada | Creador | El asset renderizado no corresponde al episodio: en vez de la escena de El Jambo (salón, Rosa/Felipe/Sindy/Jambo/Neo discutiendo por el wifi), el vídeo entero (33 s) muestra una pantalla fija tipo 'cámara de vigilancia / EVIDENCIA' (silueta de persona, timecod | CREADOR: el render_episodios.yml ha generado o enlazado un asset incorrecto (parece un recurso de otra pieza, tipo placeholder de 'evidencia/cámara de vigilancia', no el episodio 539_jambo_clave_wifi). Hay que volver a lanzar el render del episodio verificando |
| sale en < 24 h | 540_jambo_suscripcion_gimnasio | 2026-11-30T14:30:00+01:00 | rechazada | Creador | El vídeo entregado NO es el episodio «540_jambo_suscripcion_gimnasio»: en los 7 fotogramas inspeccionados (t=0.3 a 32.75s) solo se ve una plantilla de «cámara de vigilancia / EVIDENCIA» con una silueta humana oscura y contador REC, sin ningún personaje del Jam | CREADOR/CONTROLADOR: esto no es un problema de texto del post, es un fallo de render/montaje — el asset.mp4 (540_jambo_suscripcion_gimnasio.mp4) no contiene el episodio del Jambo sino un clip de plantilla de «vigilancia/evidencia» ajeno al guion. Hay que revis |
| sale en < 24 h | 541_jambo_termostato_invierno | 2026-11-30T16:30:00+01:00 | sin_nota | Calidad | renderizada hace 0.0 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 24 h | 542_jambo_derrama_humedad | 2026-11-30T19:40:00+01:00 | sin_nota | Calidad | renderizada hace 0.0 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 72 h | 543_jambo_suscripciones_fantasma | 2026-11-30T21:30:00+01:00 | sin_render | Supervisor | pendiente de render del ciclo | si pasa de 1 h, lanzar ciclo.yml |
| sale en < 72 h | 709_patinete_al_dia_tutorial | 2026-12-01T13:40:00+01:00 | sin_render | Supervisor | esperando al ciclo (descarga del vídeo externo) | si pasa de 1 h, lanzar ciclo.yml |
