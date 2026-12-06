# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 06/12/2026 12:09 UTC · 129 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (29 piezas, estadisticas.json de 2026-12-06T08:10:17+00:00) · youtube: ok Data API (84 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.upload); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (85 de 91 posts unidos a piezas)

## Instagram · N=28 · media 3.44 vistas/h · 29.0 % visto de media
Ganadores (rasgo → vistas/h):
- escenario = portal: N=2, 10.06 vistas/h (2.92× la media), 35.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- coletilla = False: N=5, 7.98 vistas/h (2.32× la media), 28.3 % visto, 0.0 comentarios de media · N pequeño (<8)
- ambito = barrio: N=3, 7.67 vistas/h (2.23× la media), 33.8 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=2, 0.68 vistas/h (0.2× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = familia: N=2, 1.55 vistas/h (0.45× la media), 55.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- gancho_tipo = conflicto_en_marcha: N=3, 1.63 vistas/h (0.47× la media), 21.5 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO EL VECINO TE PIDE LA CLAVE DEL WI» 15.01/h · «Así empieza: el vecino que taladra a tod» 8.69/h
Peores piezas: «CUANDO EL CUÑADO ARREGLA LA CISTERNA» 0.2/h · «Así empieza: cuando te cambian la clave » 0.63/h

## Youtube · N=83 · media 6.09 vistas/h
Ganadores (rasgo → vistas/h):
- coletilla = False: N=5, 49.47 vistas/h (8.12× la media), 0.0 comentarios de media · N pequeño (<8)
- ambito = compras: N=2, 48.57 vistas/h (7.97× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- nombre_completo_dicho = rosa: N=5, 32.15 vistas/h (5.28× la media), 0.4 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=19, 0.16 vistas/h (0.03× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.27 vistas/h (0.04× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.53 vistas/h (0.09× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO EL VECINO TE PIDE LA CLAVE DEL WI» 80.37/h · «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 54.85/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=84 · media 0.51 vistas/h · 4.7 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = compras: N=2, 11.77 vistas/h (23.11× la media), 0.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- nombre_completo_dicho = rosa: N=5, 4.88 vistas/h (9.58× la media), 15.8 % visto, 0.0 comentarios de media · N pequeño (<8)
- coletilla = False: N=5, 4.76 vistas/h (9.34× la media), 16.9 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- ambito = dinero_de_casa: N=7, 0.04 vistas/h (0.09× la media), 9.7 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = conchaqueton: N=4, 0.07 vistas/h (0.13× la media), 4.5 % visto, 0.0 comentarios de media · N pequeño (<8)
- protagonista = felipe: N=4, 0.06 vistas/h (0.13× la media), 2.3 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 23.55/h · «CUANDO LA BODA ES EN OTRA PROVINCIA» 1.05/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «La respuesta de Neo: «Quien busca señal » 0.0/h

## Por qué y recomendaciones para el Guionista (sin LLM (The read operation timed out): solo estadística)
Por qué (solo estadística, sin hipótesis de causa): lo anterior es asociación, no causa.
1. En youtube, menos «tipo = promo_o_otro»: 0.16 vistas/hora, 0.03× la media (N aceptable, N=19).
2. En instagram, la mejor pieza es «CUANDO EL VECINO TE PIDE LA CLAVE DEL WIFI» (15.01 vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.
3. En youtube, la mejor pieza es «CUANDO EL VECINO TE PIDE LA CLAVE DEL WIFI» (80.37 vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.
4. En tiktok, la mejor pieza es «CUANDO EL CHOLLO DE INTERNET LLEGA EN TALLA BEBÉ» (23.55 vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.
5. En instagram, más «coletilla = False»: 7.98 vistas/hora, 2.32× la media de la red (N pequeño (<8), N=5).
