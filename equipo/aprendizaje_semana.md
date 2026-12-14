# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 14/12/2026 19:10 UTC · 192 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (29 piezas, estadisticas.json de 2026-12-14T13:12:44+00:00) · youtube: ok Data API (132 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (122 de 129 posts unidos a piezas)

## Instagram · N=28 · media 4.07 vistas/h · 26.4 % visto de media
Ganadores (rasgo → vistas/h):
- nombre_completo_dicho = jambo: N=2, 8.83 vistas/h (2.17× la media), 38.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = bar: N=3, 7.02 vistas/h (1.73× la media), 32.1 % visto, 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = conflicto_en_marcha: N=7, 5.81 vistas/h (1.43× la media), 26.2 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- escenario = cocina2: N=2, 2.51 vistas/h (0.62× la media), 19.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- protagonista = felipe: N=2, 2.5 vistas/h (0.62× la media), 29.5 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- tipo = promo_o_otro: N=2, 2.55 vistas/h (0.63× la media), 0.0 comentarios de media · muy poco fiable (N<3)
Mejores piezas: «CUANDO DICEN DE DIVIDIR LA CUENTA IGUAL» 9.37/h · «CUANDO TU JEFA FICHA LAS HORAS A SU FAVO» 8.3/h
Peores piezas: «El trimestre se te echa encima.» 1.33/h · «CUANDO TU CUÑADO SE SABE TODAS LAS MULTA» 1.38/h

## Youtube · N=130 · media 4.37 vistas/h
Ganadores (rasgo → vistas/h):
- nombre_completo_dicho = jambo: N=2, 18.41 vistas/h (4.22× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = trabajo: N=3, 14.85 vistas/h (3.4× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon3d: N=9, 13.45 vistas/h (3.08× la media), 0.0 comentarios de media · N aceptable
Perdedores:
- tipo = promo_o_otro: N=24, 0.14 vistas/h (0.03× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.17 vistas/h (0.04× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.31 vistas/h (0.07× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO TE ALQUILAN EL ARMARIO EMPOTRADO» 40.35/h · «CUANDO DARTE DE BAJA DEL GIMNASIO ES UN » 35.65/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=121 · media 0.28 vistas/h · 5.0 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = compras: N=7, 2.1 vistas/h (7.52× la media), 5.0 % visto, 0.0 comentarios de media · N pequeño (<8)
- coletilla = False: N=8, 1.37 vistas/h (4.9× la media), 17.0 % visto, 0.0 comentarios de media · N aceptable
- nombre_completo_dicho = rosa: N=14, 1.08 vistas/h (3.88× la media), 10.0 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = bar: N=2, 0.01 vistas/h (0.03× la media), 16.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = terraza: N=2, 0.01 vistas/h (0.05× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = dinero_de_casa: N=13, 0.11 vistas/h (0.38× la media), 9.9 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 10.81/h · «CUANDO INTENTAS COLAR UN PAQUETE VACÍO» 1.89/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (sin LLM (HTTP 429: {
  "error": {
    "code": 429,
    "message": "You exceeded your current quota, please ch): solo estadística)
Por qué (solo estadística, sin hipótesis de causa): lo anterior es asociación, no causa.
1. En youtube, menos «tipo = promo_o_otro»: 0.14 vistas/hora, 0.03× la media (N aceptable, N=24).
2. En tiktok, más «coletilla = False»: 1.37 vistas/hora, 4.9× la media de la red (N aceptable, N=8).
3. En instagram, la mejor pieza es «CUANDO DICEN DE DIVIDIR LA CUENTA IGUAL» (9.37 vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.
4. En youtube, la mejor pieza es «CUANDO TE ALQUILAN EL ARMARIO EMPOTRADO» (40.35 vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.
5. En tiktok, la mejor pieza es «CUANDO EL CHOLLO DE INTERNET LLEGA EN TALLA BEBÉ» (10.81 vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.
