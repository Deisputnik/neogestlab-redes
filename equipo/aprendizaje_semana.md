# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 22/12/2026 13:09 UTC · 240 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (30 piezas, estadisticas.json de 2026-12-21T19:49:30+00:00) · youtube: ok Data API (169 vídeos) · youtube_analytics: ok (159 vídeos con retención) · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"Error validating access token: The session has been invalidated because the user changed their passw · tiktok: ok Zernio (164 de 171 posts unidos a piezas)

## Instagram · N=30 · media 2.4 vistas/h · 27.1 % visto de media
Ganadores (rasgo → vistas/h):
- escenario = bar: N=2, 4.19 vistas/h (1.74× la media), 31.4 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- franja_duracion = <45s: N=10, 3.87 vistas/h (1.61× la media), 39.8 % visto, 0.0 comentarios de media · N aceptable
- coletilla = False: N=4, 3.68 vistas/h (1.53× la media), 32.5 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=3, 0.31 vistas/h (0.13× la media), 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = conchaqueton: N=3, 1.03 vistas/h (0.43× la media), 18.4 % visto, 0.0 comentarios de media · N pequeño (<8)
- franja_hora = noche(18-23): N=9, 1.5 vistas/h (0.62× la media), 20.5 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «LOS ZAPATOS DE MICHAEL JACKSON LLEVABAN » 6.97/h · «CUANDO TU CUÑADO SE SABE TODAS LAS MULTA» 6.7/h
Peores piezas: «CUANDO TE ATIENDEN EN TRES MINUTOS Y NAD» 0.17/h · «CUANDO COMPARTES EL DÉCIMO SIN PAPELES» 0.21/h

## Youtube · N=169 · media 2.54 vistas/h · 36.1 % visto de media
Ganadores (rasgo → vistas/h):
- franja_duracion = <45s: N=5, 15.68 vistas/h (6.17× la media), 59.9 % visto, 0.0 comentarios de media · N pequeño (<8)
- escenario = pasillo3d: N=3, 10.92 vistas/h (4.3× la media), 25.1 % visto, 0.0 comentarios de media · N pequeño (<8)
- capitulo = 20: N=2, 8.81 vistas/h (3.46× la media), 49.1 % visto, 1.0 comentarios de media · muy poco fiable (N<3)
Perdedores:
- tipo = promo_o_otro: N=28, 0.08 vistas/h (0.03× la media), 30.7 % visto, 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.13 vistas/h (0.05× la media), 47.3 % visto, 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.22 vistas/h (0.09× la media), 44.1 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «LOS ZAPATOS DE MICHAEL JACKSON LLEVABAN » 39.04/h · «CUANDO LA LUZ CUESTA TANTO QUE TE COBRAN» 18.2/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=164 · media 0.25 vistas/h · 5.9 % visto de media
Ganadores (rasgo → vistas/h):
- franja_duracion = <45s: N=2, 1.92 vistas/h (7.63× la media), 11.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- franja_hora = madrugada(0-7): N=2, 1.2 vistas/h (4.76× la media), 3.2 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- coletilla = False: N=8, 0.74 vistas/h (2.93× la media), 15.9 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = terraza: N=2, 0.01 vistas/h (0.03× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = salon: N=8, 0.09 vistas/h (0.34× la media), 0.1 % visto, 0.0 comentarios de media · N aceptable
- nombre_completo_dicho = felipe: N=22, 0.09 vistas/h (0.37× la media), 8.4 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 5.81/h · «Cuando el ticket aparece en el pantalón.» 3.26/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (sin LLM (HTTP 503: {
  "error": {
    "code": 503,
    "message": "This model is currently experiencing high ): solo estadística)
Por qué (solo estadística, sin hipótesis de causa): lo anterior es asociación, no causa.
1. En instagram, más «franja_duracion = <45s»: 3.87 vistas/hora, 1.61× la media de la red (N aceptable, N=10).
2. En youtube, menos «tipo = promo_o_otro»: 0.08 vistas/hora, 0.03× la media (N aceptable, N=28).
3. En tiktok, menos «escenario = salon»: 0.09 vistas/hora, 0.34× la media (N aceptable, N=8).
4. En instagram, la mejor pieza es «LOS ZAPATOS DE MICHAEL JACKSON LLEVABAN UN CLAVO» (6.97 vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.
5. En youtube, la mejor pieza es «LOS ZAPATOS DE MICHAEL JACKSON LLEVABAN UN CLAVO» (39.04 vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.
