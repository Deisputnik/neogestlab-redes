# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 10/12/2026 23:37 UTC · 158 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (28 piezas, estadisticas.json de 2026-12-10T22:12:48+00:00) · youtube: ok Data API (109 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (108 de 114 posts unidos a piezas)

## Instagram · N=27 · media 3.94 vistas/h · 19.9 % visto de media
Ganadores (rasgo → vistas/h):
- protagonista = rosa: N=3, 8.47 vistas/h (2.15× la media), 14.9 % visto, 0.0 comentarios de media · N pequeño (<8)
- escenario = salon3d: N=3, 8.47 vistas/h (2.15× la media), 14.8 % visto, 0.0 comentarios de media · N pequeño (<8)
- ambito = casa: N=3, 7.5 vistas/h (1.9× la media), 21.9 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=3, 1.24 vistas/h (0.31× la media), 0.0 comentarios de media · N pequeño (<8)
- ambito = ocio_y_viajes: N=2, 1.59 vistas/h (0.4× la media), 16.8 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- coletilla = False: N=3, 1.67 vistas/h (0.42× la media), 18.6 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO TE COBRAN UNA SUSCRIPCIÓN QUE NAD» 20.92/h · «CUANDO TE ESCRIBE UN HIJO QUE NO TIENES» 16.01/h
Peores piezas: «Un secretario que te escucha.» 0.7/h · «Domingo por la noche. Tú, haciendo factu» 1.03/h

## Youtube · N=108 · media 5.23 vistas/h
Ganadores (rasgo → vistas/h):
- ambito = salud_y_citas: N=4, 22.86 vistas/h (4.37× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon3d: N=5, 19.22 vistas/h (3.67× la media), 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = rosa: N=13, 18.66 vistas/h (3.56× la media), 0.31 comentarios de media · N aceptable
Perdedores:
- tipo = promo_o_otro: N=22, 0.12 vistas/h (0.02× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.21 vistas/h (0.04× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.38 vistas/h (0.07× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO INTENTAS DARTE DE BAJA DEL GIMNAS» 62.49/h · «CUANDO COMPARTES PISO A LOS CUARENTA Y T» 61.18/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=108 · media 0.51 vistas/h · 4.8 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = compras: N=4, 4.96 vistas/h (9.68× la media), 4.8 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = rosa: N=13, 2.47 vistas/h (4.82× la media), 10.4 % visto, 0.0 comentarios de media · N aceptable
- coletilla = False: N=8, 2.38 vistas/h (4.65× la media), 17.0 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = bar: N=2, 0.01 vistas/h (0.03× la media), 16.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = terraza: N=2, 0.02 vistas/h (0.05× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- protagonista = felipe: N=5, 0.04 vistas/h (0.07× la media), 1.8 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 18.76/h · «CUANDO TE COBRAN UNA SUSCRIPCIÓN QUE NAD» 8.5/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-3.5-flash con los números reales)
Aquí tienes el análisis de rendimiento de la serie *El Jambo que sabe* por plataforma, junto con las pautas concretas para el equipo de guion.
---
### POR QUÉ
* **Instagram (Hipótesis, N=27):** El público de esta red responde muy bien al humor doméstico centrado en el personaje de `rosa` (VPH de 8.47, N=3) y el ámbito `casa` (VPH de 7.5, N=3). En cambio, los contenidos de tipo `promo_o_otro` se caen hasta un VPH de 1.24 (N=3). *Nota: las caídas en `ocio_y_viajes` (VPH de 1.59, N=2) y en `terraza` (VPH de 1.65, N=2) son muy poco fiable (N<3).*
* **YouTube Éxitos (Hipótesis, N=108):** La audiencia busca situaciones cotidianas reconocibles y de trámite; destaca el ámbito `salud_y_citas` (VPH de 22.86, N=4), el escenario `salon3d` (VPH de 19.22, N=5) y nombrar a `rosa` (VPH de 18.66, N=13).
* **YouTube Caídas (Hipótesis, N=108):** El contenido puramente publicitario o corporativo (`promo_o_otro`) fracasa estrepitosamente con un VPH de 0.12 (N=22), al igual que el escenario `salon` clásico (VPH de 0.38, N=11). *Nota: el dato para la mención `Rosa Melano` (VPH de 0.99, N=2) es muy poco fiable (N<3).*
* **TikTok Éxitos (Hipótesis, N=108):** Funciona lo directo y enfocado al consumo; la temática `compras` alcanza un VPH de 4.96 (N=4), apoyada por ganchos de tipo `afirmacion_imposible` (VPH de 1.86, N=12) y por prescindir de coletillas finales (`coletilla` False tiene un VPH de 2.38, N=8).
* **TikTok Caídas (Hipótesis, N=108):** Pierden tracción los guiones centrados en el personaje `felipe` (VPH de 0.04, N=5) y los temas genéricos de `barrio` (VPH de 0.07, N=7). *Nota: las caídas en escenarios como `bar` (VPH de 0.01, N=2) y `terraza` (VPH de 0.02, N=2) son muy poco fiable (N<3).*
---
### RECOMENDACIONES
1. **Escribir más tramas sobre el personaje de Rosa y el entorno del hogar:**
   Centra más sketches en `rosa` y en situaciones dentro de `casa`. En YouTube, mencionar a `rosa` logra un VPH de 18.66 (N=13) y el ámbito `casa` alcanza un VPH de 16.77 (N=7). En Instagram, `rosa` marca un VPH de 8.47 (N=3) y `casa` un VPH de 7.5 (N=3).
2. **Eliminar las promos directas o disfrazarlas completamente de sketch:**
   Baja drásticamente los guiones de tipo `promo_o_otro`. En YouTube se hunden hasta un VPH de 0.12 (N=22) —con vídeos en 0.0 VPH y 0 vistas como los slugs `406_peluqueria_web_asistente_reel` o `108_cobrar_facturas_reel`— y en Instagram caen a un VPH de 1.24 (N=3).
3. **Potenciar historietas de compras, desengaños de internet y gestiones molestas:**
   Explotar conflictos con tiendas y citas. El ámbito `salud_y_citas` lidera YouTube con un VPH de 22.86 (N=4), y en TikTok el ámbito `compras` es el más fuerte con un VPH de 4.96 (N=4), impulsado por éxitos como `546_jambo_devolucion_paquete_ropa` (VPH de 18.76 y 2338 vistas).
4. **Variar el remate (coletilla) según la red social a la que vaya destinado el contenido:**
   Mantén el cierre con coletilla si el vídeo va a Instagram (`coletilla` True da un VPH de 7.15, N=8 frente a los 1.67 con False, N=3), pero escribe finales directos sin coletilla para los de TikTok (`coletilla` False obtiene un VPH de 2.38, N=8).
5. **Reducir el peso de Felipe en los guiones y cambiar el planteamiento de los temas de barrio:**
   Escribe menos historias donde el protagonista sea `felipe` (VPH de 0.04 en TikTok, N=5) y reduce los temas abiertos de `barrio` (VPH de 0.07 en TikTok, N=7). En su lugar, utiliza estructuras de entrada con `afirmacion_imposible` (VPH de 1.86 en TikTok, N=12).
