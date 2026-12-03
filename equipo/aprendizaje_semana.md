# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 03/12/2026 08:21 UTC · 102 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (29 piezas, estadisticas.json de 2026-12-03T06:09:30+00:00) · youtube: ok Data API (64 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.upload); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (63 de 68 posts unidos a piezas)

## Instagram · N=29 · media 2.02 vistas/h · 21.0 % visto de media
Ganadores (rasgo → vistas/h):
- nombre_completo_dicho = rosa: N=2, 7.06 vistas/h (3.49× la media), 21.8 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = familia: N=2, 5.16 vistas/h (2.55× la media), 14.9 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = casa: N=3, 4.99 vistas/h (2.46× la media), 27.5 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=8, 0.12 vistas/h (0.06× la media), 0.0 comentarios de media · N aceptable
- escenario = salon: N=6, 0.19 vistas/h (0.09× la media), 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = afirmacion_imposible: N=3, 0.84 vistas/h (0.41× la media), 12.2 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «La respuesta de Neo: «Quien busca señal » 8.32/h · «CUANDO ABRES UN TUPPER Y NO SABES EL AÑO» 7.94/h
Peores piezas: «POV: se te pasó pagar el seguro del coch» 0.03/h · «Factura enviada... ¿y el cobro?» 0.06/h

## Youtube · N=64 · media 3.07 vistas/h
Ganadores (rasgo → vistas/h):
- nombre_completo_dicho = rosa: N=2, 49.02 vistas/h (15.96× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = casa: N=3, 28.69 vistas/h (9.34× la media), 0.0 comentarios de media · N pequeño (<8)
- ambito = familia: N=2, 25.02 vistas/h (8.14× la media), 0.0 comentarios de media · muy poco fiable (N<3)
Perdedores:
- tipo = promo_o_otro: N=17, 0.11 vistas/h (0.04× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.33 vistas/h (0.11× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.76 vistas/h (0.25× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO ABRES UN TUPPER Y NO SABES EL AÑO» 50.9/h · «CUANDO EL CUÑADO AYUDA CON LOS DEBERES» 47.15/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=63 · media 0.45 vistas/h · 3.5 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = casa: N=3, 1.82 vistas/h (4.0× la media), 11.8 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = rosa: N=2, 1.68 vistas/h (3.7× la media), 13.9 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = portal: N=2, 1.31 vistas/h (2.89× la media), 8.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Perdedores:
- protagonista = felipe: N=3, 0.24 vistas/h (0.52× la media), 3.0 % visto, 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=8, 0.32 vistas/h (0.69× la media), 0.1 % visto, 0.0 comentarios de media · N aceptable
- franja_hora = noche(18-23): N=26, 0.39 vistas/h (0.86× la media), 4.8 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO ABRES UN TUPPER Y NO SABES EL AÑO» 2.89/h · «CUANDO LA BODA ES EN OTRA PROVINCIA» 1.76/h
Peores piezas: «La respuesta de Neo: «Quien busca señal » 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (sin LLM (HTTP 503: {
  "error": {
    "code": 503,
    "message": "This model is currently experiencing high ): solo estadística)
Por qué (solo estadística, sin hipótesis de causa): lo anterior es asociación, no causa.
1. En instagram, menos «tipo = promo_o_otro»: 0.12 vistas/hora, 0.06× la media (N aceptable, N=8).
2. En youtube, menos «tipo = promo_o_otro»: 0.11 vistas/hora, 0.04× la media (N aceptable, N=17).
3. En tiktok, menos «escenario = salon»: 0.32 vistas/hora, 0.69× la media (N aceptable, N=8).
4. En instagram, la mejor pieza es «La respuesta de Neo: «Quien busca señal gratis aca» (8.32 vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.
5. En youtube, la mejor pieza es «CUANDO ABRES UN TUPPER Y NO SABES EL AÑO» (50.9 vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.
