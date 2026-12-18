# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 18/12/2026 10:11 UTC · 213 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (30 piezas, estadisticas.json de 2026-12-18T06:11:49+00:00) · youtube: ok Data API (153 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.force-ssl); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (149 de 156 posts unidos a piezas)

## Instagram · N=30 · media 2.74 vistas/h · 20.3 % visto de media
Ganadores (rasgo → vistas/h):
- escenario = salon2: N=3, 6.1 vistas/h (2.23× la media), 16.4 % visto, 0.0 comentarios de media · N pequeño (<8)
- protagonista = felipe: N=2, 5.17 vistas/h (1.89× la media), 15.3 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- protagonista = conchaqueton: N=4, 4.7 vistas/h (1.72× la media), 19.3 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=3, 0.61 vistas/h (0.22× la media), 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = afirmacion_imposible: N=2, 1.23 vistas/h (0.45× la media), 14.9 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = casa: N=2, 1.34 vistas/h (0.49× la media), 16.9 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Mejores piezas: «CUANDO DEJAS LA DERRAMA PARA LA SEMANA Q» 8.88/h · «CUANDO COMPRAS UN TRASTO QUE NO VAS A US» 7.23/h
Peores piezas: «Hablas. Tu secretario organiza el día.» 0.33/h · «¿Cuántos días le quedan al seguro de tu » 0.49/h

## Youtube · N=152 · media 3.86 vistas/h
Ganadores (rasgo → vistas/h):
- protagonista = conchaqueton: N=4, 24.03 vistas/h (6.23× la media), 0.0 comentarios de media · N pequeño (<8)
- ambito = compras: N=16, 11.73 vistas/h (3.04× la media), 0.0 comentarios de media · N aceptable
- nombre_completo_dicho = conchaqueton: N=14, 9.79 vistas/h (2.54× la media), 0.0 comentarios de media · N aceptable
Perdedores:
- tipo = promo_o_otro: N=27, 0.08 vistas/h (0.02× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.15 vistas/h (0.04× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.26 vistas/h (0.07× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO DICES QUE SÍ A TODO POR TELÉFONO» 61.18/h · «CUANDO DEJAS LAS CARTAS PARA LA SEMANA Q» 48.32/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=148 · media 0.22 vistas/h · 5.6 % visto de media
Ganadores (rasgo → vistas/h):
- coletilla = False: N=8, 0.98 vistas/h (4.52× la media), 15.9 % visto, 0.0 comentarios de media · N aceptable
- ambito = compras: N=16, 0.66 vistas/h (3.05× la media), 11.3 % visto, 0.0 comentarios de media · N aceptable
- gancho_tipo = afirmacion_imposible: N=14, 0.65 vistas/h (3.03× la media), 6.3 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = terraza: N=2, 0.01 vistas/h (0.04× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- protagonista = felipe: N=9, 0.07 vistas/h (0.3× la media), 1.2 % visto, 0.0 comentarios de media · N aceptable
- protagonista = conchaqueton: N=4, 0.07 vistas/h (0.35× la media), 1.6 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 7.71/h · «Hablas. Tu secretario organiza el día.» 1.79/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-flash-latest con los números reales)
### POR QUÉ
* **YouTube premia a Conchaquetón y el conflicto doméstico**: Es una hipótesis que los arquetipos reconocibles retienen mejor en YouTube; el personaje de Conchaquetón lidera con 24.03 VPH (N=4), apoyado además por menciones explícitas de su nombre completo (9.79 VPH, N=14) y tramas sobre compras (11.73 VPH, N=16) o en «cocina2» (9.76 VPH, N=9).
* **El contenido promocional se hunde en YouTube e Instagram**: Es una hipótesis que la audiencia rechaza de plano el formato corporativo frente a la comedia de barrio pura; la etiqueta «promo_o_otro» cae a 0.08 VPH en YouTube (N=27) y a 0.61 VPH en Instagram (N=3).
* **Instagram favorece la tensión inmediata y a Felipe**: Es una hipótesis que el formato visual de Instagram responde al drama con urgencia, situando el gancho «amenaza_con_plazo» en 4.35 VPH (N=4) y el escenario «salon2» en 6.1 VPH (N=3); además, Felipe marca 5.17 VPH (N=2, muy poco fiable).
* **TikTok premia el absurdo y a Rosa, pero rechaza a Conchaquetón**: Es una hipótesis que el algoritmo de TikTok requiere situaciones cómicas más directas e insólitas; aquí el gancho «afirmación_imposible» logra 0.65 VPH (N=14) y Rosa como protagonista alcanza 0.56 VPH (N=21), mientras Conchaquetón se desploma a 0.07 VPH (N=4).
* **TikTok rinde mejor sin fórmulas repetitivas**: Es una hipótesis que prescindir de cierres fijos mejora la dinámica del vídeo; prescindir de coletilla («coletilla = False») lidera en TikTok con 0.98 VPH y 15.9% visto (N=8), mientras que personajes centrales como Felipe se hunden a 0.07 VPH (N=9).
* **Las tramas de Rosa y ámbito doméstico flojean en Instagram**: Es una hipótesis que las tramas cotidianas genéricas no compiten bien en Instagram, donde Rosa cae a 1.35 VPH (N=2, muy poco fiable), el ámbito «casa» a 1.34 VPH (N=2, muy poco fiable) y el gancho de «afirmación_imposible» se queda en 1.23 VPH (N=2, muy poco fiable).
---
### RECOMENDACIONES
1. **Escribir más tramas de compras y consumo cotidiano para YouTube y TikTok**: Céntrate en guiones sobre gastos absurdos, timos telefónicos o compras online (ámbito «compras»), ya que rinde 11.73 VPH en YouTube (N=16) y 0.66 VPH en TikTok (N=16).
2. **Potenciar y nombrar a Conchaquetón en los guiones pensados para YouTube**: Escribe más situaciones para Conchaquetón y haz que los demás personajes digan su nombre completo en el diálogo, respaldado por los 24.03 VPH como protagonista (N=4) y 9.79 VPH al decir su nombre (N=14).
3. **Escribir ganchos de «afirmación imposible» exclusivos para Rosa en TikTok**: Desarrolla premisas cómicas exageradas e inverosímiles donde Rosa sea el centro; este gancho marca 0.65 VPH (N=14) y Rosa 0.56 VPH (N=21) en dicha plataforma (ejemplo: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TALLA BEBÉ», 7.71 VPH y 2338 vistas).
4. **Abrir las historias de Instagram con «amenaza con plazo»**: En los guiones destinados a Instagram, arranca con una cuenta atrás o peligro inminente (tipo derramas o multas), aprovechando que este gancho alcanza 4.35 VPH y un 22.8% de porcentaje visto medio (N=4).
5. **Eliminar totalmente las coletillas finales y los gags promocionales**: Suprime cualquier coletilla fija al cierre de los guiones en TikTok (donde no llevar coletilla genera 0.98 VPH y 15.9% visto, N=8) y deja de redactar piezas de tipo «promo_o_otro», que fracasan con 0.08 VPH en YouTube (N=27) y 0.61 VPH en Instagram (N=3).
