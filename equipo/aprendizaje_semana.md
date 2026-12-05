# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 05/12/2026 11:51 UTC · 121 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (29 piezas, estadisticas.json de 2026-12-05T06:08:48+00:00) · youtube: ok Data API (79 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.upload); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (78 de 84 posts unidos a piezas)

## Instagram · N=29 · media 2.56 vistas/h · 26.4 % visto de media
Ganadores (rasgo → vistas/h):
- gancho_tipo = amenaza_con_plazo: N=2, 3.76 vistas/h (1.47× la media), 20.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = barrio: N=2, 3.3 vistas/h (1.29× la media), 22.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- gancho_tipo = afirmacion_imposible: N=2, 3.23 vistas/h (1.26× la media), 13.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Perdedores:
- tipo = promo_o_otro: N=2, 0.78 vistas/h (0.3× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- franja_duracion = >60s: N=2, 1.05 vistas/h (0.41× la media), 17.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- protagonista = rosa: N=6, 1.72 vistas/h (0.67× la media), 22.7 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «Así empieza: cuando el cuñado arregla la» 6.37/h · «CUANDO COMPARTES EL DÉCIMO SIN FOTO NI F» 5.71/h
Peores piezas: «CUANDO EL CUÑADO ARREGLA LA CISTERNA» 0.3/h · «El catálogo nuevo llegó en PDF. Otra vez» 0.6/h

## Youtube · N=76 · media 4.31 vistas/h
Ganadores (rasgo → vistas/h):
- ambito = dinero_de_casa: N=5, 24.69 vistas/h (5.72× la media), 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = amenaza_con_plazo: N=3, 20.65 vistas/h (4.79× la media), 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = felipe: N=4, 20.38 vistas/h (4.72× la media), 0.5 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=19, 0.27 vistas/h (0.06× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.28 vistas/h (0.07× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.59 vistas/h (0.14× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO COMPARTES EL DÉCIMO SIN FOTO NI F» 46.52/h · «Así empieza: cuando solo hay salsas en l» 46.22/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=77 · media 0.3 vistas/h · 3.3 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = casa: N=4, 0.86 vistas/h (2.84× la media), 11.8 % visto, 0.0 comentarios de media · N pequeño (<8)
- escenario = portal: N=2, 0.85 vistas/h (2.81× la media), 8.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = cocina2: N=3, 0.81 vistas/h (2.69× la media), 16.3 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- ambito = dinero_de_casa: N=5, 0.07 vistas/h (0.22× la media), 3.6 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = conchaqueton: N=3, 0.1 vistas/h (0.32× la media), 6.1 % visto, 0.0 comentarios de media · N pequeño (<8)
- protagonista = felipe: N=3, 0.1 vistas/h (0.35× la media), 3.0 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «Así empieza: cuando el cuñado ayuda con » 1.38/h · «CUANDO ORGANIZAN UN BOTE PARA UN REGALO» 1.32/h
Peores piezas: «El golpe: «¡Te voy a freír esas dichosas» 0.0/h · «La respuesta de Neo: «Hacer deberes ajen» 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-flash-latest con los números reales)
### POR QUÉ
* **Tensión económica cotidiana en YouTube:** Planteamos la hipótesis de que los conflictos de pasta de barrio conectan de inmediato con la audiencia de YouTube por pura identificación; el ámbito «dinero_de_casa» alcanza un VPH de 24,69 frente a la media general de 4,31 (hipótesis con N=5).
* **Ganchos de urgencia:** Existe la hipótesis de que atrapar al espectador con una cuenta atrás o peligro inminente maximiza la retención; el gancho «amenaza_con_plazo» logra 20,65 VPH en YouTube (hipótesis con N=3) y 3,76 VPH en Instagram frente a la media de 2,56 (hipótesis con N=2, dato muy poco fiable).
* **Efectividad del personaje de Sindy:** Se maneja la hipótesis de que el carisma y tono de Sindy conectan mejor en Instagram que los de otros personajes; sus vídeos promedian 3,12 VPH y un 34,0% de porcentaje visto medio (hipótesis con N=6), mientras que los protagonizados por Rosa caen a 1,72 VPH (hipótesis con N=6).
* **Costumbrismo doméstico frente a dinero en TikTok:** Proponemos la hipótesis de que en TikTok funciona mejor la situación doméstica reconocible que el enredo financiero; el ámbito «casa» logra un VPH de 0,86 y 11,8% visto (hipótesis con N=4), mientras que «dinero_de_casa» se desploma a 0,07 VPH (hipótesis con N=5).
* **Pérdida de tracción por exceso de metraje:** La hipótesis es que estirar el sketch diluye el remate y castiga el algoritmo; la franja «>60s» se hunde a 1,05 VPH en Instagram (hipótesis con N=2, dato muy poco fiable) y a 0,18 VPH en TikTok (hipótesis con N=2, dato muy poco fiable).
* **Rechazo a lo corporativo y promocional:** Se sostiene la hipótesis de que romper el pacto de ficción cómica aleja a la audiencia; el contenido clasificado como «promo_o_otro» cae a 0,27 VPH en YouTube (hipótesis con N=19) y a 0,78 VPH en Instagram (hipótesis con N=2, dato muy poco fiable).
---
### RECOMENDACIONES
1. **Escribir más tramas de cuentas y pagos cotidianos pensadas para YouTube:** Explotar situaciones como el décimo compartido, botes comunes o dividir la cuenta a partes iguales, ya que el ámbito «dinero_de_casa» marca un sobresaliente 24,69 VPH en esa plataforma.
2. **Abrir los guiones con fórmulas de «amenaza con plazo»:** Plantear la primera línea de diálogo con una consecuencia negativa inmediata y tiempo límite (tipo «como no pagues antes de las tres...»), recurso que promedia 20,65 VPH en YouTube y 3,76 VPH en Instagram.
3. **Ajustar el ritmo para no superar los 60 segundos:** Concentrar la estructura de planteamiento, nudo y remate en la franja de «45-60s» (que registra 15,2 VPH en YouTube) y cortar escenas accesorias para evitar la franja «>60s», que penaliza con 1,05 VPH en Instagram y 0,18 VPH en TikTok.
4. **Dar más peso de protagonista a Sindy y replantear a Felipe en TikTok:** Priorizar a Sindy como motor cómico de los enredos (3,12 VPH y 34,0% visto en Instagram) y reducir el protagonismo de Felipe en sketches pensados para TikTok, donde este personaje cae a un residual 0,1 VPH.
5. **Diferenciar la temática de TikTok hacia enredos puramente domésticos:** Para los guiones orientados a TikTok, escribir más sobre dinámicas de cocina, nevera vacía o roces de convivencia («casa» logra 0,86 VPH y 11,8% visto) y descartar para esta red los conflictos de «dinero_de_casa» (0,07 VPH).
