# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 15/12/2026 02:52 UTC · 194 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (30 piezas, estadisticas.json de 2026-12-14T19:47:52+00:00) · youtube: ok Data API (134 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube.upload); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (125 de 132 posts unidos a piezas)

## Instagram · N=30 · media 4.01 vistas/h · 26.1 % visto de media
Ganadores (rasgo → vistas/h):
- nombre_completo_dicho = jambo: N=2, 9.7 vistas/h (2.42× la media), 38.5 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = trabajo: N=2, 7.23 vistas/h (1.8× la media), 17.2 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = bar: N=4, 6.69 vistas/h (1.67× la media), 29.7 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- ambito = ocio_y_viajes: N=2, 1.84 vistas/h (0.46× la media), 17.9 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- tipo = promo_o_otro: N=2, 2.07 vistas/h (0.52× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- protagonista = felipe: N=2, 2.21 vistas/h (0.55× la media), 29.5 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Mejores piezas: «CUANDO DARTE DE BAJA DEL GIMNASIO ES UN » 14.01/h · «CUANDO TU JEFA FICHA LAS HORAS A SU FAVO» 11.24/h
Peores piezas: «CUANDO EL MENÚ CERRADO VIENE CON SORPRES» 0.41/h · «CUANDO EL TÉCNICO DICE QUE ESTABAS AUSEN» 1.03/h

## Youtube · N=133 · media 5.47 vistas/h
Ganadores (rasgo → vistas/h):
- protagonista = jambo: N=5, 37.69 vistas/h (6.89× la media), 0.2 comentarios de media · N pequeño (<8)
- escenario = cocina3d: N=8, 24.83 vistas/h (4.54× la media), 0.0 comentarios de media · N aceptable
- ambito = compras: N=10, 17.64 vistas/h (3.22× la media), 0.1 comentarios de media · N aceptable
Perdedores:
- tipo = promo_o_otro: N=24, 0.13 vistas/h (0.02× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.17 vistas/h (0.03× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.3 vistas/h (0.05× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO COMPARTES LA BOMBONA DE BUTANO» 96.16/h · «CUANDO LA TINTORERÍA TE PIERDE LA BATA» 65.54/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=124 · media 0.41 vistas/h · 5.1 % visto de media
Ganadores (rasgo → vistas/h):
- protagonista = jambo: N=3, 4.52 vistas/h (10.93× la media), 6.5 % visto, 0.0 comentarios de media · N pequeño (<8)
- ambito = compras: N=8, 2.29 vistas/h (5.55× la media), 5.6 % visto, 0.0 comentarios de media · N aceptable
- escenario = cocina3d: N=8, 2.27 vistas/h (5.49× la media), 5.9 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = bar: N=2, 0.01 vistas/h (0.02× la media), 16.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = terraza: N=2, 0.01 vistas/h (0.03× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- tipo = promo_o_otro: N=23, 0.11 vistas/h (0.27× la media), 2.1 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 10.44/h · «CUANDO COMPARTES LA BOMBONA DE BUTANO» 9.01/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (texto de Gemini descartado: cifras que no están en los datos (0.30, 0.30); solo estadística)
Por qué (solo estadística, sin hipótesis de causa): lo anterior es asociación, no causa.
1. En youtube, más «escenario = cocina3d»: 24.83 vistas/hora, 4.54× la media de la red (N aceptable, N=8).
2. En youtube, menos «tipo = promo_o_otro»: 0.13 vistas/hora, 0.02× la media (N aceptable, N=24).
3. En tiktok, más «ambito = compras»: 2.29 vistas/hora, 5.55× la media de la red (N aceptable, N=8).
4. En instagram, la mejor pieza es «CUANDO DARTE DE BAJA DEL GIMNASIO ES UN MISTERIO» (14.01 vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.
5. En youtube, la mejor pieza es «CUANDO COMPARTES LA BOMBONA DE BUTANO» (96.16 vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.
