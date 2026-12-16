# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 16/12/2026 17:38 UTC · 204 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (30 piezas, estadisticas.json de 2026-12-16T14:11:47+00:00) · youtube: ok Data API (144 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (135 de 142 posts unidos a piezas)

## Instagram · N=29 · media 4.14 vistas/h · 24.7 % visto de media
Ganadores (rasgo → vistas/h):
- escenario = salon2: N=3, 7.84 vistas/h (1.89× la media), 30.1 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = sindy: N=5, 6.66 vistas/h (1.61× la media), 21.7 % visto, 0.0 comentarios de media · N pequeño (<8)
- protagonista = jambo: N=9, 5.46 vistas/h (1.32× la media), 20.4 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- tipo = promo_o_otro: N=2, 1.31 vistas/h (0.32× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- franja_duracion = <45s: N=3, 1.97 vistas/h (0.48× la media), 40.5 % visto, 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = afirmacion_imposible: N=3, 2.07 vistas/h (0.5× la media), 14.7 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «EL VELCRO NACIÓ DE UN PERRO LLENO DE BAR» 20.8/h · «CUANDO ORGANIZAN UNA TANDA DE AHORRO EN » 14.88/h
Peores piezas: «¿Cuántos días le quedan al seguro de tu » 1.12/h · «¿Tu GPS te cuenta la historia de Sevilla» 1.49/h

## Youtube · N=142 · media 4.2 vistas/h
Ganadores (rasgo → vistas/h):
- escenario = salon3d: N=12, 14.18 vistas/h (3.38× la media), 0.0 comentarios de media · N aceptable
- protagonista = jambo: N=11, 12.17 vistas/h (2.9× la media), 0.0 comentarios de media · N aceptable
- ambito = compras: N=13, 10.83 vistas/h (2.58× la media), 0.0 comentarios de media · N aceptable
Perdedores:
- tipo = promo_o_otro: N=25, 0.1 vistas/h (0.02× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.16 vistas/h (0.04× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.28 vistas/h (0.07× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «EL VELCRO NACIÓ DE UN PERRO LLENO DE BAR» 84.27/h · «CUANDO INTENTAS DEVOLVER ROPA USADA EL D» 48.17/h
Peores piezas: «CUANDO LLEGA EL SMS FALSO DEL PAQUETE» 0.0/h · «POV: preguntan el precio de un tinte a l» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=134 · media 0.34 vistas/h · 5.4 % visto de media
Ganadores (rasgo → vistas/h):
- protagonista = jambo: N=9, 1.8 vistas/h (5.32× la media), 9.6 % visto, 0.0 comentarios de media · N aceptable
- ambito = compras: N=12, 1.15 vistas/h (3.4× la media), 6.7 % visto, 0.0 comentarios de media · N aceptable
- coletilla = False: N=8, 1.13 vistas/h (3.34× la media), 17.0 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = terraza: N=2, 0.01 vistas/h (0.03× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- tipo = promo_o_otro: N=24, 0.1 vistas/h (0.3× la media), 2.0 % visto, 0.0 comentarios de media · N aceptable
- escenario = salon: N=8, 0.11 vistas/h (0.33× la media), 0.1 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 8.9/h · «CUANDO ORGANIZAN UNA TANDA DE AHORRO EN » 7.95/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (sin LLM (HTTP 429: {
  "error": {
    "code": 429,
    "message": "You exceeded your current quota, please ch): solo estadística)
Por qué (solo estadística, sin hipótesis de causa): lo anterior es asociación, no causa.
1. En youtube, más «escenario = salon3d»: 14.18 vistas/hora, 3.38× la media de la red (N aceptable, N=12).
2. En youtube, más «protagonista = jambo»: 12.17 vistas/hora, 2.9× la media de la red (N aceptable, N=11).
3. En youtube, menos «tipo = promo_o_otro»: 0.1 vistas/hora, 0.02× la media (N aceptable, N=25).
4. En tiktok, más «protagonista = jambo»: 1.8 vistas/hora, 5.32× la media de la red (N aceptable, N=9).
5. En tiktok, más «ambito = compras»: 1.15 vistas/hora, 3.4× la media de la red (N aceptable, N=12).
