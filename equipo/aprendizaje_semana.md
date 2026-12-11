# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 11/12/2026 23:58 UTC · 164 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (29 piezas, estadisticas.json de 2026-12-11T17:10:56+00:00) · youtube: ok Data API (115 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (113 de 120 posts unidos a piezas)

## Instagram · N=29 · media 3.61 vistas/h · 20.0 % visto de media
Ganadores (rasgo → vistas/h):
- nombre_completo_dicho = sindy: N=2, 7.59 vistas/h (2.1× la media), 12.5 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = casa: N=4, 7.48 vistas/h (2.07× la media), 19.9 % visto, 0.0 comentarios de media · N pequeño (<8)
- ambito = trabajo: N=2, 7.27 vistas/h (2.02× la media), 17.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Perdedores:
- tipo = promo_o_otro: N=3, 0.92 vistas/h (0.26× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = terraza: N=2, 1.33 vistas/h (0.37× la media), 17.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = barrio: N=2, 1.87 vistas/h (0.52× la media), 19.9 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Mejores piezas: «CUANDO CENAS TUPPER DE HACE TRES GOBIERN» 13.63/h · «CUANDO TE ESCRIBE UN HIJO QUE NO TIENES» 12.25/h
Peores piezas: «Un secretario que te escucha.» 0.57/h · «Domingo por la noche. Tú, haciendo factu» 0.81/h

## Youtube · N=113 · media 5.51 vistas/h
Ganadores (rasgo → vistas/h):
- escenario = cocina3d: N=5, 27.23 vistas/h (4.94× la media), 0.0 comentarios de media · N pequeño (<8)
- ambito = casa: N=8, 22.54 vistas/h (4.09× la media), 1.0 comentarios de media · N aceptable
- escenario = salon3d: N=7, 20.78 vistas/h (3.77× la media), 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=22, 0.11 vistas/h (0.02× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.2 vistas/h (0.04× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.36 vistas/h (0.06× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO CENAS TUPPER DE HACE TRES GOBIERN» 97.74/h · «EL PRIMER CÓDIGO DE BARRAS ESCANEADO FUE» 72.1/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=111 · media 0.48 vistas/h · 4.8 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = compras: N=4, 4.12 vistas/h (8.54× la media), 4.8 % visto, 0.0 comentarios de media · N pequeño (<8)
- ambito = trabajo: N=2, 3.17 vistas/h (6.56× la media), 5.7 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = cocina3d: N=5, 2.05 vistas/h (4.24× la media), 4.8 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- escenario = bar: N=2, 0.01 vistas/h (0.02× la media), 16.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = terraza: N=2, 0.02 vistas/h (0.04× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- protagonista = felipe: N=5, 0.03 vistas/h (0.07× la media), 1.8 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 15.69/h · «CUANDO CENAS TUPPER DE HACE TRES GOBIERN» 8.23/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-3.5-flash con los números reales)
Aquí tienes el análisis de datos enfocado a guión para la serie *El Jambo que sabe*:
---
### POR QUÉ
* **Hogar y cotidianidad (Ámbito «casa»):** Se plantea la hipótesis de que las situaciones domésticas generan empatía directa con la audiencia. En YouTube alcanza 22,54 VPH ($N=8$) y en Instagram sube a 7,48 VPH ($N=4$).
* **Entornos visuales en 3D («cocina3d» y «salon3d»):** La hipótesis sugiere que los escenarios 3D resultan más atractivos visualmente. En YouTube, «cocina3d» logra 27,23 VPH ($N=5$) y «salon3d» 20,78 VPH ($N=7$); en TikTok, «cocina3d» alcanza 2,05 VPH ($N=5$).
* **Rechazo al contenido promocional («promo_o_otro»):** Se hipotetiza que los guiones con tono publicitario o desconectados de la comedia pura desconectan a la audiencia. Cae a 0,11 VPH en YouTube ($N=22$) y a 0,92 VPH en Instagram ($N=3$).
* **Conflictos laborales (Ámbito «trabajo»):** Se plantea como hipótesis que la comedia de oficina/trabajo funciona bien como gancho, logrando 7,27 VPH en Instagram ($N=2$, muy poco fiable) y 3,17 VPH en TikTok ($N=2$, muy poco fiable).
* **Bajo rendimiento del personaje «felipe» y temática «barrio» en TikTok:** La hipótesis indica que el personaje o las tramas puras de barrio no captan la atención rápida en esta red, registrando «felipe» 0,03 VPH ($N=5$) y «barrio» 0,06 VPH ($N=7$).
* **Localizaciones de exteriores («bar» y «terraza»):** Como hipótesis, los bocetos ambientados en bar o terraza pierden fuerza narrativa o de dinamismo visual: «bar» obtiene 0,01 VPH en TikTok ($N=2$, muy poco fiable) y «terraza» 0,02 VPH en TikTok ($N=2$, muy poco fiable) y 1,33 VPH en Instagram ($N=2$, muy poco fiable).
---
### RECOMENDACIONES
1. **Escribir más guiones de temática doméstica («casa») y laboral («trabajo»)**: Concentrar la escritura en situaciones cotidianas de hogar (que logran 22,54 VPH en YouTube con $N=8$ y 7,48 VPH en Instagram con $N=4$) y problemas del trabajo (7,27 VPH en Instagram con $N=2$, muy poco fiable; 3,17 VPH en TikTok con $N=2$, muy poco fiable), priorizando ganchos cotidianos como los tuppers caducados o el exceso de horas extra.
2. **Ambientar más escenas en los escenarios «cocina3d» y «salon3d»**: Ubicar las tramas preferentemente en estos espacios visuales, aprovechando el rendimiento de «cocina3d» (27,23 VPH en YouTube con $N=5$; 2,05 VPH en TikTok con $N=5$) y «salon3d» (20,78 VPH en YouTube con $N=7$).
3. **Eliminar por completo los bocetos de tipo publicitario directo («promo_o_otro»)**: Dejar de escribir piezas de formato promocional directo (como las de gestión de facturas o asistentes), ya que hunden las métricas a 0,11 VPH en YouTube ($N=22$) y 0,92 VPH en Instagram ($N=3$).
4. **Reducir las tramas centradas en «felipe» y en el ámbito «barrio» para TikTok, y potenciar «compras»**: Escribir menos chistes basados en el ámbito de «barrio» (0,06 VPH en TikTok con $N=7$) y dar menos protagonismo a «felipe» en esta red (0,03 VPH con $N=5$). En su lugar, escribir más guiones sobre compras y devoluciones de productos («compras»: 4,12 VPH en TikTok con $N=4$).
5. **Escribir remates directos sin coletillas y descartar las localizaciones de «bar» y «terraza»**: Redactar los finales cerrando directamente el chiste sin añadir coletillas al cierre (el rasgo `coletilla = False` sube a 1,99 VPH en TikTok con $N=8$) y evitar ambientar historias en «bar» (0,01 VPH en TikTok con $N=2$, muy poco fiable) o «terraza» (1,33 VPH en Instagram con $N=2$, muy poco fiable; 0,02 VPH en TikTok con $N=2$, muy poco fiable).
