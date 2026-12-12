# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 12/12/2026 22:47 UTC · 173 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (29 piezas, estadisticas.json de 2026-12-12T19:36:48+00:00) · youtube: ok Data API (121 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (117 de 124 posts unidos a piezas)

## Instagram · N=27 · media 5.65 vistas/h · 22.3 % visto de media
Ganadores (rasgo → vistas/h):
- gancho_tipo = conflicto_en_marcha: N=6, 12.59 vistas/h (2.23× la media), 24.2 % visto, 0.0 comentarios de media · N pequeño (<8)
- ambito = barrio: N=2, 10.01 vistas/h (1.77× la media), 14.9 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- franja_hora = tarde(13-17): N=14, 7.97 vistas/h (1.41× la media), 23.2 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- nombre_completo_dicho = rosa: N=6, 1.68 vistas/h (0.3× la media), 19.7 % visto, 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = pregunta_abierta: N=11, 2.18 vistas/h (0.39× la media), 18.8 % visto, 0.0 comentarios de media · N aceptable
- escenario = cocina3d: N=4, 2.33 vistas/h (0.41× la media), 23.4 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO DICEN DE DIVIDIR LA CUENTA IGUAL» 31.8/h · «CUANDO TE COBRAN LA CALEFACCIÓN ESTANDO » 18.82/h
Peores piezas: «La factura, bien. La retención, a ojo.» 1.1/h · «CUANDO PAGAS EL GIMNASIO Y NO VAS» 1.12/h

## Youtube · N=119 · media 6.25 vistas/h
Ganadores (rasgo → vistas/h):
- ambito = salud_y_citas: N=6, 23.63 vistas/h (3.78× la media), 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = amenaza_con_plazo: N=6, 23.06 vistas/h (3.69× la media), 0.0 comentarios de media · N pequeño (<8)
- ambito = casa: N=9, 21.04 vistas/h (3.37× la media), 0.89 comentarios de media · N aceptable
Perdedores:
- tipo = promo_o_otro: N=22, 0.1 vistas/h (0.02× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.19 vistas/h (0.03× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.34 vistas/h (0.05× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO INVENTAS UNA GOTERA PARA EL SEGUR» 91.43/h · «CUANDO HAY REVENTA DE CITAS DEL MÉDICO» 87.71/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=117 · media 0.49 vistas/h · 4.7 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = compras: N=6, 3.05 vistas/h (6.19× la media), 5.2 % visto, 0.0 comentarios de media · N pequeño (<8)
- coletilla = False: N=8, 1.72 vistas/h (3.5× la media), 17.0 % visto, 0.0 comentarios de media · N aceptable
- escenario = salon2: N=21, 1.56 vistas/h (3.17× la media), 4.8 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = bar: N=2, 0.01 vistas/h (0.02× la media), 16.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = terraza: N=2, 0.02 vistas/h (0.03× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = salon: N=8, 0.13 vistas/h (0.27× la media), 0.1 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 13.61/h · «CUANDO TE COBRAN LA CALEFACCIÓN ESTANDO » 7.29/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-flash-latest con los números reales)
### POR QUÉ
* **Instagram (gancho directo frente a introducciones):** Hipótesis: empezar directamente con «conflicto_en_marcha» engancha de inmediato y evita que el usuario pase de largo (alcanza 12.59 vph, N=6 frente a la media de 5.65 vph), mientras que la «pregunta_abierta» frena el ritmo del gag y pierde tracción (2.18 vph, N=11).
* **Instagram (temática de barrio):** Hipótesis: el marco temático de «barrio» conecta con el costumbrismo de la audiencia y eleva las cifras a 10.01 vph (N=2), si bien es un dato muy poco fiable debido a su muestra.
* **YouTube (frustración burocrática y urgencia):** Hipótesis: los temas de «salud_y_citas» (23.63 vph, N=6) y el gancho de «amenaza_con_plazo» (23.06 vph, N=6) multiplican la media de la red (6.25 vph) porque apelan a la indignación compartida y la tensión dramática inmediata.
* **YouTube (rechazo frontal a lo publicitario):** Hipótesis: el contenido de tipo «promo_o_otro» se hunde estrepitosamente a 0.1 vph (N=22) frente a los 6.25 vph de media porque el espectador busca humor de personajes y descarta de inmediato los vídeos con tono de anuncio o servicio.
* **TikTok (picaresca cotidiana de consumo):** Hipótesis: el ámbito de «compras» sobresale con 3.05 vph (N=6) frente a la media de 0.49 vph porque las anécdotas de timos o paquetes fallidos son universales y muy visuales para el scroll rápido.
* **TikTok (escenarios poco identificables):** Hipótesis: las escenas en «bar» (0.01 vph, N=2) o «terraza» (0.02 vph, N=2) rinden por debajo de la media de 0.49 vph, aunque se trata de datos muy poco fiables por su baja muestra.
---
### RECOMENDACIONES
1. **Escribir ganchos en pleno conflicto y suprimir las preguntas iniciales:** Arrancar los vídeos con una discusión o ultimátum ya empezado («conflicto_en_marcha» logró 12.59 vph en Instagram con N=6; «amenaza_con_plazo» dio 23.06 vph en YouTube con N=6). Descartar aperturas con «pregunta_abierta», que caen a 2.18 vph en Instagram (N=11).
2. **Priorizar tramas de líos domésticos y burocracia («casa» y «salud_y_citas»):** Centrar los guiones en picaresca con el seguro, facturas o citas médicas (en YouTube «salud_y_citas» marca 23.63 vph con N=6 y «casa» 21.04 vph con N=9; en Instagram el mejor vídeo fue dividir la cuenta de una cena con 31.8 vph).
3. **Eliminar por completo los formatos de corte promocional («promo_o_otro»):** Dejar de escribir piezas de encargo o estilo comercial corporativo, ya que destruyen el alcance en todas las plataformas (0.1 vph en YouTube con N=22 y 0.13 vph en TikTok con N=22).
4. **Escribir más gags sobre paquetería y compras online para TikTok:** Explotar la temática de «compras» (marcó 3.05 vph en TikTok con N=6, superando ampliamente la media de 0.49 vph, teniendo como mejor ejemplo el gag de la ropa por internet con 13.61 vph).
5. **Rematar los gags sin coletilla final:** Cerrar los sketches de forma seca y directa tras el chiste («coletilla: False»), ya que en TikTok este rasgo eleva el rendimiento a 1.72 vph y dispara el porcentaje visto medio al 17.0% (N=8), frente al 4.7% medio de la red.
