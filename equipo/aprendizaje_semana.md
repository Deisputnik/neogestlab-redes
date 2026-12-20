# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 20/12/2026 12:54 UTC · 228 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (30 piezas, estadisticas.json de 2026-12-20T10:57:21+00:00) · youtube: ok Data API (163 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.upload); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (158 de 165 posts unidos a piezas)

## Instagram · N=28 · media 2.68 vistas/h · 22.0 % visto de media
Ganadores (rasgo → vistas/h):
- franja_duracion = <45s: N=3, 5.76 vistas/h (2.15× la media), 41.8 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = felipe: N=4, 4.8 vistas/h (1.8× la media), 25.9 % visto, 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = afirmacion_imposible: N=4, 4.76 vistas/h (1.78× la media), 19.2 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=4, 0.3 vistas/h (0.11× la media), 0.0 comentarios de media · N pequeño (<8)
- protagonista = conchaqueton: N=3, 1.61 vistas/h (0.6× la media), 20.2 % visto, 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = amenaza_con_plazo: N=3, 1.81 vistas/h (0.68× la media), 24.1 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO JUGÁIS UN DÉCIMO A MEDIAS SIN PAP» 8.85/h · «CUANDO TE REBAJAN ALGO QUE AYER COSTABA » 6.04/h
Peores piezas: «Hablas. Tu secretario organiza el día.» 0.17/h · «¿Cuántos días le quedan al seguro de tu » 0.28/h

## Youtube · N=161 · media 2.77 vistas/h
Ganadores (rasgo → vistas/h):
- franja_duracion = <45s: N=2, 20.43 vistas/h (7.37× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- capitulo = 20: N=2, 20.23 vistas/h (7.3× la media), 1.0 comentarios de media · muy poco fiable (N<3)
- escenario = pasillo3d: N=2, 13.67 vistas/h (4.93× la media), 0.0 comentarios de media · muy poco fiable (N<3)
Perdedores:
- tipo = promo_o_otro: N=28, 0.11 vistas/h (0.04× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.14 vistas/h (0.05× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.24 vistas/h (0.09× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO JUGÁIS UN DÉCIMO A MEDIAS SIN PAP» 37.68/h · «CUANDO ALQUILAS EL SOFÁ POR HORAS» 27.68/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=156 · media 0.21 vistas/h · 5.8 % visto de media
Ganadores (rasgo → vistas/h):
- coletilla = False: N=8, 0.84 vistas/h (3.94× la media), 15.9 % visto, 0.0 comentarios de media · N aceptable
- gancho_tipo = afirmacion_imposible: N=16, 0.61 vistas/h (2.88× la media), 5.5 % visto, 0.0 comentarios de media · N aceptable
- escenario = cocina3d: N=13, 0.55 vistas/h (2.62× la media), 12.5 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = terraza: N=2, 0.01 vistas/h (0.04× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- protagonista = felipe: N=9, 0.05 vistas/h (0.24× la media), 1.2 % visto, 0.0 comentarios de media · N aceptable
- protagonista = conchaqueton: N=4, 0.06 vistas/h (0.3× la media), 1.6 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 6.61/h · «EL TEFLÓN NACIÓ EN UN BOTE DE GAS VACÍO» 2.45/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-flash-latest con los números reales)
### POR QUÉ
* **Hipótesis en Instagram (N=28):** Los guiones con tramas cortas de duración <45s (n=3, vph=5.76) y centrados en Sindy (n=8, vph=4.35) enganchan mejor que la media (2.68 vph) probablemente porque favorecen un ritmo cómico directo y mayor retención (41.8% visto en <45s).
* **Hipótesis en Instagram (N=28):** Las piezas de tipo promo_o_otro (n=4, vph=0.3) y los arranques con amenaza_con_plazo (n=3, vph=1.81) pierden tracción frente a la media (2.68 vph) porque el público de humor de barrio rechaza el tono corporativo o la urgencia artificial.
* **Hipótesis en YouTube (N=161):** Los sketches protagonizados por Conchaquetón (n=4, vph=8.03) y los vídeos <45s (n=2, vph=20.43, dato muy poco fiable por N<3) superan con creces la media de la red (2.77 vph) probablemente porque la comedia concentrada y visual funciona mejor en el feed de Shorts.
* **Hipótesis en YouTube (N=161):** El contenido de tipo promo_o_otro (n=28, vph=0.11) y el escenario salon (n=11, vph=0.24) lastran las cifras frente a la media (2.77 vph) posiblemente debido a la falta de dinamismo visual y al desinterés por mensajes comerciales.
* **Hipótesis en TikTok (N=156):** Los vídeos sin coletilla fija (coletilla False: n=8, vph=0.84), con gancho de afirmación_imposible (n=16, vph=0.61) y con Rosa (n=22, vph=0.55) multiplican la media de la red (0.21 vph) probablemente porque atrapan el scroll inmediato sin fórmulas repetitivas al final.
* **Hipótesis en TikTok (N=156):** Los personajes Felipe (n=9, vph=0.05) y Conchaquetón (n=4, vph=0.06), junto con el escenario terraza (n=2, vph=0.01, dato muy poco fiable por N<3), quedan muy por debajo de la media (0.21 vph) posiblemente por no encajar con los códigos de humor rápido que busca la audiencia de esta plataforma.
---
### RECOMENDACIONES
1. **Escribir ganchos basados en «afirmación imposible»:** Abrir los guiones con declaraciones absurdas o disparatadas, ya que este recurso sobresale tanto en TikTok (n=16, vph=0.61 frente a la media de 0.21) como en Instagram (n=4, vph=4.76 frente a la media de 2.68).
2. **Priorizar a Sindy como personaje central:** Aumentar los guiones protagonizados por Sindy, dado que ofrece resultados consistentes en Instagram (n=8, vph=4.35) y protagoniza el mejor título cruzado en Instagram y YouTube («CUANDO JUGÁIS UN DÉCIMO A MEDIAS SIN PAPELES», con 8.85 vph y 37.68 vph respectivamente).
3. **Eliminar completamente los textos y sketches promocionales:** Dejar de redactar piezas clasificadas como «promo_o_otro», ya que se hunden de forma crítica en YouTube (n=28, vph=0.11 frente a media de 2.77) y en Instagram (n=4, vph=0.3 frente a media de 2.68).
4. **Suprimir las coletillas finales en los remates de TikTok:** Prescindir de frases hechas o coletillas de cierre en los diálogos orientados a TikTok, ya que la ausencia de coletilla (coletilla False) eleva el rendimiento a 0.84 vph y un 15.9% de porcentaje visto (n=8).
5. **Segmentar los personajes según la plataforma:** Escribir más tramas de Rosa para TikTok (n=22, vph=0.55) y reducir allí a Felipe (n=9, vph=0.05) y Conchaquetón (n=4, vph=0.06); en cambio, reservar a Conchaquetón para tramas de YouTube, donde rinde notablemente mejor (n=4, vph=8.03).
