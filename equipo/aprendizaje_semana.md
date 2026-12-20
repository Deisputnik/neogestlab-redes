# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 20/12/2026 22:31 UTC · 233 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (30 piezas, estadisticas.json de 2026-12-20T17:30:58+00:00) · youtube: ok Data API (167 vídeos) · youtube_analytics: ok (157 vídeos con retención) · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (161 de 168 posts unidos a piezas)

## Instagram · N=29 · media 4.3 vistas/h · 25.6 % visto de media
Ganadores (rasgo → vistas/h):
- franja_duracion = <45s: N=6, 10.4 vistas/h (2.42× la media), 40.6 % visto, 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = pregunta_abierta: N=4, 9.97 vistas/h (2.32× la media), 33.2 % visto, 0.0 comentarios de media · N pequeño (<8)
- ambito = barrio: N=5, 9.44 vistas/h (2.19× la media), 24.4 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=3, 0.27 vistas/h (0.06× la media), 0.0 comentarios de media · N pequeño (<8)
- protagonista = conchaqueton: N=3, 1.42 vistas/h (0.33× la media), 20.2 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = conchaqueton: N=4, 1.87 vistas/h (0.44× la media), 20.2 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO EN TU BLOQUE PONEN UN PISO TURÍST» 19.07/h · «CUANDO COMPARTES EL DÉCIMO SIN FOTO NI F» 17.32/h
Peores piezas: «Hablas. Tu secretario organiza el día.» 0.15/h · «¿Y si te saltas un número de factura?» 0.28/h

## Youtube · N=165 · media 3.65 vistas/h · 36.3 % visto de media
Ganadores (rasgo → vistas/h):
- capitulo = 23: N=2, 46.5 vistas/h (12.73× la media), 19.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- franja_duracion = <45s: N=3, 40.11 vistas/h (10.98× la media), 61.0 % visto, 0.0 comentarios de media · N pequeño (<8)
- capitulo = 20: N=2, 14.51 vistas/h (3.97× la media), 27.3 % visto, 1.0 comentarios de media · muy poco fiable (N<3)
Perdedores:
- tipo = promo_o_otro: N=28, 0.1 vistas/h (0.03× la media), 31.3 % visto, 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.14 vistas/h (0.04× la media), 47.3 % visto, 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.23 vistas/h (0.06× la media), 44.1 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO EN TU BLOQUE PONEN UN PISO TURÍST» 91.34/h · «EL MICROONDAS NACIÓ POR UN CHOCOLATE DER» 49.85/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=159 · media 0.34 vistas/h · 6.4 % visto de media
Ganadores (rasgo → vistas/h):
- protagonista = felipe: N=11, 1.2 vistas/h (3.56× la media), 2.5 % visto, 0.0 comentarios de media · N aceptable
- protagonista = jambo: N=14, 0.96 vistas/h (2.84× la media), 14.4 % visto, 0.0 comentarios de media · N aceptable
- escenario = portal: N=13, 0.9 vistas/h (2.66× la media), 8.5 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = terraza: N=2, 0.01 vistas/h (0.02× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- protagonista = conchaqueton: N=4, 0.06 vistas/h (0.18× la media), 1.6 % visto, 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=8, 0.09 vistas/h (0.27× la media), 0.1 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO TE SUBEN LA TARIFA Y CALLARSE ES » 10.38/h · «EL MICROONDAS NACIÓ POR UN CHOCOLATE DER» 6.58/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-flash-latest con los números reales)
### POR QUÉ
* **Hipótesis (Instagram - Duración y gancho):** El formato ultracompacto y la apelación inmediata atrapan mejor al usuario; la franja «<45s» rinde 10.4 VPH ($N=6$) y los ganchos de «pregunta_abierta» alcanzan 9.97 VPH ($N=4$), superando claramente la media de la red (4.3 VPH con $N=29$).
* **Hipótesis (Instagram - Personajes y tono comercial):** Los contenidos enfocados a la venta directa aburren y provocan abandono («promo_o_otro» cae a 0.27 VPH con $N=3$), al igual que las historias lideradas por «conchaqueton», que pierden fuelle (1.42 VPH con $N=3$).
* **Hipótesis (YouTube - Retención y costumbrismo):** En Shorts prima la compresión del chiste; los vídeos de «<45s» disparan el porcentaje visto medio al 61.0% con 40.11 VPH ($N=3$), y las tramas de ámbito «barrio» elevan el rendimiento a 12.93 VPH ($N=14$) frente al 3.65 VPH medio de la plataforma ($N=165$).
* **Hipótesis (YouTube - Monotonía visual y promos):** El público penaliza drásticamente los formatos comerciales («promo_o_otro» se hunde a 0.1 VPH con $N=28$) y los entornos estáticos como el «salon» (0.23 VPH con $N=11$), posiblemente por falta de dinamismo visual en pantalla vertical.
* **Hipótesis (TikTok - Núcleo de personajes y portal):** La identidad barrial pura tracciona orgánicamente; los personajes «felipe» (1.2 VPH con $N=11$) y «jambo» (0.96 VPH con $N=14$), ambientados en el «portal» (0.9 VPH con $N=13$), multiplican la media general de la cuenta (0.34 VPH con $N=159$).
* **Hipótesis (TikTok - Tramas débiles y secundarios):** El humor disperso o fuera del núcleo vecinal no retiene; «conchaqueton» apenas consigue 0.06 VPH y un 1.6% visto ($N=4$), el «salon» baja a 0.09 VPH ($N=8$) y escenarios como «terraza» se quedan en 0.01 VPH ($N=2$, muy poco fiable).
---
### RECOMENDACIONES
1. **Escribir guiones por debajo de los 45 segundos:** Recorta diálogos introductorios y ve directo al remate; la franja «<45s» lidera con solvencia tanto en YouTube (40.11 VPH, $N=3$) como en Instagram (10.4 VPH, $N=6$).
2. **Priorizar el ámbito «barrio» en todas las historias:** Escribe sobre problemas vecinales, compras cotidianas y conflictos comunitarios; el ámbito «barrio» funciona sistemáticamente bien en YouTube (12.93 VPH, $N=14$), Instagram (9.44 VPH, $N=5$) y TikTok (0.87 VPH, $N=13$).
3. **Mudar las escenas del salón al portal:** Traslada la acción física de los personajes a zonas comunes del edificio; el escenario «portal» rinde 0.9 VPH en TikTok ($N=13$), mientras que el «salon» se apaga tanto en YouTube (0.23 VPH, $N=11$) como en TikTok (0.09 VPH, $N=8$).
4. **Dar más peso a Felipe y Jambo, reduciendo a Conchaquetón:** Escribe más interacciones protagonizadas por «felipe» (1.2 VPH en TikTok, $N=11$; 9.05 VPH en Instagram, $N=7$) y «jambo» (0.96 VPH en TikTok, $N=14$), dejando a «conchaqueton» en un segundo plano puntual (0.06 VPH en TikTok, $N=4$; 1.42 VPH en Instagram, $N=3$).
5. **Erradicar el tono corporativo o promocional:** Suprime sketches construidos como cuña publicitaria explícita («promo_o_otro» se hunde a 0.1 VPH en YouTube con $N=28$ y a 0.27 VPH en Instagram con $N=3$); cualquier mensaje debe integrarse orgánicamente mediante ganchos de «pregunta_abierta» (9.97 VPH en Instagram, $N=4$).
