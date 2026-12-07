# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 07/12/2026 12:09 UTC · 142 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (27 piezas, estadisticas.json de 2026-12-07T11:12:09+00:00) · youtube: ok Data API (93 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (92 de 98 posts unidos a piezas)

## Instagram · N=23 · media 6.89 vistas/h · 22.4 % visto de media
Ganadores (rasgo → vistas/h):
- protagonista = rosa: N=2, 18.1 vistas/h (2.63× la media), 34.2 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = portal: N=2, 17.87 vistas/h (2.59× la media), 36.8 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = barrio: N=3, 14.76 vistas/h (2.14× la media), 32.0 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=3, 1.38 vistas/h (0.2× la media), 0.0 comentarios de media · N pequeño (<8)
- ambito = compras: N=3, 3.76 vistas/h (0.55× la media), 19.3 % visto, 0.0 comentarios de media · N pequeño (<8)
- escenario = salon3d: N=2, 3.99 vistas/h (0.58× la media), 17.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Mejores piezas: «CUANDO EL VECINO TE PIDE LA CLAVE DEL WI» 32.97/h · «Cuando dicen de dividir la cuenta igual» 16.14/h
Peores piezas: «El catálogo nuevo llegó en PDF. Otra vez» 0.62/h · «¿Tu patinete eléctrico está en regla?» 0.66/h

## Youtube · N=90 · media 6.38 vistas/h
Ganadores (rasgo → vistas/h):
- escenario = terraza: N=2, 61.75 vistas/h (9.68× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = ocio_y_viajes: N=3, 33.07 vistas/h (5.18× la media), 0.0 comentarios de media · N pequeño (<8)
- franja_duracion = >60s: N=9, 32.15 vistas/h (5.04× la media), 0.22 comentarios de media · N aceptable
Perdedores:
- tipo = promo_o_otro: N=20, 0.2 vistas/h (0.03× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.25 vistas/h (0.04× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.49 vistas/h (0.08× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO BUSCAS PISO Y TE OFRECEN UN BALCÓ» 71.14/h · «CUANDO TU CUÑADO SE SABE TODAS LAS MULTA» 52.36/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=91 · media 0.6 vistas/h · 4.7 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = compras: N=3, 12.27 vistas/h (20.49× la media), 1.0 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = rosa: N=7, 5.47 vistas/h (9.13× la media), 13.9 % visto, 0.0 comentarios de media · N pequeño (<8)
- coletilla = False: N=8, 4.75 vistas/h (7.93× la media), 17.0 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = salon3d: N=2, 0.02 vistas/h (0.03× la media), 25.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = dinero_de_casa: N=8, 0.04 vistas/h (0.06× la media), 8.5 % visto, 0.0 comentarios de media · N aceptable
- nombre_completo_dicho = conchaqueton: N=4, 0.05 vistas/h (0.08× la media), 4.5 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 36.82/h · «CUANDO LA BODA ES EN OTRA PROVINCIA» 0.93/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «La respuesta de Neo: «Quien busca señal » 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-3.5-flash con los números reales)
### POR QUÉ (Causas probables)
* **Instagram (Hipótesis)**: Los sketches ambientados en el ámbito «barrio» (N=3, VPH 14.76) y los ganchos de «pregunta_abierta» (N=5, VPH 10.2) funcionan mejor porque apelan al humor de convivencia cotidiano de la red. Por el contrario, el contenido de tipo «promo_o_otro» (N=3, VPH 1.38) o situado en el «salon3d» (N=2, VPH 3.99, muy poco fiable) pierde tracción al percibirse como comercial o artificial. El pico del personaje «rosa» (N=2, VPH 18.1, muy poco fiable) y el escenario «portal» (N=2, VPH 17.87, muy poco fiable) son datos muy poco fiables por la baja muestra.
* **YouTube (Hipótesis)**: El público premia guiones más desarrollados en la franja de duración «>60s» (N=9, VPH 32.15 vs. media de 6.38) y temáticas de «ocio_y_viajes» (N=3, VPH 33.07). Sin embargo, el contenido de tipo «promo_o_otro» cae drásticamente (N=20, VPH 0.2), al igual que los vídeos ambientados en el «salon» (N=11, VPH 0.49), posiblemente por falta de dinamismo visual. El dato del escenario «terraza» (N=2, VPH 61.75, muy poco fiable) es muy poco fiable por su muestra reducida.
* **TikTok (Hipótesis)**: La audiencia reacciona con fuerza ante situaciones absurdas de consumo en el ámbito «compras» (N=3, VPH 12.27) y ganchos de «afirmacion_imposible» (N=10, VPH 3.81). En cambio, los temas sobre «dinero_de_casa» (N=8, VPH 0.04) o el escenario «salon3d» (N=2, VPH 0.02, muy poco fiable) fracasan por resultar áridos o poco estimulantes visualmente.
---
### RECOMENDACIONES PARA EL GUIONISTA
1. **Eliminar completamente los sketches promocionales o corporativos**: Dejar de escribir tramas etiquetadas como «promo_o_otro», ya que se hunden en YouTube (N=20, VPH 0.2) y rinden muy por debajo de la media en Instagram (N=3, VPH 1.38).
2. **Priorizar los ámbitos de «ocio_y_viajes», «barrio» y «compras»**: Escribir más situaciones sobre líos del vecindario para Instagram («barrio», N=3, VPH 14.76), anécdotas de escapadas/comidas para YouTube («ocio_y_viajes», N=3, VPH 33.07) y chollos o devoluciones para TikTok («compras», N=3, VPH 12.27). Reducir las tramas sobre «dinero_de_casa» en TikTok (N=8, VPH 0.04).
3. **Escribir guiones de más de 60 segundos para YouTube**: Ampliar el desarrollo de las tramas y chistes para superar el minuto (franja «>60s», N=9, VPH 32.15), evitando cortar el ritmo con coletillas finales, ya que la ausencia de coletilla favorece el rendimiento en YouTube (N=8, VPH 31.4) y TikTok (N=8, VPH 4.75).
4. **Utilizar ganchos iniciales de «pregunta_abierta» y «afirmacion_imposible»**: Abrir los primeros segundos del vídeo cuestionando al espectador en Instagram («pregunta_abierta», N=5, VPH 10.2) o con premisas descabelladas en TikTok («afirmacion_imposible», N=10, VPH 3.81).
5. **Dar más peso al personaje de Rosa y reducir la presencia central de Felipe**: Desarrollar más diálogos para Rosa (mencionada con VPH 5.47 en TikTok, N=7) y reducir los sketches donde el peso o protagonismo recaiga en Felipe (N=4, VPH 0.06 en TikTok; N=5, VPH 5.33 en Instagram).
