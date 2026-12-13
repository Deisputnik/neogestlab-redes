# Atascos de la cola (generado por herramientas/atascos.py; no editar a mano)
Actualizado: 2026-12-13 22:17 UTC · 8 piezas paradas.
Regla (DIRECTIVA §7 bis): cada rol empieza su pasada por SUS filas de aquí, de arriba abajo.

Por rol: Calidad 4, Creador 1, Rescate de guion 1, Supervisor 2

| Urgencia | Pieza | Sale | Tipo | Rol | Motivo | Arreglo |
|---|---|---|---|---|---|---|
| sale en < 24 h | 625_sabias_que_primer_cajero_automatico | 2026-12-14T11:30:00+01:00 | sin_nota | Calidad | renderizada hace 0.1 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 24 h | rec604_ex0_decimo_lavadora_loteria | 2026-12-14T15:05:00+01:00 | rechazada | Creador | HILO: el golpe del giro (escena 4, 'tiene la firma del Pintas') no se entiende sin contexto porque el recorte salta de la escena 0 a la 4 y omite la escena 3 (el Pintas reclamando su euro): sin ella no hay ninguna razón previa para que la firma del Pintas en e | REHECHOS: usar la fórmula expres_directo pero añadiendo la escena 3 (el Pintas: "Yo puse un euro. Dame algo, por mis hijos.") entre el gancho y el golpe del giro, tal como ya señaló el propio Creador en _nota_creador, para que "tiene la firma del Pintas" tenga |
| sale en < 72 h | 630_sabias_que_primer_sms_navidad | 2026-12-15T11:30:00+01:00 | sin_nota | Calidad | renderizada hace 0.1 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 72 h | 624_jambo_basura_chat_comunidad | 2026-12-16T08:30:00+01:00 | rechazada | Rescate de guion | V8 R1 (gancho en segundo cero) sigue sin corregirse: la primera frase en voz es '¡Subieron una foto de nuestra basura al chat!', que anuncia un hecho ya ocurrido (un enfado/queja), no plantea una pregunta de dinero, culpa o plazo que solo se conteste en el rem | lo reescribe solo rescate_guion_api.yml (reloj); a mano: herramientas/rescate_guion.py cambios <id> cambios.json. GUIONISTA: reescribir y volver a grabar/renderizar SOLO la primera réplica (escena 'gancho', personaje Rosa) para que sea una frase de 4-7 palabras en mitad del lío, con dinero, culpa o plazo, que plantee una pregunta implícita que solo se responda en el remat |
| sale en < 72 h | 626_jambo_reventa_cita_previa | 2026-12-16T21:30:00+01:00 | sin_nota | Calidad | renderizada hace 0.0 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| sale en < 72 h | 627_jambo_chat_vecinos_multa_emojis | 2026-12-17T08:30:00+01:00 | sin_nota | Calidad | renderizada hace 0.0 h sin calidad.json vigente | la Calidad (API) corre cada hora desde reloj.yml; si pasa de 2 h, lanzar calidad_api.yml a mano |
| más adelante | 629_jambo_oferta_fibra_router_permanencia | 2026-12-17T21:30:00+01:00 | sin_render | Supervisor | esperando al ciclo (descarga del vídeo externo) | si pasa de 1 h, lanzar ciclo.yml |
| más adelante | 631_jambo_lavadora_visita_fantasma | 2026-12-18T08:30:00+01:00 | sin_render | Supervisor | pendiente de render del ciclo | si pasa de 1 h, lanzar ciclo.yml |
