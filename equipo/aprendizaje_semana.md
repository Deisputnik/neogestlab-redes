# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 30/11/2026 16:11 UTC · 92 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (29 piezas, estadisticas.json de 2026-11-30T14:14:56+00:00) · youtube: ok Data API (56 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (54 de 59 posts unidos a piezas)

## Instagram · N=27 · media 2.14 vistas/h · 31.7 % visto de media
Ganadores (rasgo → vistas/h):
- gancho_tipo = conflicto_en_marcha: N=2, 23.52 vistas/h (10.99× la media), 31.7 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = salon2: N=2, 23.52 vistas/h (10.99× la media), 31.7 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- nombre_completo_dicho = Rosa Melano: N=2, 6.58 vistas/h (3.08× la media), 0.0 comentarios de media · muy poco fiable (N<3)
Perdedores:
- gancho_tipo = pregunta_abierta: N=2, 0.16 vistas/h (0.07× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- gancho_tipo = afirmacion_imposible: N=2, 0.21 vistas/h (0.1× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- tipo = promo_o_otro: N=11, 0.21 vistas/h (0.1× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO TE CAMBIAN LA CLAVE DEL WIFI» 36.91/h · «CUANDO EL DISFRAZ ES PARA MAÑANA» 10.13/h
Peores piezas: «Concha le debe tres meses a Rosa y siemp» 0.04/h · «Mamá: «¿ya me tomé la pastilla?»» 0.04/h

## Youtube · N=54 · media 1.13 vistas/h
Ganadores (rasgo → vistas/h):
- nombre_completo_dicho = Rosa Melano: N=2, 6.33 vistas/h (5.6× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- gancho_tipo = conflicto_en_marcha: N=2, 4.61 vistas/h (4.08× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = salon2: N=2, 4.61 vistas/h (4.08× la media), 0.0 comentarios de media · muy poco fiable (N<3)
Perdedores:
- protagonista = sindy: N=2, 0.1 vistas/h (0.09× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- tipo = promo_o_otro: N=17, 0.13 vistas/h (0.11× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.43 vistas/h (0.38× la media), 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO EL DISFRAZ ES PARA MAÑANA» 7.15/h · «Rosa quiere descontarle a Felipe tres ca» 6.34/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=52 · media 0.73 vistas/h · 3.0 % visto de media
Ganadores (rasgo → vistas/h):
- gancho_tipo = conflicto_en_marcha: N=2, 5.49 vistas/h (7.54× la media), 6.2 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = salon2: N=2, 5.49 vistas/h (7.54× la media), 6.2 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- nombre_completo_dicho = Rosa Melano: N=2, 2.78 vistas/h (3.81× la media), 1.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Perdedores:
- protagonista = felipe: N=2, 0.22 vistas/h (0.3× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- franja_hora = noche(18-23): N=24, 0.5 vistas/h (0.68× la media), 4.8 % visto, 0.0 comentarios de media · N aceptable
- escenario = salon: N=8, 0.51 vistas/h (0.7× la media), 0.1 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO TE CAMBIAN LA CLAVE DEL WIFI» 9.55/h · «¿Otra llamada solo para preguntar el hor» 4.22/h
Peores piezas: «¿Se te olvidan las pastillas?» 0.0/h · «¿Tu programa de facturas cumple Verifact» 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-3.5-flash con los números reales)
Aquí tienes el análisis de rendimiento de los vídeos cortos de la serie *El Jambo que sabe*.
---
### POR QUÉ
* **Instagram (Ganadores vs. Perdedores):** Se plantea la hipótesis de que arrancar el vídeo en pleno lío (`conflicto_en_marcha`, VPH 23.52, N=2, muy poco fiable) y en la localización `salon2` (VPH 23.52, N=2, muy poco fiable) maximiza el enganche inicial, reforzado por tener a `rosa` como protagonista (VPH 5.76, N=9); por el contrario, la hipótesis para las pérdidas señala al contenido corporativo (`promo_o_otro`, VPH 0.21, N=11), el escenario `salon` clásico (VPH 0.35, N=11) y los arranques con `pregunta_abierta` (VPH 0.16, N=2, muy poco fiable).
* **YouTube (Ganadores vs. Perdedores):** Existe la hipótesis de que el humor de chiste con el nombre "Rosa Melano" (VPH 6.33, N=2, muy poco fiable) y arrancar con un `conflicto_en_marcha` (VPH 4.61, N=2, muy poco fiable) retienen mejor al usuario de Shorts; mientras que la hipótesis de caída apunta a los contenidos promocionales (`promo_o_otro`, VPH 0.13, N=17, con vídeos a 0.0 VPH como el 108 o 338), la franja de `madrugada(0-7)` (VPH 0.43, N=4) y darle la centralidad a `sindy` (VPH 0.1, N=2, muy poco fiable).
* **TikTok (Ganadores vs. Perdedores):** Planteamos la hipótesis de que la inmediatez de entrar con la acción en marcha (`conflicto_en_marcha`, VPH 5.49, pct_visto 6.2%, N=2, muy poco fiable) y el personaje de `rosa` (VPH 2.34, N=8) funcionan mucho mejor en el algoritmo; en cambio, la hipótesis de pérdida muestra un rechazo frontal a los contenidos de marca (skits 701, 702 y 703 con VPH 0.0), a las escenas en el `salon` (VPH 0.51, pct_visto 0.1%, N=8) y a situar a `felipe` como protagonista (VPH 0.22, N=2, muy poco fiable).
* **Consistencia de Rosa:** La hipótesis general es que Rosa es el motor cómico de la serie, ya que lidera el rendimiento como protagonista en Instagram (VPH 5.76, N=9) y TikTok (VPH 2.34, N=8), además de copar los mejores vídeos individuales en todas las redes (slug `539_jambo_clave_wifi` con VPH 36.91 en IG y VPH 9.55 en TikTok; `536_jambo_disfraz_para_manana` con VPH 7.15 en YouTube).
* **Rechazo a la publicidad directa:** Se plantea la hipótesis de que la audiencia penaliza drásticamente los vídeos de tipo promocional (`promo_o_otro` con VPH 0.21 en IG N=11 y VPH 0.13 en YT N=17), perdiendo toda la retención frente a las situaciones puramente orgánicas del barrio.
* **Impacto de la estructura del arranque:** La hipótesis indica que los ganchos pasivos como `pregunta_abierta` pierden tracción en Instagram (VPH 0.16, N=2, muy poco fiable) y YouTube (VPH 0.73, N=2, muy poco fiable), mientras que el conflicto directo engancha al usuario desde el segundo cero.
---
### RECOMENDACIONES
1. **Escribir más guiones centrados en Rosa como protagonista principal:** Mantén a Rosa como el eje del conflicto de los sketchs; su presencia garantiza los mejores promedios en Instagram (VPH 5.76, N=9) y TikTok (VPH 2.34, N=8).
2. **Eliminar por completo los guiones de tipo promocional o de empresas (`tipo: promo_o_otro`):** Deja de escribir contenido enfocado en servicios o marcas (como los vídeos 701, 702 y 703 que obtuvieron VPH 0.0 en TikTok), ya que este formato lastra el canal en Instagram (VPH 0.21, N=11) y YouTube (VPH 0.13, N=17).
3. **Priorizar el gancho `conflicto_en_marcha` y eliminar la `pregunta_abierta` al inicio:** Arranca las escenas con los personajes discutiendo o en medio del problema (métrica ganadora en IG de VPH 23.52, N=2, muy poco fiable; y en TikTok de VPH 5.49, N=2, muy poco fiable). Evita empezar los vídeos con preguntas al espectador (VPH 0.16 en IG, N=2, muy poco fiable).
4. **Mudar las secuencias del `salon` clásico al decorado `salon2`:** Escribe las escenas de interior en el set de `salon2` (VPH 23.52 en IG, N=2, muy poco fiable; VPH 5.49 en TikTok, N=2, muy poco fiable) y reduce el uso del `salon` antiguo (VPH 0.35 en IG, N=11; VPH 0.51 en TikTok, N=8).
5. **Escribir sobre situaciones cotidianas del hogar en lugar de tramas individuales para Felipe:** Apuesta por micro-conflictos domésticos e identificables (como en el vídeo `539_jambo_clave_wifi`, que lidera en IG con VPH 36.91 y en TikTok con VPH 9.55) y evita darle el peso protagonista a Felipe (VPH 0.22 en TikTok, N=2, muy poco fiable).
