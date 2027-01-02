# Atascos de la cola (generado por herramientas/atascos.py; no editar a mano)
Actualizado: 2027-01-02 09:11 UTC · 3 piezas paradas.
Regla (DIRECTIVA §7 bis): cada rol empieza su pasada por SUS filas de aquí, de arriba abajo.

Por rol: Calidad 1, Creador 1, Supervisor 1

| Urgencia | Pieza | Sale | Tipo | Rol | Motivo | Arreglo |
|---|---|---|---|---|---|---|
| URGENTE (hora pasada) | rec634_rn_sabias_que_velcro_de_perro | 2027-01-01T17:40:00+01:00 | aprobada_vencida | Supervisor | aprobada y con la hora pasada sin publicar | mirar registro.log (token, cuota) y lanzar ciclo.yml; si no hay hueco, mover «cuando» |
| sale en < 72 h | 828_gestion_integral_7d_agentes_proponen | 2027-01-05T13:40:00+01:00 | sin_nota | Calidad | renderizada hace 0.0 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| más adelante | 716_jambo_cumple_nada_bucle | 2027-01-05T21:30:00+01:00 | rechazada | Creador | BUCLE (5): el último plano NO empalma con el primero. En t=0.3-1.0s el Jambo tiene postura neutra/expectante con la mano abierta hacia el espectador gesticulando la pregunta inicial. En t=32.4-33.35s (cierre) el Jambo tiene una pose claramente distinta: mano t | CREADOR/MONTAJE: volver a renderizar el último fotograma (o recortar/ajustar el clip final) para que la pose, expresión y encuadre del Jambo en el cierre coincidan con el fotograma de arranque (mano en el mismo gesto de saludo/pregunta, sin gota de sudor ni ma |
