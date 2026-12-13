# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 13/12/2026 22:21 UTC · 183 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (29 piezas, estadisticas.json de 2026-12-13T22:17:29+00:00) · youtube: ok Data API (127 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.upload); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (121 de 128 posts unidos a piezas)

## Instagram · N=26 · media 6.37 vistas/h · 24.8 % visto de media
Ganadores (rasgo → vistas/h):
- franja_duracion = <45s: N=4, 10.84 vistas/h (1.7× la media), 43.1 % visto, 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = amenaza_con_plazo: N=4, 10.51 vistas/h (1.65× la media), 17.5 % visto, 0.0 comentarios de media · N pequeño (<8)
- ambito = compras: N=4, 10.23 vistas/h (1.61× la media), 19.7 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- escenario = cocina2: N=2, 2.29 vistas/h (0.36× la media), 16.9 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- protagonista = rosa: N=3, 3.05 vistas/h (0.48× la media), 18.1 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = conchaqueton: N=6, 3.36 vistas/h (0.53× la media), 21.9 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO DARTE DE BAJA DEL GIMNASIO ES UN » 23.21/h · «CUANDO DICEN DE DIVIDIR LA CUENTA IGUAL» 15.61/h
Peores piezas: «CUANDO EL DÉCIMO COMPARTIDO ENTRA EN LA » 1.3/h · «EL PRIMER CÓDIGO DE BARRAS ESCANEADO FUE» 1.89/h

## Youtube · N=125 · media 6.22 vistas/h
Ganadores (rasgo → vistas/h):
- ambito = compras: N=8, 30.77 vistas/h (4.95× la media), 0.12 comentarios de media · N aceptable
- gancho_tipo = amenaza_con_plazo: N=8, 30.62 vistas/h (4.92× la media), 0.12 comentarios de media · N aceptable
- nombre_completo_dicho = sindy: N=10, 21.26 vistas/h (3.42× la media), 0.1 comentarios de media · N aceptable
Perdedores:
- franja_hora = madrugada(0-7): N=4, 0.18 vistas/h (0.03× la media), 0.0 comentarios de media · N pequeño (<8)
- tipo = promo_o_otro: N=24, 0.24 vistas/h (0.04× la media), 0.0 comentarios de media · N aceptable
- escenario = salon: N=11, 0.32 vistas/h (0.05× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO DARTE DE BAJA DEL GIMNASIO ES UN » 113.96/h · «CUANDO TU CUÑADO CAMBIA LA LUZ POR UN CH» 85.32/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=121 · media 0.35 vistas/h · 4.6 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = compras: N=7, 2.74 vistas/h (7.79× la media), 5.0 % visto, 0.0 comentarios de media · N pequeño (<8)
- coletilla = False: N=8, 1.52 vistas/h (4.31× la media), 17.0 % visto, 0.0 comentarios de media · N aceptable
- nombre_completo_dicho = rosa: N=14, 1.39 vistas/h (3.94× la media), 10.0 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = bar: N=2, 0.01 vistas/h (0.02× la media), 16.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = terraza: N=2, 0.01 vistas/h (0.04× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- tipo = promo_o_otro: N=23, 0.12 vistas/h (0.35× la media), 2.2 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 11.97/h · «CUANDO INTENTAS COLAR UN PAQUETE VACÍO» 4.52/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-3.5-flash con los números reales)
### POR QUÉ
* **Hipótesis (Instagram):** El formato breve (<45s, N=4) logra una mayor retención audiencia con un 43,1% de porcentaje visto medio y un VPH de 10,84 (frente al 6,37 medio de la red), probablemente porque el consumo en Instagram premia los ganchos inmediatos como "amenaza_con_plazo" (N=4, VPH 10,51) y temáticas cotidianas como "compras" (N=4, VPH 10,23).
* **Hipótesis (Instagram):** Publicar en la franja "noche(18-23)" (N=8) reduce el rendimiento a un VPH de 3,53, mientras que el escenario "cocina2" (N=2, VPH 2,29) penaliza la visualización, aunque este último dato es muy poco fiable por su muestra.
* **Hipótesis (YouTube):** Las temáticas de "compras" (N=8, VPH 30,77) junto al gancho "amenaza_con_plazo" (N=8, VPH 30,62) disparan el interés algorítmico muy por encima del VPH medio de la red (6,22), impulsados en gran medida por la tracción del personaje "sindy" (N=10, VPH 21,26).
* **Hipótesis (YouTube):** Los vídeos clasificados como "promo_o_otro" (N=24) desconectan por completo a la audiencia generando un VPH residual de 0,24. Asimismo, la mención a "Rosa Melano" registra un VPH muy bajo de 0,8, pero con un N=2 es un dato muy poco fiable.
* **Hipótesis (TikTok):** El contenido enfocado en "compras" (N=7, VPH 2,74) y protagonizado por "rosa" (N=14, VPH 1,39) destaca sobre la media general de la red (VPH medio 0,35), probablemente por ser situaciones de humor de barrio con las que el usuario conecta rápido al hacer *scroll*.
* **Hipótesis (TikTok):** La falta de un gancho narrativo claro en "promo_o_otro" (N=23, VPH 0,12) provoca la pérdida inmediata de atención. Por su parte, los escenarios "bar" (N=2, VPH 0,01) y "terraza" (N=2, VPH 0,01) muestran métricas mínimas, pero al ser N=2 son datos muy poco fiables.
---
### RECOMENDACIONES
1. **Escribir más tramas centradas en "compras" y "dinero de casa" usando el gancho "amenaza con plazo":** Es la temática ganadora transversalmente. En YouTube logra un VPH de 30,77 (N=8), en TikTok un VPH de 2,74 (N=7) y en Instagram un VPH de 10,23 (N=4). Se debe estructurar el inicio del guion proponiendo un conflicto con cuenta atrás o límite de tiempo ("amenaza_con_plazo"), fórmula que consigue un VPH de 30,62 en YouTube (N=8) y 10,51 en Instagram (N=4).
2. **Priorizar a "sindy" para piezas de YouTube y dar peso a "rosa" en TikTok:** Concentrar los guiones del personaje "sindy" para los vídeos dirigidos a YouTube, donde obtiene un VPH de 21,26 (N=10) y encabeza los mejores vídeos (como el del gimnasio con VPH 113,96). Reservar y potenciar la presencia de "rosa" en los sketches pensados para TikTok, donde su personaje promedia un VPH de 1,39 (N=14) y firmó el mejor vídeo de la red (chollo de ropa con VPH 11,97 y 2338 vistas).
3. **Condensar los guiones para Instagram en menos de 45 segundos:** Escribir escenas más ágiles y directas sin rodeos iniciales para publicar en Instagram. La franja de duración "<45s" alcanza un porcentaje visto medio del 43,1% (frente al 24,8% general) y un VPH de 10,84 (N=4), tal como demuestra el éxito de la pieza sobre dividir la cuenta a partes iguales (54,6% de porcentaje visto y VPH de 15,61).
4. **Eliminar la escritura de bocetos puramente promocionales ("promo_o_otro"):** Cesar la redacción de guiones de corte comercial o promocional sin estructura de comedia, ya que hunden las métricas de canal situándose en VPH 0,24 en YouTube (N=24) y VPH 0,12 en TikTok (N=23), muy lejos de los promedios de esas plataformas (6,22 y 0,35 respectivamente).
5. **Ubicarse en escenarios virtuales "salon3d" y "cocina3d" en lugar de "salon" tradicional:** Especificar en la acotación de espacio del guion el uso de entornos 3D. El "salon3d" funciona notablemente mejor en YouTube con un VPH de 18,57 (N=8) y "cocina3d" destaca en TikTok con un VPH de 1,15 (N=6), mientras que el "salon" plano tradicional cae a VPH 0,32 en YouTube (N=11) y VPH 0,13 en TikTok (N=8).
