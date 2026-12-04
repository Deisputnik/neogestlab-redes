# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 04/12/2026 15:25 UTC · 114 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (29 piezas, estadisticas.json de 2026-12-04T14:10:46+00:00) · youtube: ok Data API (73 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (71 de 76 posts unidos a piezas)

## Instagram · N=26 · media 3.66 vistas/h · 28.0 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = barrio: N=2, 11.6 vistas/h (3.16× la media), 22.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- protagonista = sindy: N=4, 7.36 vistas/h (2.01× la media), 38.8 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = sindy: N=4, 7.36 vistas/h (2.01× la media), 38.8 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=2, 0.2 vistas/h (0.06× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- gancho_tipo = afirmacion_imposible: N=2, 0.85 vistas/h (0.23× la media), 12.2 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- nombre_completo_dicho = conchaqueton: N=2, 1.16 vistas/h (0.32× la media), 21.8 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Mejores piezas: «La respuesta de Neo: «Hacer deberes ajen» 22.5/h · «EL VECINO QUE TALADRA A TODAS HORAS» 21.64/h
Peores piezas: «¿Otra llamada solo para preguntar el hor» 0.12/h · «Rosa ficha el domingo por dos personas y» 0.14/h

## Youtube · N=70 · media 3.41 vistas/h
Ganadores (rasgo → vistas/h):
- escenario = cocina2: N=3, 21.98 vistas/h (6.44× la media), 0.67 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = rosa: N=2, 20.48 vistas/h (6.0× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = casa: N=4, 19.38 vistas/h (5.68× la media), 0.5 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=17, 0.1 vistas/h (0.03× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.3 vistas/h (0.09× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.65 vistas/h (0.19× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «Así empieza: cuando el cuñado ayuda con » 51.28/h · «CUANDO SOLO HAY SALSAS EN LA NEVERA» 35.05/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=71 · media 0.43 vistas/h · 3.7 % visto de media
Ganadores (rasgo → vistas/h):
- escenario = cocina2: N=3, 1.29 vistas/h (3.01× la media), 16.3 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = felipe: N=3, 1.26 vistas/h (2.95× la media), 9.4 % visto, 0.0 comentarios de media · N pequeño (<8)
- ambito = casa: N=4, 1.26 vistas/h (2.93× la media), 11.8 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- protagonista = felipe: N=3, 0.13 vistas/h (0.3× la media), 3.0 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = conchaqueton: N=2, 0.23 vistas/h (0.53× la media), 9.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = dinero_de_casa: N=2, 0.23 vistas/h (0.53× la media), 9.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Mejores piezas: «Así empieza: cuando el cuñado ayuda con » 2.65/h · «CUANDO ORGANIZAN UN BOTE PARA UN REGALO» 2.34/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «La respuesta de Neo: «Quien busca señal » 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-3.5-flash con los números reales)
### POR QUÉ
* **Hipótesis para Instagram:** Los ganchos de tipo `pregunta_abierta` ($N=4$, VPH de 7.1 y 41.1% visto medio) y el uso de `sindy` como protagonista ($N=4$, VPH de 7.36 y 38.8% visto medio) enganchan mejor que la media de la red (VPH 3.66). Por contra, la `afirmacion_imposible` ($N=2$, VPH de 0.85, muestra **muy poco fiable**) frena la retención (12.2% visto medio).
* **Hipótesis sobre la temática de barrio vs. dinero de casa:** El contenido ambientado en `barrio` destaca en Instagram con un VPH de 11.6 ($N=2$, muestra **muy poco fiable**), mientras que el ámbito `dinero_de_casa` no conecta, rindiendo flojo en Instagram (VPH de 1.16, $N=2$, muestra **muy poco fiable**) y en TikTok (VPH de 0.23, $N=2$, muestra **muy poco fiable**).
* **Hipótesis para YouTube sobre contenidos promocionales:** Las piezas clasificadas como `promo_o_otro` hunden el rendimiento con un VPH de 0.1 ($N=17$), situándose lejísimos del VPH medio de la red (3.41), probablemente porque el espectador detecta la intención comercial y abandona el vídeo.
* **Hipótesis sobre la localización del sketch:** El escenario `cocina2` potencia el rendimiento al ubicarse por encima de las medias en YouTube (VPH de 21.98, $N=3$) y en TikTok (VPH de 1.29 y 16.3% visto medio, $N=3$). En cambio, el `salon` resulta aburrido visualmente o lento, cayendo en YouTube (VPH de 0.65, $N=11$) y en TikTok (VPH de 0.27, $N=8$).
* **Hipótesis para YouTube sobre personajes:** Nombrar explícitamente a `rosa` ($N=2$, VPH de 20.48, muestra **muy poco fiable**) o a `felipe` ($N=3$, VPH de 18.59) dispara las vistas por hora, lo que sugiere que la audiencia reconoce y busca estos nombres específicos en el título o diálogo.
* **Hipótesis para TikTok sobre la construcción del personaje:** El ámbito `casa` funciona bien de forma general ($N=4$, VPH de 1.26 y 11.8% visto medio), pero dar el rol de protagonista principal a `felipe` reduce la efectividad ($N=3$, VPH de 0.13 y 3.0% visto medio), indicando que su personaje rinde mejor como secundario o mencionado.
---
### RECOMENDACIONES
1. **Escribir más ganchos de `pregunta_abierta` y dar más peso a `sindy`:** Potenciar preguntas directas al espectador al inicio de los vídeos para replicar el 41.1% de pct_visto y 7.1 de VPH en Instagram ($N=4$), usando a Sindy como figura principal para superar el VPH medio de 3.66 de esta plataforma.
2. **Eliminar los guiones de tipo `promo_o_otro` y desechar la `afirmacion_imposible`:** Reducir a cero las temáticas promocionales explícitas, ya que penalizan severamente en YouTube cayendo a un VPH de 0.1 ($N=17$). Asimismo, evitar ganchos basados en afirmaciones imposibles por su bajo VPH de 0.85 en Instagram ($N=2$, **muy poco fiable**).
3. **Mover las escenas del `salon` a la `cocina2`:** Rediseñar las situaciones cotidianas para que transcurran en la cocina. La locación `cocina2` logra 21.98 de VPH en YouTube ($N=3$) y 1.29 de VPH en TikTok ($N=3$), superando ampliamente los pobres resultados del `salon` en YouTube (0.65 VPH, $N=11$) y TikTok (0.27 VPH, $N=8$).
4. **Focalizar las tramas en los ámbitos `casa` y `barrio`, descartando `dinero_de_casa`:** Escribir situaciones centradas en la vida del hogar y la comunidad de vecinos. El ámbito `casa` consigue 19.38 de VPH en YouTube ($N=4$) y 1.26 en TikTok ($N=4$), mientras que las tramas sobre finanzas domésticas (`dinero_de_casa`) se quedan en 1.16 de VPH en Instagram ($N=2$, **muy poco fiable**) y 0.23 en TikTok ($N=2$, **muy poco fiable**).
5. **Mencionar a `felipe` en los diálogos pero no darle el foco de protagonista en TikTok:** Utilizar la mención del nombre completo de Felipe en los diálogos para aprovechar su buen arrastre en YouTube (18.59 de VPH, $N=3$), pero evitar construir el sketch en TikTok teniéndole a él como protagonista único, donde cae a 0.13 de VPH ($N=3$).
