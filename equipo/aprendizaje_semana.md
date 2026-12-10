# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 10/12/2026 18:10 UTC · 157 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (28 piezas, estadisticas.json de 2026-12-10T15:12:14+00:00) · youtube: ok Data API (108 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (107 de 113 posts unidos a piezas)

## Instagram · N=27 · media 2.95 vistas/h · 19.4 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = casa: N=3, 8.23 vistas/h (2.79× la media), 21.9 % visto, 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = afirmacion_imposible: N=5, 5.47 vistas/h (1.86× la media), 19.9 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = conchaqueton: N=2, 5.16 vistas/h (1.75× la media), 19.5 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Perdedores:
- tipo = promo_o_otro: N=3, 1.34 vistas/h (0.46× la media), 0.0 comentarios de media · N pequeño (<8)
- ambito = ocio_y_viajes: N=2, 1.67 vistas/h (0.57× la media), 16.8 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = terraza: N=2, 1.74 vistas/h (0.59× la media), 17.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Mejores piezas: «CUANDO TE ESCRIBE UN HIJO QUE NO TIENES» 17.18/h · «CUANDO EL DÉCIMO COMPARTIDO ENTRA EN LA » 5.16/h
Peores piezas: «Un secretario que te escucha.» 0.74/h · «Domingo por la noche. Tú, haciendo factu» 1.1/h

## Youtube · N=106 · media 4.56 vistas/h
Ganadores (rasgo → vistas/h):
- ambito = casa: N=7, 18.65 vistas/h (4.09× la media), 1.14 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = rosa: N=12, 16.78 vistas/h (3.68× la media), 0.33 comentarios de media · N aceptable
- escenario = cocina3d: N=4, 16.14 vistas/h (3.54× la media), 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=22, 0.13 vistas/h (0.03× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.21 vistas/h (0.05× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.39 vistas/h (0.08× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO COMPARTES PISO A LOS CUARENTA Y T» 68.24/h · «CUANDO TU JEFA FICHA Y TE EMBARGA EL ALM» 33.45/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=106 · media 0.43 vistas/h · 4.7 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = compras: N=4, 5.19 vistas/h (12.15× la media), 4.8 % visto, 0.0 comentarios de media · N pequeño (<8)
- coletilla = False: N=8, 2.49 vistas/h (5.82× la media), 17.0 % visto, 0.0 comentarios de media · N aceptable
- nombre_completo_dicho = rosa: N=12, 2.09 vistas/h (4.89× la media), 10.8 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = salon3d: N=4, 0.02 vistas/h (0.04× la media), 12.5 % visto, 0.0 comentarios de media · N pequeño (<8)
- escenario = bar: N=2, 0.02 vistas/h (0.04× la media), 16.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = terraza: N=2, 0.03 vistas/h (0.06× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 19.62/h · «CUANDO EL DÉCIMO COMPARTIDO ENTRA EN LA » 2.68/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-3.5-flash con los números reales)
### POR QUÉ
* **Instagram (Ganadores):** Hipótesis: Los contenidos ambientados en «casa» (VPH 8,23; $N=3$) y con una duración de «45-60s» (VPH 4,96; % visto 24,0%; $N=9$) enganchan mejor a la audiencia al reflejar cotidianidad en un formato con tiempo suficiente para desarrollar la gracia.
* **Instagram (Perdedores):** Hipótesis: El contenido tipo «promo_o_otro» (VPH 1,34; $N=3$) y los escenarios como «terraza» (VPH 1,74; $N=2$, muy poco fiable) desconectan al usuario al percibirse como publicidad o perder cercanía.
* **YouTube (Ganadores):** Hipótesis: Las temáticas de «casa» (VPH 18,65; $N=7$) y la presencia de «rosa» (VPH 16,78; $N=12$) funcionan como motor de atracción, probablemente por generar mayor empatía y recurrencia en búsquedas/recomendaciones.
* **YouTube (Perdedores):** Hipótesis: La audiencia rechaza de plano el contenido de «promo_o_otro» (VPH 0,13; $N=22$) y los Sketches en «salon» (VPH 0,39; $N=11$), posiblemente por falta de dinamismo visual.
* **TikTok (Ganadores):** Hipótesis: La temática «compras» (VPH 5,19; $N=4$) y los ganchos de «afirmacion_imposible» (VPH 1,97; $N=12$) retienen mejor el scroll rápido al apelar a absurdos de consumo inmediato.
* **TikTok (Perdedores):** Hipótesis: El personaje «felipe» (VPH 0,04; $N=5$) y los escenarios como «bar» (VPH 0,02; $N=2$, muy poco fiable) pierden tracción rápidamente por no generar interés visual ni cómico en los primeros segundos.
---
### RECOMENDACIONES
1. **Escribir más situaciones de «casa» y «compras»:** Centrar las tramas en el entorno doméstico («casa»: VPH 8,23 en Instagram con $N=3$; VPH 18,65 en YouTube con $N=7$) y en anécdotas de consumo («compras»: VPH 5,19 en TikTok con $N=4$).
2. **Priorizar a «rosa» y «conchaqueton», y reducir la presencia de «felipe»:** Dar más peso en los guiones a personajes con alto rendimiento como «rosa» (VPH 16,78 en YouTube con $N=12$; VPH 2,09 en TikTok con $N=12$) y «conchaqueton» (VPH 13,92 en YouTube con $N=6$; VPH 5,16 en Instagram con $N=2$, muy poco fiable), reduciendo la cuota del personaje «felipe» (VPH 0,04 en TikTok con $N=5$).
3. **Apostar por el gancho de «afirmacion_imposible» y «pregunta_abierta»:** Abrir los sketches con frases rotundas o absurdas («afirmacion_imposible»: VPH 5,47 en Instagram con $N=5$; VPH 1,97 en TikTok con $N=12$) o preguntas planteadas al espectador, fórmula presente en los mejores vídeos como el slug `586_jambo_inquilino_del_pasillo` (VPH 68,24 en YouTube).
4. **Mantener la duración de los sketches entre 45 y 60 segundos y eliminar el tono corporativo:** Estructurar las historias para la franja de «45-60s» (VPH 4,96 y 24,0% visto medio en Instagram con $N=9$) y suprimir por completo los guiones enfocados a «promo_o_otro», que se desploman a VPH 0,13 en YouTube ($N=22$) y VPH 1,34 en Instagram ($N=3$).
5. **Reemplazar el escenario «salon» por «cocina3d»:** Trasladar la acción fuera del «salon» (VPH 0,39 en YouTube con $N=11$) e integrar más escenas en «cocina3d» (VPH 16,14 en YouTube con $N=4$), evitando también la «terraza» (VPH 1,74 en Instagram con $N=2$, muy poco fiable; VPH 0,03 en TikTok con $N=2$, muy poco fiable).
