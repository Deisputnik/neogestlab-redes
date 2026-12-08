# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 08/12/2026 19:08 UTC · 150 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (28 piezas, estadisticas.json de 2026-12-08T14:08:56+00:00) · youtube: ok Data API (101 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.upload); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (100 de 106 posts unidos a piezas)

## Instagram · N=27 · media 6.78 vistas/h · 22.2 % visto de media
Ganadores (rasgo → vistas/h):
- escenario = portal: N=2, 12.96 vistas/h (1.91× la media), 36.2 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = salon2: N=5, 11.45 vistas/h (1.69× la media), 23.4 % visto, 0.0 comentarios de media · N pequeño (<8)
- franja_duracion = 45-60s: N=9, 11.13 vistas/h (1.64× la media), 27.5 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- tipo = promo_o_otro: N=2, 2.03 vistas/h (0.3× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = ocio_y_viajes: N=2, 3.26 vistas/h (0.48× la media), 16.8 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = cocina2: N=2, 3.48 vistas/h (0.51× la media), 25.8 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Mejores piezas: «CUANDO TE ESCRIBE UN HIJO QUE NO TIENES» 46.9/h · «CUANDO EL VECINO TE PIDE LA CLAVE DEL WI» 18.39/h
Peores piezas: «Un secretario que te escucha.» 1.49/h · «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 1.87/h

## Youtube · N=99 · media 5.65 vistas/h
Ganadores (rasgo → vistas/h):
- escenario = cocina3d: N=3, 33.17 vistas/h (5.87× la media), 0.0 comentarios de media · N pequeño (<8)
- ambito = salud_y_citas: N=3, 28.64 vistas/h (5.07× la media), 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = rosa: N=10, 23.71 vistas/h (4.19× la media), 0.2 comentarios de media · N aceptable
Perdedores:
- tipo = promo_o_otro: N=21, 0.13 vistas/h (0.02× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.23 vistas/h (0.04× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.44 vistas/h (0.08× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO INTENTAS PEDIR CITA PREVIA» 51.45/h · «CUANDO TE COBRAN FIANZA POR DORMIR DE PI» 46.53/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=99 · media 0.54 vistas/h · 4.8 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = compras: N=4, 8.33 vistas/h (15.47× la media), 4.9 % visto, 0.0 comentarios de media · N pequeño (<8)
- coletilla = False: N=8, 3.81 vistas/h (7.07× la media), 17.0 % visto, 0.0 comentarios de media · N aceptable
- nombre_completo_dicho = rosa: N=10, 3.45 vistas/h (6.41× la media), 11.4 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = bar: N=2, 0.03 vistas/h (0.05× la media), 16.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- nombre_completo_dicho = conchaqueton: N=4, 0.03 vistas/h (0.06× la media), 4.5 % visto, 0.0 comentarios de media · N pequeño (<8)
- ambito = dinero_de_casa: N=9, 0.03 vistas/h (0.06× la media), 7.6 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 29.92/h · «CUANDO LLEVAS TRECE DÍAS PROBANDO LO QUE» 3.38/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-3.5-flash con los números reales)
### POR QUÉ
* **Éxito de la burocracia y las compras en YouTube**: Hipótesis: Las tramas sobre `salud_y_citas` ($N=3$, VPH 28.64) y `compras` ($N=4$, VPH 21.91) triunfan porque el público conecta con la frustración de los trámites y el consumo cotidiano.
* **Eficacia del gancho directo en TikTok**: Hipótesis: El ámbito `compras` destaca en TikTok ($N=4$, VPH 8.33, % visto 4.9%) impulsado por ganchos de `afirmacion_imposible` ($N=11$, VPH 3.01, % visto 2.5%), como en el vídeo 546 (VPH 29.92), al atrapar la atención de forma inmediata.
* **Rechazo absoluto al contenido promocional**: Hipótesis: El tipo `promo_o_otro` cae estrepitosamente en YouTube ($N=21$, VPH 0.13) e Instagram ($N=2$, VPH 2.03, muy poco fiable), ya que la audiencia detecta la intención publicitaria y desconecta al instante.
* **Rendimiento óptimo de la duración media en Instagram**: Hipótesis: La franja de `45-60s` rinde por encima del promedio en Instagram ($N=9$, VPH 11.13, % visto 27.5%), ofreciendo el tiempo idóneo para desarrollar el gag sin perder retención.
* **Desconexión con temas domésticos serios en TikTok**: Hipótesis: El ámbito `dinero_de_casa` se hunde en TikTok ($N=9$, VPH 0.03, % visto 7.6%), posiblemente porque el usuario de esta red busca un humor más ligero y evita tramas sobre gastos del hogar.
* **Impacto del escenario en la interacción**: Hipótesis: Los entornos cotidianos de comunidad como el `portal` ganan tracción en Instagram ($N=2$, VPH 12.96, % visto 36.2%, muy poco fiable), mientras que escenarios como el `bar` no logran arrancar en TikTok ($N=2$, VPH 0.03, % visto 16.6%, muy poco fiable).
---
### RECOMENDACIONES
1. **Escribir más guiones sobre `compras` y trámites (`salud_y_citas`)**: Potencia las historias de desengaños comerciales y líos burocráticos. El ámbito `compras` alcanza un VPH de 21.91 en YouTube ($N=4$) y 8.33 en TikTok ($N=4$), mientras que `salud_y_citas` lidera en YouTube con un VPH de 28.64 ($N=3$).
2. **Eliminar la estructura de guion tipo `promo_o_otro`**: Deja de escribir sketches con tono publicitario explícito. Este formato se hunde a un VPH de 0.13 en YouTube ($N=21$) y 2.03 en Instagram ($N=2$, muy poco fiable). Integra cualquier marca dentro de la ficción y la comedia habitual.
3. **Ajustar la extensión de los sketches a la franja de `45-60s`**: Diseña las tramas para que el metraje final quede en ese intervalo, ya que en Instagram demuestra la mejor consistencia con un VPH de 11.13 y un % visto medio del 27.5% ($N=9$).
4. **Implementar el gancho de `afirmacion_imposible` en las primeras frases**: Arranca los guiones con planteamientos disparatados desde el segundo cero. Esta técnica funciona en TikTok con un VPH de 3.01 ($N=11$) y destaca en el éxito del sketch 577 en Instagram (VPH 46.9, % visto 32.0%).
5. **Reducir las tramas sobre `dinero_de_casa` para TikTok**: Evita escribir conflictos centrados puramente en gastos del hogar para esta red, donde el ámbito cae a un VPH de 0.03 ($N=9$). En su lugar, traslada la comedia a espacios como el `portal` ($N=2$, VPH 12.96 en Instagram, muy poco fiable).
