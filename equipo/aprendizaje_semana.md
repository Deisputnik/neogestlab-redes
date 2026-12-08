# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 08/12/2026 16:34 UTC · 150 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (28 piezas, estadisticas.json de 2026-12-08T14:08:56+00:00) · youtube: ok Data API (101 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube.upload); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (100 de 106 posts unidos a piezas)

## Instagram · N=26 · media 7.12 vistas/h · 22.5 % visto de media
Ganadores (rasgo → vistas/h):
- escenario = portal: N=2, 13.65 vistas/h (1.92× la media), 36.2 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = salon2: N=5, 12.53 vistas/h (1.76× la media), 23.4 % visto, 0.0 comentarios de media · N pequeño (<8)
- franja_duracion = 45-60s: N=9, 12.13 vistas/h (1.7× la media), 27.5 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- tipo = promo_o_otro: N=2, 2.18 vistas/h (0.31× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = ocio_y_viajes: N=2, 3.44 vistas/h (0.48× la media), 16.8 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = terraza: N=2, 3.68 vistas/h (0.52× la media), 17.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Mejores piezas: «CUANDO TE ESCRIBE UN HIJO QUE NO TIENES» 51.84/h · «CUANDO EL VECINO TE PIDE LA CLAVE DEL WI» 19.09/h
Peores piezas: «Un secretario que te escucha.» 1.58/h · «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 1.94/h

## Youtube · N=98 · media 5.48 vistas/h
Ganadores (rasgo → vistas/h):
- escenario = cocina3d: N=2, 26.8 vistas/h (4.89× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = compras: N=4, 23.69 vistas/h (4.33× la media), 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = rosa: N=9, 22.21 vistas/h (4.06× la media), 0.22 comentarios de media · N aceptable
Perdedores:
- tipo = promo_o_otro: N=21, 0.13 vistas/h (0.02× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.23 vistas/h (0.04× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.45 vistas/h (0.08× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO TE COBRAN FIANZA POR DORMIR DE PI» 52.56/h · «CUANDO LLEVAS TRECE DÍAS PROBANDO LO QUE» 50.45/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=98 · media 0.56 vistas/h · 4.8 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = compras: N=4, 8.57 vistas/h (15.35× la media), 4.9 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = rosa: N=9, 3.92 vistas/h (7.02× la media), 12.7 % visto, 0.0 comentarios de media · N aceptable
- coletilla = False: N=8, 3.88 vistas/h (6.95× la media), 17.0 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- nombre_completo_dicho = conchaqueton: N=4, 0.04 vistas/h (0.06× la media), 4.5 % visto, 0.0 comentarios de media · N pequeño (<8)
- escenario = bar: N=2, 0.03 vistas/h (0.06× la media), 16.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = dinero_de_casa: N=9, 0.03 vistas/h (0.06× la media), 7.6 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 30.5/h · «CUANDO LLEVAS TRECE DÍAS PROBANDO LO QUE» 3.79/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-3.5-flash con los números reales)
Aquí tienes el análisis estadístico y la propuesta estratégica para la serie *El Jambo que sabe*, basado estrictamente en los datos facilitados.
---
### POR QUÉ (Hipótesis del rendimiento por red)
* **Instagram (N=26, VPH medio: 7,12):** Planteamos la hipótesis de que el público busca situaciones de costumbrismo vecinal en espacios comunes. El escenario "portal" lidera con un VPH de 13,65 y un 36,2% de visto, aunque es un dato muy poco fiable (N=2); mientras que los contenidos tipo "promo_o_otro" caen a un VPH de 2,18, siendo también un dato muy poco fiable (N=2).
* **YouTube - Ganadores (N=98, VPH medio: 5,48):** Planteamos la hipótesis de que las tramas sobre dinámicas de consumo e identidades de personajes recurrentes impulsan el algoritmo. El ámbito "compras" alcanza un VPH de 23,69 (N=4) y mencionar el nombre "rosa" logra un VPH de 22,21 (N=9). El pico en "cocina3d" (VPH 26,8) es muy poco fiable (N=2).
* **YouTube - Perdedores (N=98, VPH medio: 5,48):** Planteamos la hipótesis de que la audiencia penaliza la publicidad directa y los decorados genéricos. El formato "promo_o_otro" colapsa con un VPH de 0,13 (N=21) y el escenario "salon" se queda en un VPH de 0,45 (N=11).
* **TikTok - Ganadores (N=98, VPH medio: 0,56):** Planteamos la hipótesis de que la comedia rápida sobre compras y los ganchos directos destacan en el feed. El ámbito "compras" obtiene un VPH de 8,57 (N=4), el personaje "rosa" un VPH de 3,92 con un 12,7% visto (N=9) y los ganchos de "afirmacion_imposible" registran un VPH de 3,09 (N=11).
* **TikTok - Perdedores (N=98, VPH medio: 0,56):** Planteamos la hipótesis de que la excesiva duración arruina el alcance orgánico. Los vídeos de duración ">60s" caen a un VPH de 0,05 (N=10), y las tramas sobre "dinero_de_casa" apenas consiguen un VPH de 0,03 (N=9). El fracaso en el escenario "bar" (VPH 0,03) es un dato muy poco fiable (N=2).
---
### RECOMENDACIONES (Para el Guionista)
1. **Escribir más tramas enfocadas en el ámbito "compras" (devoluciones, chollos, paquetes).**
   Es el temática estrella tanto en YouTube (VPH 23,69; N=4) como en TikTok (VPH 8,57; N=4 frente al 0,56 medio). Casos como la devolución de ropa o sartenes (slugs `546` y `592`) han demostrado ser los mayores picos de visualizaciones en la serie.
2. **Aumentar el protagonismo y las menciones explícitas al personaje de "rosa".**
   Incluir y nombrar a "rosa" multiplica el rendimiento en YouTube (VPH 22,21; N=9) y en TikTok (VPH 3,92 y 12,7% visto; N=9). Se deben escribir más diálogos donde ella sea el motor del conflicto.
3. **Eliminar los guiones de formato publicitario o corporativo ("promo_o_otro").**
   El contenido promocional cae drásticamente en YouTube (VPH 0,13; N=21) y muestra una caída idéntica en Instagram (VPH 2,18; muy poco fiable por N=2). Si hay patrocinio, debe integrarse de forma invisible dentro de la comedia habitual de barrio.
4. **Acotar la duración de los sketches a la franja de "45-60s" y no superar el minuto.**
   Los guiones que superan el minuto (">60s") fracasan estrepitosamente en TikTok (VPH 0,05; N=10). En cambio, la franja "45-60s" es la más sólida y consistente en Instagram (VPH 12,13; N=9).
5. **Utilizar preferentemente ganchos de "afirmacion_imposible" y reducir los guiones de "dinero_de_casa" para TikTok.**
   Arrancar los vídeos con premisas absurdas ("afirmacion_imposible") funciona de forma óptima en TikTok (VPH 3,09; N=11) y dio el vídeo número 1 en Instagram (slug `577`, VPH 51,84). Asimismo, hay que evitar trasladar tramas de "dinero_de_casa" a TikTok, donde se hunden (VPH 0,03; N=9).
