# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 06/12/2026 15:59 UTC · 132 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (27 piezas, estadisticas.json de 2026-12-06T15:11:33+00:00) · youtube: ok Data API (86 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (85 de 91 posts unidos a piezas)

## Instagram · N=23 · media 5.89 vistas/h · 31.8 % visto de media
Ganadores (rasgo → vistas/h):
- protagonista = rosa: N=2, 14.89 vistas/h (2.53× la media), 38.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = portal: N=2, 14.07 vistas/h (2.39× la media), 40.5 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- nombre_completo_dicho = conchaqueton: N=2, 13.19 vistas/h (2.24× la media), 32.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Perdedores:
- tipo = promo_o_otro: N=2, 0.77 vistas/h (0.13× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- nombre_completo_dicho = sindy: N=2, 2.15 vistas/h (0.37× la media), 63.5 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- coletilla = True: N=5, 2.16 vistas/h (0.37× la media), 38.3 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «Cuando dicen de dividir la cuenta igual» 29.57/h · «CUANDO EL VECINO TE PIDE LA CLAVE DEL WI» 23.64/h
Peores piezas: «¿Tu patinete eléctrico está en regla?» 0.71/h · «El catálogo nuevo llegó en PDF. Otra vez» 0.83/h

## Youtube · N=84 · media 5.97 vistas/h
Ganadores (rasgo → vistas/h):
- ambito = compras: N=3, 45.49 vistas/h (7.62× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon3d: N=2, 43.59 vistas/h (7.3× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- coletilla = False: N=5, 41.22 vistas/h (6.91× la media), 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=19, 0.15 vistas/h (0.03× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.26 vistas/h (0.04× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.53 vistas/h (0.09× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO EL VECINO TE PIDE LA CLAVE DEL WI» 64.02/h · «CUANDO TE REBAJAN ALGO QUE AYER COSTABA » 55.37/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=85 · media 0.46 vistas/h · 4.6 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = compras: N=3, 6.8 vistas/h (14.78× la media), 0.4 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = rosa: N=5, 4.24 vistas/h (9.22× la media), 15.8 % visto, 0.0 comentarios de media · N pequeño (<8)
- coletilla = False: N=5, 4.12 vistas/h (8.96× la media), 16.9 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- escenario = salon3d: N=2, 0.03 vistas/h (0.08× la media), 25.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = dinero_de_casa: N=7, 0.04 vistas/h (0.09× la media), 9.7 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = conchaqueton: N=4, 0.06 vistas/h (0.13× la media), 4.5 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 20.39/h · «CUANDO LA BODA ES EN OTRA PROVINCIA» 1.03/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «La respuesta de Neo: «Quien busca señal » 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-3.5-flash con los números reales)
Aquí tienes el análisis de rendimiento de *El Jambo que sabe* adaptado para el equipo de guion.
---
### POR QUÉ (Hipótesis del rendimiento por red)
* **Instagram (N=23, vph medio 5.89):** Planteamos la hipótesis de que el contenido puramente cotidiano y local funciona mejor; el escenario "portal" (vph 14.07, N=2, muy poco fiable) y la protagonista "rosa" (vph 14.89, N=2, muy poco fiable) despuntan, mientras que los formatos promocionales ("promo_o_otro", vph 0.77, N=2, muy poco fiable) pierden el interés del usuario.
* **YouTube - Lo que gana (N=84, vph medio 5.97):** La hipótesis principal es que la audiencia de YouTube busca historias con más desarrollo sobre situaciones cotidianas; la temática "compras" alcanza un vph de 45.49 (N=3) y las duraciones largas (">60s") logran un vph de 27.91 (N=5).
* **YouTube - Lo que pierde (N=84, vph medio 5.97):** Como hipótesis, el público rechaza el contenido comercial o estático: el tipo "promo_o_otro" cae a un vph de 0.15 (N=19) y el escenario tradicional "salon" flojea con un vph de 0.53 (N=11).
* **TikTok - Lo que gana (N=85, vph medio 0.46):** Es hipótesis que en TikTok triunfa la comedia rápida sobre hábitos de consumo; el ámbito "compras" lidera con vph 6.8 (N=3) y los arranques con "afirmacion_imposible" consiguen un vph de 3.08 (N=7).
* **TikTok - Lo que pierde (N=85, vph medio 0.46):** Planteamos la hipótesis de que el formato largo y los temas de gestión doméstica aburren al usuario de TikTok; la duración ">60s" cae a vph 0.06 (N=5) y el ámbito "dinero_de_casa" se queda en un vph de 0.04 (N=7).
* **Efecto de la coletilla (Transversal):** La hipótesis es que eliminar la coletilla final mejora la fluidez; no incluir coletilla ("coletilla: False") destaca en YouTube (vph 41.22, N=5) y TikTok (vph 4.12, N=5), mientras que mantenerla ("coletilla: True") penaliza en Instagram (vph 2.16, N=5).
---
### RECOMENDACIONES (Para el Guionista)
1. **Escribir más sketches sobre el ámbito «compras» y entorno de barrio.** Es la temática más sólida en YouTube (vph 45.49, N=3) y TikTok (vph 6.8, N=3). Hay que enfocar las tracciones en devoluciones, chollos y comercios.
2. **Cortar radicalmente los guiones de tipo «promo_o_otro».** No redactar más contenido corporativo o promocional; en YouTube se hunden hasta un vph de 0.15 (N=19) y en Instagram caen a vph 0.77 (N=2, muy poco fiable).
3. **Escribir guiones de más de 60 segundos («>60s») solo para YouTube y acortarlos para TikTok.** Los guiones largos funcionan en YouTube (vph 27.91, N=5), pero deben condensarse en TikTok, donde la duración ">60s" fracasa (vph 0.06, N=5).
4. **Eliminar las coletillas fijas al final del vídeo.** Prescindir de cierres o coletillas repetitivas ("coletilla: False") beneficia el rendimiento en YouTube (vph 41.22, N=5) y TikTok (vph 4.12, N=5); con coletilla ("coletilla: True") en Instagram se cae el rendimiento a vph 2.16 (N=5).
5. **Priorizar el gancho de «afirmacion_imposible» y desechar la temática «dinero_de_casa».** Usar frases de entrada absurdas o imposibles para enganchar en TikTok (vph 3.08, N=7) y dejar de escribir sobre finanzas del hogar por su mal resultado en esta red (vph 0.04, N=7).
