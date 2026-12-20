# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 20/12/2026 22:53 UTC · 234 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (30 piezas, estadisticas.json de 2026-12-20T17:30:58+00:00) · youtube: ok Data API (167 vídeos) · youtube_analytics: ok (157 vídeos con retención) · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (161 de 168 posts unidos a piezas)

## Instagram · N=29 · media 4.2 vistas/h · 25.6 % visto de media
Ganadores (rasgo → vistas/h):
- franja_duracion = <45s: N=6, 10.07 vistas/h (2.4× la media), 40.6 % visto, 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = pregunta_abierta: N=4, 9.64 vistas/h (2.3× la media), 33.2 % visto, 0.0 comentarios de media · N pequeño (<8)
- ambito = barrio: N=5, 9.1 vistas/h (2.17× la media), 24.4 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=3, 0.27 vistas/h (0.06× la media), 0.0 comentarios de media · N pequeño (<8)
- protagonista = conchaqueton: N=3, 1.42 vistas/h (0.34× la media), 20.2 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = conchaqueton: N=4, 1.86 vistas/h (0.44× la media), 20.2 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO EN TU BLOQUE PONEN UN PISO TURÍST» 18.28/h · «CUANDO COMPARTES EL DÉCIMO SIN FOTO NI F» 16.7/h
Peores piezas: «Hablas. Tu secretario organiza el día.» 0.15/h · «¿Y si te saltas un número de factura?» 0.28/h

## Youtube · N=165 · media 3.59 vistas/h · 36.3 % visto de media
Ganadores (rasgo → vistas/h):
- capitulo = 23: N=2, 44.61 vistas/h (12.41× la media), 19.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- franja_duracion = <45s: N=3, 38.74 vistas/h (10.78× la media), 61.0 % visto, 0.0 comentarios de media · N pequeño (<8)
- capitulo = 20: N=2, 14.37 vistas/h (4.0× la media), 27.3 % visto, 1.0 comentarios de media · muy poco fiable (N<3)
Perdedores:
- tipo = promo_o_otro: N=28, 0.1 vistas/h (0.03× la media), 31.3 % visto, 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.14 vistas/h (0.04× la media), 47.3 % visto, 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.23 vistas/h (0.06× la media), 44.1 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO EN TU BLOQUE PONEN UN PISO TURÍST» 87.55/h · «EL MICROONDAS NACIÓ POR UN CHOCOLATE DER» 48.37/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=159 · media 0.33 vistas/h · 6.4 % visto de media
Ganadores (rasgo → vistas/h):
- protagonista = felipe: N=11, 1.17 vistas/h (3.53× la media), 2.5 % visto, 0.0 comentarios de media · N aceptable
- protagonista = jambo: N=14, 0.92 vistas/h (2.77× la media), 14.4 % visto, 0.0 comentarios de media · N aceptable
- escenario = portal: N=13, 0.86 vistas/h (2.59× la media), 8.5 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = terraza: N=2, 0.01 vistas/h (0.02× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- protagonista = conchaqueton: N=4, 0.06 vistas/h (0.19× la media), 1.6 % visto, 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=8, 0.09 vistas/h (0.28× la media), 0.1 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO TE SUBEN LA TARIFA Y CALLARSE ES » 9.86/h · «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 6.43/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-flash-latest con los números reales)
### POR QUÉ
* **Hipótesis sobre duración breve:** Los formatos de duración «<45s» triunfan tanto en Instagram ($N=6$, 10.07 vph) como en YouTube ($N=3$, 38.74 vph) probablemente porque eliminan tiempos muertos y entregan el remate humorístico antes de que el espectador pierda el interés.
* **Hipótesis sobre el universo temático:** El ámbito de «barrio» supera la media en las tres plataformas (YouTube $N=14$, 12.51 vph; Instagram $N=5$, 9.1 vph; TikTok $N=13$, 0.83 vph) probablemente debido a que los enredos vecinales y cotidianos generan una identificación inmediata con el público.
* **Hipótesis sobre el contenido comercial:** El formato «promo_o_otro» se hunde estrepitosamente en YouTube ($N=28$, 0.1 vph) y en Instagram ($N=3$, 0.27 vph), probablemente porque la audiencia detecta el cambio de tono hacia la venta y rechaza guiones que no son puramente de comedia.
* **Hipótesis sobre personajes protagonistas:** Los personajes «felipe» (TikTok $N=11$, 1.17 vph) y «jambo» (TikTok $N=14$, 0.92 vph) tiran del contenido, probablemente al sostener mejor la comicidad barriobajera, mientras que «conchaqueton» pierde tracción (TikTok $N=4$, 0.06 vph; Instagram $N=3$, 1.42 vph) probablemente por falta de gancho en sus conflictos.
* **Hipótesis sobre la localización:** El escenario «portal» funciona notablemente en TikTok ($N=13$, 0.86 vph) frente al «salon» ($N=8$, 0.09 vph) o la «terraza» ($N=2$, 0.01 vph, dato muy poco fiable), probablemente porque el rellano o entrada potencia visualmente el costumbrismo callejero.
* **Hipótesis sobre ganchos iniciales:** El gancho de tipo «pregunta_abierta» despunta en Instagram ($N=4$, 9.64 vph) probablemente porque apela de forma directa a la vivencia del espectador desde el primer segundo.
---
### RECOMENDACIONES
1. **Escribir más tramas de «barrio» y eliminar guiones de «promo_o_otro»:** Centrar los conflictos en problemas comunitarios reconocibles (como pisos turísticos, derramas o paquetes perdidos, que rinden $12.51$ vph en YouTube con $N=14$ y $9.1$ vph en Instagram con $N=5$) y dejar de escribir sketches de corte publicitario o de gestión, que caen a $0.1$ vph en YouTube ($N=28$).
2. **Ajustar la extensión a guiones de «<45s»:** Recortar diálogos y podar introducciones para que la escena completa se resuelva en menos de 45 segundos, franja que lidera el rendimiento en Instagram ($10.07$ vph, $N=6$) y YouTube ($38.74$ vph, $N=3$).
3. **Priorizar como motores cómicos a Jambo, Felipe y Sindy:** Escribir más réplicas y protagonismo para «felipe» ($1.17$ vph en TikTok, $N=11$) y «jambo» ($0.92$ vph en TikTok, $N=14$), manteniendo a «sindy» como foco de conflictos cotidianos (presente en los tres vídeos con mayor vph de Instagram, llegando a $18.28$ vph).
4. **Reducir drásticamente las tramas centradas en Conchaquetón:** Dejar de plantear a «conchaqueton» como eje del gag o replantear su tono cómico, ya que lastra el rendimiento tanto en TikTok ($0.06$ vph, $N=4$) como en Instagram ($1.42$ vph, $N=3$).
5. **Ubicar la acción en el «portal» y sacar a los personajes del «salon»:** Ambientar los sketches en la entrada de la finca o rellano ($0.86$ vph en TikTok, $N=13$) y evitar situaciones domésticas estáticas de sofá/salón, que caen a $0.23$ vph en YouTube ($N=11$) y $0.09$ vph en TikTok ($N=8$).
