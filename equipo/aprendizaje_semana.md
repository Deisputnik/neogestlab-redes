# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 05/12/2026 15:57 UTC · 122 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (29 piezas, estadisticas.json de 2026-12-05T12:10:19+00:00) · youtube: ok Data API (80 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.upload); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (78 de 84 posts unidos a piezas)

## Instagram · N=27 · media 2.96 vistas/h · 28.0 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = barrio: N=2, 11.34 vistas/h (3.83× la media), 30.9 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- nombre_completo_dicho = felipe: N=4, 6.64 vistas/h (2.24× la media), 22.8 % visto, 0.0 comentarios de media · N pequeño (<8)
- protagonista = sindy: N=6, 5.58 vistas/h (1.89× la media), 37.2 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=2, 0.67 vistas/h (0.23× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- franja_duracion = >60s: N=2, 0.99 vistas/h (0.34× la media), 17.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- protagonista = rosa: N=4, 1.59 vistas/h (0.54× la media), 21.0 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO PONE ENTREGADO Y TÚ NO TIENES NAD» 17.96/h · «Así empieza: cuando el cuñado arregla la» 5.44/h
Peores piezas: «CUANDO EL CUÑADO ARREGLA LA CISTERNA» 0.28/h · «El catálogo nuevo llegó en PDF. Otra vez» 0.53/h

## Youtube · N=77 · media 4.53 vistas/h
Ganadores (rasgo → vistas/h):
- nombre_completo_dicho = felipe: N=5, 25.33 vistas/h (5.59× la media), 0.4 comentarios de media · N pequeño (<8)
- ambito = dinero_de_casa: N=5, 20.93 vistas/h (4.62× la media), 0.0 comentarios de media · N pequeño (<8)
- ambito = barrio: N=3, 18.93 vistas/h (4.18× la media), 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=19, 0.24 vistas/h (0.05× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.28 vistas/h (0.06× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.58 vistas/h (0.13× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO PONE ENTREGADO Y TÚ NO TIENES NAD» 54.66/h · «Así empieza: cuando solo hay salsas en l» 38.74/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=78 · media 0.29 vistas/h · 3.9 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = casa: N=4, 0.81 vistas/h (2.79× la media), 11.8 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = Rosa Melano: N=2, 0.78 vistas/h (2.7× la media), 1.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = cocina2: N=3, 0.76 vistas/h (2.61× la media), 16.3 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- ambito = dinero_de_casa: N=5, 0.06 vistas/h (0.21× la media), 3.6 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = conchaqueton: N=3, 0.09 vistas/h (0.31× la media), 6.1 % visto, 0.0 comentarios de media · N pequeño (<8)
- protagonista = felipe: N=3, 0.1 vistas/h (0.35× la media), 3.0 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «Así empieza: cuando el cuñado ayuda con » 1.26/h · «CUANDO ORGANIZAN UN BOTE PARA UN REGALO» 1.21/h
Peores piezas: «El golpe: «¡Te voy a freír esas dichosas» 0.0/h · «La respuesta de Neo: «Hacer deberes ajen» 0.0/h

## Por qué y recomendaciones para el Guionista (texto de Gemini descartado: cifras que no están en los datos (100); solo estadística)
Por qué (solo estadística, sin hipótesis de causa): lo anterior es asociación, no causa.
1. En youtube, menos «tipo = promo_o_otro»: 0.24 vistas/hora, 0.05× la media (N aceptable, N=19).
2. En instagram, la mejor pieza es «CUANDO PONE ENTREGADO Y TÚ NO TIENES NADA» (17.96 vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.
3. En youtube, la mejor pieza es «CUANDO PONE ENTREGADO Y TÚ NO TIENES NADA» (54.66 vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.
4. En tiktok, la mejor pieza es «Así empieza: cuando el cuñado ayuda con los debere» (1.26 vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.
5. En instagram, más «nombre_completo_dicho = felipe»: 6.64 vistas/hora, 2.24× la media de la red (N pequeño (<8), N=4).
