# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 09/12/2026 16:08 UTC · 153 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (28 piezas, estadisticas.json de 2026-12-09T13:09:10+00:00) · youtube: ok Data API (104 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube.upload); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (103 de 109 posts unidos a piezas)

## Instagram · N=28 · media 4.52 vistas/h · 20.4 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = casa: N=2, 16.11 vistas/h (3.57× la media), 23.2 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = portal: N=2, 9.35 vistas/h (2.07× la media), 36.2 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- protagonista = rosa: N=3, 8.43 vistas/h (1.87× la media), 23.2 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- ambito = ocio_y_viajes: N=2, 2.29 vistas/h (0.51× la media), 16.8 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- tipo = promo_o_otro: N=3, 2.29 vistas/h (0.51× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = terraza: N=2, 2.41 vistas/h (0.53× la media), 17.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Mejores piezas: «CUANDO TE ESCRIBE UN HIJO QUE NO TIENES» 26.5/h · «CUANDO EL VECINO TE PIDE LA CLAVE DEL WI» 14.15/h
Peores piezas: «Un secretario que te escucha.» 1.03/h · «Domingo por la noche. Tú, haciendo factu» 1.61/h

## Youtube · N=103 · media 5.91 vistas/h
Ganadores (rasgo → vistas/h):
- ambito = casa: N=6, 32.67 vistas/h (5.53× la media), 1.33 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = rosa: N=11, 27.78 vistas/h (4.7× la media), 0.36 comentarios de media · N aceptable
- franja_duracion = >60s: N=14, 24.5 vistas/h (4.14× la media), 0.29 comentarios de media · N aceptable
Perdedores:
- tipo = promo_o_otro: N=22, 0.16 vistas/h (0.03× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.22 vistas/h (0.04× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.41 vistas/h (0.07× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO COMPARTES PISO A LOS CUARENTA Y T» 153.92/h · «CUANDO EL BANCO DEL BARRIO YA ES UNA APL» 34.59/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=103 · media 0.49 vistas/h · 4.7 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = compras: N=4, 6.72 vistas/h (13.78× la media), 4.8 % visto, 0.0 comentarios de media · N pequeño (<8)
- coletilla = False: N=8, 3.18 vistas/h (6.53× la media), 17.0 % visto, 0.0 comentarios de media · N aceptable
- nombre_completo_dicho = rosa: N=11, 2.77 vistas/h (5.69× la media), 11.1 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = bar: N=2, 0.02 vistas/h (0.04× la media), 16.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = salon3d: N=4, 0.02 vistas/h (0.05× la media), 12.5 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = conchaqueton: N=4, 0.03 vistas/h (0.06× la media), 4.5 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 25.09/h · «CUANDO EL BANCO DEL BARRIO YA ES UNA APL» 4.12/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-3.5-flash con los números reales)
### POR QUÉ
* **Hipótesis para Instagram (N=28):** El ámbito «casa» (16.11 VPH, muy poco fiable con N=2) y la franja de «45-60s» (8.46 VPH, N=7) funcionan mejor que el ámbito «ocio_y_viajes» (2.29 VPH, muy poco fiable con N=2), posiblemente porque la audiencia busca cotilleo doméstico breve y conciso en lugar de contenido de viajes.
* **Hipótesis para Instagram (N=28):** Las historias en el «portal» logran un 36.2% de pct_visto_medio y 9.35 VPH (muy poco fiable con N=2), frente al escenario «terraza» que cae a 2.41 VPH (muy poco fiable con N=2), probablemente debido a que el portal añade tensión cómica inmediata de vecindario.
* **Hipótesis para YouTube (N=103):** Los vídeos largos de «>60s» rinden a 24.5 VPH (N=14) y el ámbito «casa» alcanza 32.67 VPH (N=6), lo que sugiere que los usuarios de esta plataforma prefieren un desarrollo narrativo más pausado y detallado en entornos cotidianos.
* **Hipótesis para YouTube (N=103):** El tipo «promo_o_otro» se hunde a 0.16 VPH (N=22) y el escenario «salon» cae a 0.41 VPH (N=11), probablemente porque el público rechaza el contenido comercial explícito y las escenas estáticas.
* **Hipótesis para TikTok (N=103):** El ámbito «compras» encabeza las métricas con 6.72 VPH (N=4) y el gancho «afirmacion_imposible» logra 2.48 VPH (N=11), lo que indica que en TikTok triunfa el humor directo basado en situaciones disparatadas de consumo.
* **Hipótesis para TikTok (N=103):** Escenarios como «bar» (0.02 VPH, muy poco fiable con N=2) y «terraza» (0.04 VPH, muy poco fiable con N=2) no enganchan, probablemente por falta de dinamismo o ganchos visuales potentes en los primeros segundos.
---
### RECOMENDACIONES
1. **Escribir más tramas centradas en «rosa»:** Es el personaje más rentable de forma transversal. Incrementa su presencia en guiones, ya que consigue 27.78 VPH en YouTube (N=11), 8.43 VPH en Instagram (N=3) y 2.77 VPH en TikTok (N=11).
2. **Eliminar drásticamente el contenido «promo_o_otro»:** Reducir a cero las menciones o formatos publicitarios directos. En YouTube se hunden a un rendimiento marginal de 0.16 VPH (N=22) y en Instagram a 2.29 VPH (N=3).
3. **Escribir ganchos diferenciados según la plataforma:** Utilizar «pregunta_abierta» para abrir los vídeos destinados a YouTube (19.68 VPH, N=17) y «afirmacion_imposible» para los de TikTok (2.48 VPH, N=11).
4. **Adaptar la extensión según el destino de publicación:** Escribir historias más desarrolladas de «>60s» para YouTube (donde logran 24.5 VPH, N=14) y acotar los guiones para Instagram a la franja de «45-60s» (8.46 VPH, N=7).
5. **Priorizar el ámbito «casa» y descartar el escenario «salon»:** Situar la acción en entornos del hogar de dinamismo diario («casa» logra 32.67 VPH en YouTube con N=6) y evitar el formato plano de «salon» (0.41 VPH en YouTube, N=11) o «terraza» (2.41 VPH en Instagram, muy poco fiable con N=2; 0.04 VPH en TikTok, muy poco fiable con N=2).
