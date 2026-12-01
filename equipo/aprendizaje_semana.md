# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 01/12/2026 12:10 UTC · 93 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (29 piezas, estadisticas.json de 2026-12-01T06:08:06+00:00) · youtube: ok Data API (56 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (54 de 59 posts unidos a piezas)

## Instagram · N=29 · media 1.35 vistas/h · 21.7 % visto de media
Ganadores (rasgo → vistas/h):
- gancho_tipo = conflicto_en_marcha: N=3, 7.82 vistas/h (5.82× la media), 26.4 % visto, 0.0 comentarios de media · N pequeño (<8)
- escenario = salon2: N=3, 7.82 vistas/h (5.82× la media), 26.4 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = Rosa Melano: N=2, 4.56 vistas/h (3.39× la media), 0.0 comentarios de media · muy poco fiable (N<3)
Perdedores:
- gancho_tipo = pregunta_abierta: N=2, 0.14 vistas/h (0.1× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- tipo = promo_o_otro: N=11, 0.16 vistas/h (0.12× la media), 0.0 comentarios de media · N aceptable
- escenario = salon: N=11, 0.31 vistas/h (0.23× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO TE CAMBIAN LA CLAVE DEL WIFI» 9.32/h · «CUANDO PONEN LA CALEFACCIÓN A ESCONDIDAS» 7.17/h
Peores piezas: «Concha le debe tres meses a Rosa y siemp» 0.03/h · «Mamá: «¿ya me tomé la pastilla?»» 0.04/h

## Youtube · N=56 · media 1.02 vistas/h
Ganadores (rasgo → vistas/h):
- nombre_completo_dicho = Rosa Melano: N=2, 4.4 vistas/h (4.34× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = portal: N=2, 2.99 vistas/h (2.95× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- gancho_tipo = conflicto_en_marcha: N=3, 2.77 vistas/h (2.73× la media), 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=17, 0.13 vistas/h (0.12× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.39 vistas/h (0.39× la media), 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = pregunta_abierta: N=2, 0.63 vistas/h (0.62× la media), 0.0 comentarios de media · muy poco fiable (N<3)
Mejores piezas: «Rosa quiere descontarle a Felipe tres ca» 5.23/h · «CUANDO EL DISFRAZ ES PARA MAÑANA» 4.92/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=54 · media 0.51 vistas/h · 3.2 % visto de media
Ganadores (rasgo → vistas/h):
- escenario = portal: N=2, 2.75 vistas/h (5.4× la media), 8.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- nombre_completo_dicho = Rosa Melano: N=2, 1.95 vistas/h (3.82× la media), 1.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- gancho_tipo = afirmacion_imposible: N=3, 1.43 vistas/h (2.81× la media), 4.6 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- protagonista = felipe: N=2, 0.17 vistas/h (0.34× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- franja_hora = noche(18-23): N=24, 0.39 vistas/h (0.77× la media), 4.8 % visto, 0.0 comentarios de media · N aceptable
- escenario = salon: N=8, 0.43 vistas/h (0.84× la media), 0.1 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «¿Otra llamada solo para preguntar el hor» 2.93/h · «CUANDO LA BODA ES EN OTRA PROVINCIA» 2.9/h
Peores piezas: «¿Se te olvidan las pastillas?» 0.0/h · «¿Tu programa de facturas cumple Verifact» 0.0/h

## Por qué y recomendaciones para el Guionista (sin LLM (The read operation timed out): solo estadística)
Por qué (solo estadística, sin hipótesis de causa): lo anterior es asociación, no causa.
1. En instagram, menos «tipo = promo_o_otro»: 0.16 vistas/hora, 0.12× la media (N aceptable, N=11).
2. En youtube, menos «tipo = promo_o_otro»: 0.13 vistas/hora, 0.12× la media (N aceptable, N=17).
3. En tiktok, menos «franja_hora = noche(18-23)»: 0.39 vistas/hora, 0.77× la media (N aceptable, N=24).
4. En instagram, la mejor pieza es «CUANDO TE CAMBIAN LA CLAVE DEL WIFI» (9.32 vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.
5. En youtube, la mejor pieza es «Rosa quiere descontarle a Felipe tres cajas de cer» (5.23 vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.
