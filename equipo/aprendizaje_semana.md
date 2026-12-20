# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 20/12/2026 08:53 UTC · 224 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (30 piezas, estadisticas.json de 2026-12-20T04:55:27+00:00) · youtube: ok Data API (161 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (156 de 163 posts unidos a piezas)

## Instagram · N=30 · media 2.83 vistas/h · 22.2 % visto de media
Ganadores (rasgo → vistas/h):
- franja_duracion = <45s: N=3, 6.19 vistas/h (2.19× la media), 41.9 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = felipe: N=4, 5.65 vistas/h (2.0× la media), 26.0 % visto, 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = afirmacion_imposible: N=4, 5.55 vistas/h (1.96× la media), 19.2 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=4, 0.32 vistas/h (0.11× la media), 0.0 comentarios de media · N pequeño (<8)
- protagonista = conchaqueton: N=3, 1.7 vistas/h (0.6× la media), 20.3 % visto, 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = amenaza_con_plazo: N=3, 1.9 vistas/h (0.67× la media), 24.1 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO JUGÁIS UN DÉCIMO A MEDIAS SIN PAP» 8.98/h · «CUANDO TE REBAJAN ALGO QUE AYER COSTABA » 7.33/h
Peores piezas: «Hablas. Tu secretario organiza el día.» 0.17/h · «¿Cuántos días le quedan al seguro de tu » 0.29/h

## Youtube · N=161 · media 2.91 vistas/h
Ganadores (rasgo → vistas/h):
- franja_duracion = <45s: N=2, 24.45 vistas/h (8.4× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- capitulo = 20: N=2, 24.29 vistas/h (8.34× la media), 1.0 comentarios de media · muy poco fiable (N<3)
- escenario = pasillo3d: N=2, 14.85 vistas/h (5.1× la media), 0.0 comentarios de media · muy poco fiable (N<3)
Perdedores:
- tipo = promo_o_otro: N=28, 0.11 vistas/h (0.04× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.14 vistas/h (0.05× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.24 vistas/h (0.08× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO JUGÁIS UN DÉCIMO A MEDIAS SIN PAP» 45.76/h · «CUANDO ALQUILAS EL SOFÁ POR HORAS» 30.74/h
Peores piezas: «EL TEFLÓN NACIÓ EN UN BOTE DE GAS VACÍO» 0.0/h · «POV: preguntan el precio de un tinte a l» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=156 · media 0.22 vistas/h · 5.8 % visto de media
Ganadores (rasgo → vistas/h):
- coletilla = False: N=8, 0.85 vistas/h (3.82× la media), 15.9 % visto, 0.0 comentarios de media · N aceptable
- gancho_tipo = afirmacion_imposible: N=16, 0.63 vistas/h (2.84× la media), 5.5 % visto, 0.0 comentarios de media · N aceptable
- escenario = cocina3d: N=13, 0.61 vistas/h (2.76× la media), 12.5 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = terraza: N=2, 0.01 vistas/h (0.03× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- protagonista = felipe: N=9, 0.05 vistas/h (0.24× la media), 1.2 % visto, 0.0 comentarios de media · N aceptable
- protagonista = conchaqueton: N=4, 0.07 vistas/h (0.29× la media), 1.6 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 6.68/h · «EL TEFLÓN NACIÓ EN UN BOTE DE GAS VACÍO» 2.89/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (sin LLM (HTTP 503: {
  "error": {
    "code": 503,
    "message": "This model is currently experiencing high ): solo estadística)
Por qué (solo estadística, sin hipótesis de causa): lo anterior es asociación, no causa.
1. En youtube, menos «tipo = promo_o_otro»: 0.11 vistas/hora, 0.04× la media (N aceptable, N=28).
2. En tiktok, más «coletilla = False»: 0.85 vistas/hora, 3.82× la media de la red (N aceptable, N=8).
3. En tiktok, más «gancho_tipo = afirmacion_imposible»: 0.63 vistas/hora, 2.84× la media de la red (N aceptable, N=16).
4. En tiktok, menos «protagonista = felipe»: 0.05 vistas/hora, 0.24× la media (N aceptable, N=9).
5. En instagram, la mejor pieza es «CUANDO JUGÁIS UN DÉCIMO A MEDIAS SIN PAPELES» (8.98 vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.
