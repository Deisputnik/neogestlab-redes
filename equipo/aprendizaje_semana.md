# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 09/12/2026 21:48 UTC · 155 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (28 piezas, estadisticas.json de 2026-12-09T19:11:56+00:00) · youtube: ok Data API (106 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.upload); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (106 de 112 posts unidos a piezas)

## Instagram · N=26 · media 4.32 vistas/h · 19.5 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = casa: N=3, 14.88 vistas/h (3.44× la media), 22.1 % visto, 0.0 comentarios de media · N pequeño (<8)
- franja_duracion = 45-60s: N=7, 8.11 vistas/h (1.88× la media), 25.4 % visto, 0.0 comentarios de media · N pequeño (<8)
- escenario = cocina3d: N=3, 7.91 vistas/h (1.83× la media), 24.1 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=3, 1.97 vistas/h (0.45× la media), 0.0 comentarios de media · N pequeño (<8)
- ambito = ocio_y_viajes: N=2, 2.12 vistas/h (0.49× la media), 16.8 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = terraza: N=2, 2.22 vistas/h (0.51× la media), 17.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Mejores piezas: «CUANDO TE ESCRIBE UN HIJO QUE NO TIENES» 23.71/h · «CUANDO TE COMES EL TUPPER DEL VECINO» 16.39/h
Peores piezas: «Un secretario que te escucha.» 0.95/h · «Domingo por la noche. Tú, haciendo factu» 1.46/h

## Youtube · N=104 · media 5.66 vistas/h
Ganadores (rasgo → vistas/h):
- ambito = casa: N=7, 30.75 vistas/h (5.44× la media), 1.14 comentarios de media · N pequeño (<8)
- escenario = cocina3d: N=4, 26.6 vistas/h (4.7× la media), 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = rosa: N=12, 26.07 vistas/h (4.61× la media), 0.33 comentarios de media · N aceptable
Perdedores:
- tipo = promo_o_otro: N=22, 0.15 vistas/h (0.03× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.22 vistas/h (0.04× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.41 vistas/h (0.07× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO COMPARTES PISO A LOS CUARENTA Y T» 120.32/h · «CUANDO TE COMES EL TUPPER DEL VECINO» 55.71/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=104 · media 0.53 vistas/h · 4.7 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = compras: N=4, 6.32 vistas/h (11.97× la media), 4.8 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = rosa: N=12, 3.05 vistas/h (5.78× la media), 10.8 % visto, 0.0 comentarios de media · N aceptable
- coletilla = False: N=8, 3.0 vistas/h (5.69× la media), 17.0 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = salon3d: N=4, 0.02 vistas/h (0.04× la media), 12.5 % visto, 0.0 comentarios de media · N pequeño (<8)
- escenario = bar: N=2, 0.02 vistas/h (0.04× la media), 16.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- nombre_completo_dicho = conchaqueton: N=4, 0.03 vistas/h (0.06× la media), 4.5 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 23.66/h · «CUANDO TE COMES EL TUPPER DEL VECINO» 8.38/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-3.7-flash con los números reales)
### POR QUÉ
* **Instagram (ámbito doméstico y duración media triunfan):** Es la hipótesis de que las tramas cotidianas centradas en «casa» (14.88 VPH, N=3) y los vídeos de «45-60s» (8.11 VPH, 25.4% visto, N=7) enganchan mejor porque el usuario busca situaciones identificables de consumo rápido; en cambio, el contenido comercial o «promo_o_otro» se desploma (1.97 VPH, N=3) al ser rechazado como publicidad intrusiva.
* **Instagram (el ocio fuera de casa no cala):** Hipótesis de que las situaciones en exteriores o salidas conectan menos con la audiencia en esta red, donde «ocio_y_viajes» cae a 2.12 VPH (N=2, muy poco fiable) y el escenario «terraza» se queda en 2.22 VPH (N=2, muy poco fiable).
* **YouTube (historias largas y desarrollo en el hogar):** Hipótesis de que el algoritmo y los espectadores premian tramas más elaboradas, funcionando mucho mejor los formatos de «>60s» (20.36 VPH, N=14) y el ámbito «casa» (30.75 VPH, N=7); por el contrario, los contenidos de tipo «promo_o_otro» fracasan estrepitosamente (0.15 VPH, N=22) al carecer de interés narrativo.
* **YouTube (el escenario importa):** Hipótesis de que la «cocina3d» (26.6 VPH, N=4) aporta una atmósfera costumbrista más atractiva frente al «salon», que se hunde a 0.41 VPH (N=11), probablemente por una puesta en escena más estática o menos cómica.
* **TikTok (conflictos cotidianos de compras y personajes clave):** Hipótesis de que el humor centrado en el consumo diario y situaciones reconocibles de barrio impulsa el ámbito «compras» (6.32 VPH, N=4) y las tramas donde se nombra a «rosa» (3.05 VPH, 10.8% visto, N=12), mientras que gags ubicados en «bar» (0.02 VPH, N=2, muy poco fiable) o «terraza» (0.03 VPH, N=2, muy poco fiable) no logran retener el scroll.
* **TikTok (cierres directos sin coletillas artificiales):** Hipótesis de que prescindir de fórmulas forzadas al final beneficia la retención, ya que no meter coletilla («coletilla: False») alcanza 3.0 VPH y un 17.0% visto (N=8), frente a personajes o recursos como «conchaqueton» que caen a 0.03 VPH (N=4).
---
### RECOMENDACIONES
1. **Escribir más tramas ambientadas en la «casa» y la «cocina3d»:** Concentra los guiones en conflictos caseros y domésticos (como tuppers, convivencia o líos familiares), ya que «casa» lidera con claridad en Instagram (14.88 VPH) y YouTube (30.75 VPH), y el escenario «cocina3d» rinde con fuerza en las tres plataformas (7.91 VPH en Instagram, 26.6 VPH en YouTube y 2.51 VPH en TikTok).
2. **Eliminar por completo los guiones de formato promocional directo («promo_o_otro»):** Deja de redactar piezas puramente publicitarias o corporativas; obtienen resultados pésimos tanto en YouTube (0.15 VPH) como en Instagram (1.97 VPH), alejándose por completo del tono de comedia que busca la audiencia.
3. **Potenciar historias de compras y consumo para TikTok con el personaje de «rosa»:** Escribe más guiones basados en paquetes erróneos, timos de internet o compras cotidianas, apoyándote en el personaje/mención de «rosa», aprovechando que el ámbito «compras» logra 6.32 VPH y «rosa» mantiene 3.05 VPH en esta plataforma (además de 26.07 VPH en YouTube).
4. **Ajustar la extensión del guion al formato: 45-60 segundos o más de 60 segundos según el canal:** Escribe guiones con ritmo ágil de «45-60s» cuando el destino prioritario sea Instagram (donde consiguen 8.11 VPH y 25.4% visto), y permite un mayor desarrollo narrativo de «>60s» si el foco es YouTube (donde alcanzan 20.36 VPH), evitando cortes excesivamente breves sin chiste desarrollado.
5. **Comenzar con ganchos de «afirmación imposible» o «pregunta abierta» y suprimir las coletillas fijas:** Arranca los textos con premisas inverosímiles (7.52 VPH en Instagram) o dudas directas al espectador (presentes en los vídeos top como el de compartir piso o el tupper), y termina los remates de forma orgánica sin meter coletillas recurrentes («coletilla: False» logra 3.0 VPH y 17.0% visto en TikTok).
