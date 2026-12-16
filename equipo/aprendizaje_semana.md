# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 16/12/2026 02:40 UTC · 200 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (30 piezas, estadisticas.json de 2026-12-16T01:35:33+00:00) · youtube: ok Data API (140 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.force-ssl); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (131 de 138 posts unidos a piezas)

## Instagram · N=29 · media 4.24 vistas/h · 24.1 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = compras: N=6, 7.55 vistas/h (1.78× la media), 19.0 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = sindy: N=5, 7.39 vistas/h (1.74× la media), 20.8 % visto, 0.0 comentarios de media · N pequeño (<8)
- protagonista = jambo: N=7, 7.12 vistas/h (1.68× la media), 18.3 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=3, 1.59 vistas/h (0.37× la media), 0.0 comentarios de media · N pequeño (<8)
- franja_duracion = <45s: N=3, 2.52 vistas/h (0.6× la media), 40.5 % visto, 0.0 comentarios de media · N pequeño (<8)
- ambito = casa: N=3, 2.72 vistas/h (0.64× la media), 24.7 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO INTENTAS DEVOLVER ROPA USADA EL D» 16.07/h · «CUANDO USAS ALGO PARA DEVOLVERLO EL DÍA » 11.75/h
Peores piezas: «El trimestre se te echa encima.» 0.79/h · «CUANDO EN TU BLOQUE PONEN UN PISO TURÍST» 1.63/h

## Youtube · N=139 · media 5.04 vistas/h
Ganadores (rasgo → vistas/h):
- protagonista = jambo: N=9, 29.05 vistas/h (5.76× la media), 0.0 comentarios de media · N aceptable
- ambito = compras: N=12, 21.6 vistas/h (4.29× la media), 0.0 comentarios de media · N aceptable
- nombre_completo_dicho = sindy: N=12, 17.16 vistas/h (3.41× la media), 0.0 comentarios de media · N aceptable
Perdedores:
- tipo = promo_o_otro: N=25, 0.11 vistas/h (0.02× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.16 vistas/h (0.03× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.29 vistas/h (0.06× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO INTENTAS DEVOLVER ROPA USADA EL D» 144.54/h · «EL PRIMER SMS DE LA HISTORIA DECÍA MERRY» 38.84/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=130 · media 0.37 vistas/h · 5.2 % visto de media
Ganadores (rasgo → vistas/h):
- protagonista = jambo: N=7, 1.99 vistas/h (5.42× la media), 5.6 % visto, 0.0 comentarios de media · N pequeño (<8)
- ambito = compras: N=10, 1.7 vistas/h (4.63× la media), 4.7 % visto, 0.0 comentarios de media · N aceptable
- escenario = bar: N=3, 1.43 vistas/h (3.89× la media), 18.1 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- escenario = terraza: N=2, 0.01 vistas/h (0.03× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- tipo = promo_o_otro: N=24, 0.1 vistas/h (0.29× la media), 2.0 % visto, 0.0 comentarios de media · N aceptable
- escenario = salon: N=8, 0.11 vistas/h (0.31× la media), 0.1 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 9.44/h · «EL PRIMER SMS DE LA HISTORIA DECÍA MERRY» 4.27/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (sin LLM (HTTP 429: {
  "error": {
    "code": 429,
    "message": "You exceeded your current quota, please ch): solo estadística)
Por qué (solo estadística, sin hipótesis de causa): lo anterior es asociación, no causa.
1. En youtube, más «protagonista = jambo»: 29.05 vistas/hora, 5.76× la media de la red (N aceptable, N=9).
2. En youtube, más «ambito = compras»: 21.6 vistas/hora, 4.29× la media de la red (N aceptable, N=12).
3. En youtube, menos «tipo = promo_o_otro»: 0.11 vistas/hora, 0.02× la media (N aceptable, N=25).
4. En tiktok, más «ambito = compras»: 1.7 vistas/hora, 4.63× la media de la red (N aceptable, N=10).
5. En tiktok, menos «tipo = promo_o_otro»: 0.1 vistas/hora, 0.29× la media (N aceptable, N=24).
