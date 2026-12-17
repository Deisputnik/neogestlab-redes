# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 17/12/2026 13:50 UTC · 209 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (30 piezas, estadisticas.json de 2026-12-17T10:10:36+00:00) · youtube: ok Data API (149 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.upload); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (144 de 151 posts unidos a piezas)

## Instagram · N=29 · media 2.95 vistas/h · 23.5 % visto de media
Ganadores (rasgo → vistas/h):
- escenario = salon2: N=2, 6.38 vistas/h (2.16× la media), 21.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- gancho_tipo = amenaza_con_plazo: N=4, 4.95 vistas/h (1.68× la media), 24.9 % visto, 0.0 comentarios de media · N pequeño (<8)
- protagonista = conchaqueton: N=2, 4.69 vistas/h (1.59× la media), 23.8 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Perdedores:
- tipo = promo_o_otro: N=3, 0.83 vistas/h (0.28× la media), 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = afirmacion_imposible: N=3, 1.56 vistas/h (0.53× la media), 14.7 % visto, 0.0 comentarios de media · N pequeño (<8)
- ambito = casa: N=2, 1.69 vistas/h (0.57× la media), 16.9 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Mejores piezas: «CUANDO APLAZAS LOS PAGOS HASTA QUE TE CO» 7.83/h · «CUANDO TE QUIERES DAR DE BAJA DEL GIMNAS» 7.57/h
Peores piezas: «Hablas. Tu secretario organiza el día.» 0.6/h · «¿Cuántos días le quedan al seguro de tu » 0.7/h

## Youtube · N=146 · media 3.77 vistas/h
Ganadores (rasgo → vistas/h):
- protagonista = conchaqueton: N=2, 30.15 vistas/h (8.0× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = portal: N=11, 12.18 vistas/h (3.23× la media), 0.0 comentarios de media · N aceptable
- protagonista = jambo: N=12, 10.08 vistas/h (2.67× la media), 0.0 comentarios de media · N aceptable
Perdedores:
- tipo = promo_o_otro: N=26, 0.09 vistas/h (0.02× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.15 vistas/h (0.04× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.27 vistas/h (0.07× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO APLAZAS LOS PAGOS HASTA QUE TE CO» 55.58/h · «EL VELCRO NACIÓ DE UN PERRO LLENO DE BAR» 35.12/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=142 · media 0.27 vistas/h · 5.1 % visto de media
Ganadores (rasgo → vistas/h):
- coletilla = False: N=8, 1.05 vistas/h (3.93× la media), 15.9 % visto, 0.0 comentarios de media · N aceptable
- ambito = compras: N=14, 0.85 vistas/h (3.17× la media), 5.7 % visto, 0.0 comentarios de media · N aceptable
- protagonista = jambo: N=11, 0.73 vistas/h (2.73× la media), 7.9 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = terraza: N=2, 0.01 vistas/h (0.04× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- protagonista = felipe: N=8, 0.08 vistas/h (0.31× la media), 1.3 % visto, 0.0 comentarios de media · N aceptable
- escenario = salon: N=8, 0.11 vistas/h (0.4× la media), 0.1 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 8.27/h · «Hablas. Tu secretario organiza el día.» 3.25/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (sin LLM (HTTP 503: {
  "error": {
    "code": 503,
    "message": "This model is currently experiencing high ): solo estadística)
Por qué (solo estadística, sin hipótesis de causa): lo anterior es asociación, no causa.
1. En youtube, más «escenario = portal»: 12.18 vistas/hora, 3.23× la media de la red (N aceptable, N=11).
2. En youtube, menos «tipo = promo_o_otro»: 0.09 vistas/hora, 0.02× la media (N aceptable, N=26).
3. En tiktok, más «coletilla = False»: 1.05 vistas/hora, 3.93× la media de la red (N aceptable, N=8).
4. En tiktok, más «ambito = compras»: 0.85 vistas/hora, 3.17× la media de la red (N aceptable, N=14).
5. En tiktok, menos «protagonista = felipe»: 0.08 vistas/hora, 0.31× la media (N aceptable, N=8).
