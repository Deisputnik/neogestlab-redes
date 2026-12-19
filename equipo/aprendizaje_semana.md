# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 19/12/2026 10:10 UTC · 220 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (30 piezas, estadisticas.json de 2026-12-19T08:00:00+00:00) · youtube: ok Data API (159 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (155 de 162 posts unidos a piezas)

## Instagram · N=29 · media 2.76 vistas/h · 20.5 % visto de media
Ganadores (rasgo → vistas/h):
- gancho_tipo = afirmacion_imposible: N=2, 9.56 vistas/h (3.46× la media), 21.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = casa: N=3, 5.44 vistas/h (1.97× la media), 20.0 % visto, 0.0 comentarios de media · N pequeño (<8)
- escenario = salon2: N=4, 4.77 vistas/h (1.73× la media), 17.6 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=4, 0.5 vistas/h (0.18× la media), 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = felipe: N=3, 1.43 vistas/h (0.52× la media), 21.3 % visto, 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = pregunta_abierta: N=5, 1.52 vistas/h (0.55× la media), 17.3 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO ALQUILAS EL SOFÁ POR HORAS» 10.71/h · «EL SMS DEL EMBARGO QUE VIENE DEL BANCO» 8.41/h
Peores piezas: «Hablas. Tu secretario organiza el día.» 0.23/h · «¿Cuántos días le quedan al seguro de tu » 0.36/h

## Youtube · N=158 · media 3.61 vistas/h
Ganadores (rasgo → vistas/h):
- escenario = pasillo3d: N=2, 31.17 vistas/h (8.63× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- protagonista = jambo: N=14, 14.82 vistas/h (4.11× la media), 0.0 comentarios de media · N aceptable
- protagonista = conchaqueton: N=4, 11.71 vistas/h (3.24× la media), 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=28, 0.09 vistas/h (0.02× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.14 vistas/h (0.04× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.25 vistas/h (0.07× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO ALQUILAS EL SOFÁ POR HORAS» 83.54/h · «CUANDO EL VECINO TE SECUESTRA EL PAQUETE» 57.93/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=154 · media 0.28 vistas/h · 5.5 % visto de media
Ganadores (rasgo → vistas/h):
- coletilla = False: N=8, 0.91 vistas/h (3.27× la media), 15.9 % visto, 0.0 comentarios de media · N aceptable
- gancho_tipo = afirmacion_imposible: N=16, 0.87 vistas/h (3.14× la media), 5.5 % visto, 0.0 comentarios de media · N aceptable
- nombre_completo_dicho = rosa: N=22, 0.81 vistas/h (2.94× la media), 11.3 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = terraza: N=2, 0.01 vistas/h (0.03× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- protagonista = felipe: N=9, 0.06 vistas/h (0.22× la media), 1.2 % visto, 0.0 comentarios de media · N aceptable
- protagonista = conchaqueton: N=4, 0.07 vistas/h (0.26× la media), 1.6 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 7.15/h · «EL SMS DEL EMBARGO QUE VIENE DEL BANCO» 5.41/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (sin LLM (HTTP 503: {
  "error": {
    "code": 503,
    "message": "This model is currently experiencing high ): solo estadística)
Por qué (solo estadística, sin hipótesis de causa): lo anterior es asociación, no causa.
1. En youtube, más «protagonista = jambo»: 14.82 vistas/hora, 4.11× la media de la red (N aceptable, N=14).
2. En youtube, menos «tipo = promo_o_otro»: 0.09 vistas/hora, 0.02× la media (N aceptable, N=28).
3. En tiktok, más «coletilla = False»: 0.91 vistas/hora, 3.27× la media de la red (N aceptable, N=8).
4. En tiktok, más «gancho_tipo = afirmacion_imposible»: 0.87 vistas/hora, 3.14× la media de la red (N aceptable, N=16).
5. En tiktok, menos «protagonista = felipe»: 0.06 vistas/hora, 0.22× la media (N aceptable, N=9).
