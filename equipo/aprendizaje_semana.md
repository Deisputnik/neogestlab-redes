# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 04/12/2026 07:08 UTC · 108 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (29 piezas, estadisticas.json de 2026-12-04T01:29:50+00:00) · youtube: ok Data API (69 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube.upload); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (69 de 74 posts unidos a piezas)

## Instagram · N=29 · media 1.93 vistas/h · 27.5 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = familia: N=3, 4.31 vistas/h (2.24× la media), 55.7 % visto, 0.0 comentarios de media · N pequeño (<8)
- ambito = casa: N=4, 3.7 vistas/h (1.92× la media), 23.5 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = felipe: N=3, 3.6 vistas/h (1.87× la media), 21.7 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- escenario = salon: N=2, 0.1 vistas/h (0.05× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- tipo = promo_o_otro: N=6, 0.12 vistas/h (0.06× la media), 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = afirmacion_imposible: N=3, 0.63 vistas/h (0.33× la media), 12.2 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO ORGANIZAN UN BOTE PARA UN REGALO» 6.53/h · «CUANDO SOLO HAY SALSAS EN LA NEVERA» 5.96/h
Peores piezas: «Factura enviada... ¿y el cobro?» 0.05/h · «¿Y si tu teléfono no dejara nunca a nadi» 0.05/h

## Youtube · N=69 · media 4.5 vistas/h
Ganadores (rasgo → vistas/h):
- escenario = cocina2: N=3, 29.33 vistas/h (6.52× la media), 0.67 comentarios de media · N pequeño (<8)
- ambito = casa: N=4, 24.63 vistas/h (5.48× la media), 0.5 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = felipe: N=3, 24.28 vistas/h (5.4× la media), 0.67 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=17, 0.1 vistas/h (0.02× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.31 vistas/h (0.07× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.67 vistas/h (0.15× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «Así empieza: cuando el cuñado ayuda con » 81.7/h · «CUANDO SOLO HAY SALSAS EN LA NEVERA» 49.59/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=69 · media 0.53 vistas/h · 3.8 % visto de media
Ganadores (rasgo → vistas/h):
- escenario = cocina2: N=3, 1.73 vistas/h (3.24× la media), 16.3 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = sindy: N=3, 1.66 vistas/h (3.11× la media), 8.7 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = felipe: N=3, 1.64 vistas/h (3.06× la media), 9.4 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- protagonista = felipe: N=3, 0.14 vistas/h (0.27× la media), 3.0 % visto, 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=8, 0.28 vistas/h (0.52× la media), 0.1 % visto, 0.0 comentarios de media · N aceptable
- nombre_completo_dicho = conchaqueton: N=2, 0.31 vistas/h (0.57× la media), 9.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Mejores piezas: «Así empieza: cuando el cuñado ayuda con » 4.22/h · «CUANDO ORGANIZAN UN BOTE PARA UN REGALO» 3.4/h
Peores piezas: «La respuesta de Neo: «Quien busca señal » 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (sin LLM (HTTP 429: {
  "error": {
    "code": 429,
    "message": "You exceeded your current quota, please ch): solo estadística)
Por qué (solo estadística, sin hipótesis de causa): lo anterior es asociación, no causa.
1. En youtube, menos «tipo = promo_o_otro»: 0.1 vistas/hora, 0.02× la media (N aceptable, N=17).
2. En tiktok, menos «escenario = salon»: 0.28 vistas/hora, 0.52× la media (N aceptable, N=8).
3. En instagram, la mejor pieza es «CUANDO ORGANIZAN UN BOTE PARA UN REGALO» (6.53 vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.
4. En youtube, la mejor pieza es «Así empieza: cuando el cuñado ayuda con los debere» (81.7 vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.
5. En tiktok, la mejor pieza es «Así empieza: cuando el cuñado ayuda con los debere» (4.22 vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.
