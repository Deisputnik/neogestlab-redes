# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 20/12/2026 22:48 UTC · 234 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (30 piezas, estadisticas.json de 2026-12-20T17:30:58+00:00) · youtube: ok Data API (167 vídeos) · youtube_analytics: ok (157 vídeos con retención) · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (161 de 168 posts unidos a piezas)

## Instagram · N=29 · media 4.22 vistas/h · 25.6 % visto de media
Ganadores (rasgo → vistas/h):
- franja_duracion = <45s: N=6, 10.13 vistas/h (2.4× la media), 40.6 % visto, 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = pregunta_abierta: N=4, 9.71 vistas/h (2.3× la media), 33.2 % visto, 0.0 comentarios de media · N pequeño (<8)
- ambito = barrio: N=5, 9.17 vistas/h (2.17× la media), 24.4 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=3, 0.27 vistas/h (0.06× la media), 0.0 comentarios de media · N pequeño (<8)
- protagonista = conchaqueton: N=3, 1.42 vistas/h (0.34× la media), 20.2 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = conchaqueton: N=4, 1.87 vistas/h (0.44× la media), 20.2 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO EN TU BLOQUE PONEN UN PISO TURÍST» 18.44/h · «CUANDO COMPARTES EL DÉCIMO SIN FOTO NI F» 16.83/h
Peores piezas: «Hablas. Tu secretario organiza el día.» 0.15/h · «¿Y si te saltas un número de factura?» 0.28/h

## Youtube · N=165 · media 3.61 vistas/h · 36.3 % visto de media
Ganadores (rasgo → vistas/h):
- capitulo = 23: N=2, 44.99 vistas/h (12.48× la media), 19.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- franja_duracion = <45s: N=3, 39.02 vistas/h (10.82× la media), 61.0 % visto, 0.0 comentarios de media · N pequeño (<8)
- capitulo = 20: N=2, 14.4 vistas/h (3.99× la media), 27.3 % visto, 1.0 comentarios de media · muy poco fiable (N<3)
Perdedores:
- tipo = promo_o_otro: N=28, 0.1 vistas/h (0.03× la media), 31.3 % visto, 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.14 vistas/h (0.04× la media), 47.3 % visto, 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.23 vistas/h (0.06× la media), 44.1 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO EN TU BLOQUE PONEN UN PISO TURÍST» 88.31/h · «EL MICROONDAS NACIÓ POR UN CHOCOLATE DER» 48.67/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=159 · media 0.33 vistas/h · 6.4 % visto de media
Ganadores (rasgo → vistas/h):
- protagonista = felipe: N=11, 1.17 vistas/h (3.54× la media), 2.5 % visto, 0.0 comentarios de media · N aceptable
- protagonista = jambo: N=14, 0.93 vistas/h (2.79× la media), 14.4 % visto, 0.0 comentarios de media · N aceptable
- escenario = portal: N=13, 0.86 vistas/h (2.61× la media), 8.5 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = terraza: N=2, 0.01 vistas/h (0.02× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- protagonista = conchaqueton: N=4, 0.06 vistas/h (0.18× la media), 1.6 % visto, 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=8, 0.09 vistas/h (0.28× la media), 0.1 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO TE SUBEN LA TARIFA Y CALLARSE ES » 9.96/h · «EL MICROONDAS NACIÓ POR UN CHOCOLATE DER» 6.43/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-flash-latest con los números reales)
### POR QUÉ
* **Instagram (Duración y ganchos):** Planteamos la hipótesis de que el contenido de duración `<45s` ($N=6$, 10.13 vph y 40.6% visto) y los ganchos de `pregunta_abierta` ($N=4$, 9.71 vph) triunfan frente a la media (4.22 vph) porque atrapan rápido la atención del usuario en el scroll; por contra, el formato `promo_o_otro` ($N=3$, 0.27 vph) se desploma al percibirse como publicidad invasiva.
* **Instagram (Personajes):** La hipótesis es que las tramas donde se menciona o actúa `felipe` ($N=7$, 8.82 vph) conectan mejor con el tono cómico de la audiencia, a diferencia de `conchaqueton` ($N=3$ como protagonista, 1.42 vph; $N=4$ mención de nombre, 1.87 vph), que parece no generar empatía o interés en la red.
* **YouTube (Temática y formato corto):** Como hipótesis, la temática de `barrio` ($N=14$, 12.6 vph frente a la media de 3.61 vph) y la duración `<45s` ($N=3$, 39.02 vph y 61.0% de retención) logran gran tracción porque Shorts premia el conflicto vecinal cotidiano consumido de un tirón. (Nota: los picos de `capitulo` 23 con 44.99 vph y `capitulo` 20 con 14.4 vph tienen ambos $N=2$, dato muy poco fiable).
* **YouTube (Escenarios y venta directa):** La hipótesis de la caída de visitas apunta a que el público rechaza el contenido comercial `promo_o_otro` ($N=28$, 0.1 vph) y se aburre con el estatismo del escenario `salon` ($N=11$, 0.23 vph). (Nota: la mención de `Rosa Melano` con 0.54 vph tiene $N=2$, dato muy poco fiable).
* **TikTok (Fórmula vecinal y personajes clave):** La hipótesis es que el algoritmo premia el costumbrismo reconocible: los protagonistas `felipe` ($N=11$, 1.17 vph) y `jambo` ($N=14$, 0.93 vph), junto al escenario `portal` ($N=13$, 0.86 vph) y el ámbito `barrio` ($N=13$, 0.84 vph), superan holgadamente la media de la red (0.33 vph) gracias a la cercanía de las situaciones.
* **TikTok (Pérdida de dinamismo):** Existe la hipótesis de que las situaciones con el personaje `conchaqueton` ($N=4$, 0.06 vph) o ambientadas en el `salon` ($N=8$, 0.09 vph) fracasan al carecer de la chispa o el impacto visual necesario para retener al usuario. (Nota: los registros de `terraza` con 0.01 vph y `pasillo3d` con 0.1 vph tienen ambos $N=2$, dato muy poco fiable).
---
### RECOMENDACIONES (para el Guionista)
1. **Escribir guiones condensados para no superar los 45 segundos:** Recortar introducciones y acelerar los remates para situar siempre el vídeo en la franja `<45s`, rasgo que alcanza 10.13 vph en Instagram ($N=6$) y 39.02 vph en YouTube ($N=3$).
2. **Priorizar conflictos de «barrio» y ambientarlos en el «portal»:** Escribir más situaciones cotidianas de comunidad de vecinos (ámbito `barrio`: 12.6 vph en YouTube con $N=14$; 0.84 vph en TikTok con $N=13$) y situar la acción en el `portal` (0.86 vph en TikTok con $N=13$), descartando tramas en el `salon` (0.23 vph en YouTube con $N=11$; 0.09 vph en TikTok con $N=8$).
3. **Centrar el protagonismo cómico en «felipe» y «jambo»:** Escribir el peso de los diálogos y los chistes para `felipe` (1.17 vph en TikTok con $N=11$; 8.82 vph en Instagram con $N=7$) y `jambo` (0.93 vph en TikTok con $N=14$), reduciendo o eliminando tramas lideradas por `conchaqueton` (0.06 vph en TikTok con $N=4$; 1.42 vph en Instagram con $N=3$).
4. **Abrir las piezas con ganchos de «pregunta abierta»:** Arrancar el texto con interrogantes directos al espectador (gancho `pregunta_abierta`: 9.71 vph en Instagram con $N=4$), planteando dilemas vecinales inmediatos como los vistos en los mejores vídeos («CUANDO EN TU BLOQUE PONEN UN PISO TURÍSTICO»).
5. **Erradicar los sketches estructurados como cuña publicitaria («promo_o_otro»):** Dejar de redactar guiones de venta explícita o promocionales, ya que hunden el rendimiento a los valores mínimos registrados en las plataformas (0.1 vph en YouTube con $N=28$; 0.27 vph en Instagram con $N=3$).
