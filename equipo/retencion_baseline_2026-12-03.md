# Línea base de retención y viralidad · 3-4/12/2026
Dato, no regla. Fuentes: Buzzfy (`ig_reel_checkup`, `ig_post_stats`, `ig_account_stats`), Zernio (TikTok), `equipo/aprendizaje_semana.md`, `equipo/control/ESTADO.md` y el propio vídeo del episodio 539 (fotogramas). Con N pequeño, orientativo. Para repetir la medición, usar las mismas herramientas y comparar con esta tabla.

## Qué dicen los números
| Medida | Valor | Lectura |
|---|---|---|
| Instagram, 20 reels (29/11-3/12): vistas normales | 133 por reel | Alcance plano, sin picos (máximo 247) |
| Salto en los 3 primeros segundos | mediana 34 % (típico del sector 57 %, breakouts 38 %) | La apertura en frío funciona |
| Tiempo medio visto | mediana 6,75 s en episodios de 45-70 s (≈12 %) | El abandono llega justo después de la apertura |
| TikTok (cortes de 15-25 s) | ≈ 6 s de media también (completado 0-19 %) | Mismo muro de ~6 s con vídeo corto: no es cuestión de duración |
| Compartidos / guardados / comentarios (7 días) | 1 / 1 / 0 | Nadie reenvía; «Contesta con una palabra» no mueve nada |
| Alcance a no seguidores | 98 % de 2.288 cuentas | Llegamos a desconocidos y no los convertimos: 11 visitas al perfil, 0 toques en el enlace |
| Recortes «Así empieza: …» (5) | salto 33-57 % (media 46 %), 32-66 vistas (0,24-0,5× lo normal) | Los peores reels de la semana tras las promos |
| Recortes «El golpe: …» (3) | 131-137 vistas (≈1,0×), salto 30-41 % | Rinden como un capítulo |
| Promo de asistente telefónico | salto 76 %, 3,4 s vistos, 36 vistas; promos en general 0,06× la media en Instagram y 0,04× en YouTube | Peor formato con diferencia |
| Mejores piezas | «Cuando abres un tupper…», «La respuesta de Neo: señal gratis», «clave del wifi» | Casa/familia y remate de Neo; salón y promos pierden |

## Causa localizada del muro de ~6 s (4/12/2026)
En el episodio 539 (clave del wifi) los fotogramas muestran: 0-3,4 s el lío con el título; **3,5-6 s un plano mudo y estático de la casa por fuera**; a partir de ~6,5 s vuelve el diálogo. Era `scenes.insert(1, bookend())` en `herramientas/estudio/gen_episodios.py`: el tiempo medio visto de todos los episodios coincide con el final de ese plano.

## Cambios aplicados (rama `viralidad-2026-12-04`)
1. `gen_episodios.py`: la casa por fuera (con el título del capítulo) pasa de justo tras el gancho a **después del primer golpe**; si la escena 2 ya cambia de estancia, esa transición hace de cabecera. Calidad (`calidad_api.py`), `estandar_calidad.md` y la biblia aceptan las dos posiciones para no rechazar lo ya renderizado.
2. `montar_episodio.py`: nueva línea 4 del pie de Instagram, «Siguiente: … Sigue @neogestlab para no perdértelo» (Playbook: «seguir» 1,12× frente a «comenta» 1,00×). La línea 3 de pregunta se mantiene porque `estandar_calidad.md` B6 la exige; B6 y la biblia admiten la línea nueva.
3. `equipo/control/recortes.json`: `tope_dia` 5→2, `por_episodio_max` 3→1, `redes_max_dia` YouTube 1 / Facebook 1 / TikTok 2 (los recortes terminan el 7/12; valores antiguos en `_cambio_2026_12_04`).

## Para medir (a partir de los episodios renderizados desde hoy)
Comparar tiempo medio visto y salto de los episodios con casa tras el primer golpe frente a la línea base (6,75 s). Si no sube por encima de ~9 s, la siguiente hipótesis es la voz o el ritmo de los primeros golpes.

## Pendiente de decisión del dueño
- Versión corta (≤25 s, la de TikTok) también en Instagram: retiene 27 % frente a 12 %.
- Hueco de promo de las 13:40 (0,04-0,06× la media): darlo a un episodio una semana (`equipo/plan.json`).
- Encaje del cierre de Gestión Integral 7D con reels de casa y familia.

## Cuello de botella (ESTADO.md, 3/12 22:09 UTC)
Semáforo rojo, 0 aprobadas en reserva, 7 episodios esperando voz y 3 sin renderizar. Cuota de voz de Gemini: hoy 0 episodios, mañana 6 (las voces diseñadas solo las sirve la clave 1). Calidad rechazó con 78-88 puntos 5 piezas el 3/12, 3 de ellas recortes.

## Modo «sin voces» (orden del dueño, 4/12/2026)
«Publica cortes cuando estemos sin voces»: `recortes.json` → `sin_voces` sube los topes a 5 al día, 3 por episodio y YouTube 2 / Facebook 2 / TikTok 4 solo mientras el semáforo de `estado.json` sea ROJO o la reserva aprobada sea 0; con capítulos disponibles vuelven los topes bajos (2 / 1 / 1-1-2). Lo aplica `cargar_config` en `herramientas/recortes.py` (función `sin_voces`), con pruebas en `test_recortes.py`.
