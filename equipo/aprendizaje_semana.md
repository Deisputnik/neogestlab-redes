# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 13/12/2026 19:03 UTC · 181 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (29 piezas, estadisticas.json de 2026-12-13T16:12:14+00:00) · youtube: ok Data API (125 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (121 de 128 posts unidos a piezas)

## Instagram · N=27 · media 5.98 vistas/h · 23.8 % visto de media
Ganadores (rasgo → vistas/h):
- franja_duracion = <45s: N=4, 13.24 vistas/h (2.21× la media), 43.3 % visto, 0.0 comentarios de media · N pequeño (<8)
- franja_hora = mañana(8-12): N=7, 10.54 vistas/h (1.76× la media), 28.2 % visto, 0.0 comentarios de media · N pequeño (<8)
- nombre_completo_dicho = rosa: N=5, 9.8 vistas/h (1.64× la media), 26.6 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- ambito = trabajo: N=2, 1.9 vistas/h (0.32× la media), 17.1 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = cocina2: N=2, 2.44 vistas/h (0.41× la media), 16.9 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- protagonista = rosa: N=4, 2.74 vistas/h (0.46× la media), 16.4 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO TU CUÑADO CAMBIA LA LUZ POR UN CH» 18.97/h · «CUANDO DICEN DE DIVIDIR LA CUENTA IGUAL» 17.41/h
Peores piezas: «CUANDO EL BANCO DEL BARRIO YA ES UNA APL» 1.01/h · «CUANDO EL DÉCIMO COMPARTIDO ENTRA EN LA » 1.35/h

## Youtube · N=123 · media 5.66 vistas/h
Ganadores (rasgo → vistas/h):
- escenario = salon3d: N=8, 20.58 vistas/h (3.63× la media), 0.0 comentarios de media · N aceptable
- ambito = compras: N=7, 18.64 vistas/h (3.29× la media), 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = amenaza_con_plazo: N=7, 18.65 vistas/h (3.29× la media), 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=23, 0.09 vistas/h (0.02× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.18 vistas/h (0.03× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.32 vistas/h (0.06× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO TU CUÑADO CAMBIA LA LUZ POR UN CH» 98.68/h · «CUANDO INTENTAS COLAR UN PAQUETE VACÍO» 62.82/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=121 · media 0.38 vistas/h · 4.6 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = compras: N=7, 2.99 vistas/h (7.97× la media), 5.0 % visto, 0.0 comentarios de media · N pequeño (<8)
- coletilla = False: N=8, 1.54 vistas/h (4.11× la media), 17.0 % visto, 0.0 comentarios de media · N aceptable
- nombre_completo_dicho = rosa: N=14, 1.51 vistas/h (4.01× la media), 10.0 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = bar: N=2, 0.01 vistas/h (0.02× la media), 16.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = terraza: N=2, 0.01 vistas/h (0.04× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- tipo = promo_o_otro: N=23, 0.12 vistas/h (0.33× la media), 2.2 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 12.17/h · «CUANDO INTENTAS COLAR UN PAQUETE VACÍO» 5.89/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-3.5-flash con los números reales)
### POR QUÉ
* **Instagram (hipótesis, N=27):** El rendimiento sube notablemente con formatos dinámicos y cotidianos. La duración `<45s` (N=4, vph=13.24, pct_visto=43.3) y el ámbito `dinero_de_casa` (N=5, vph=9.14) superan la media de la red (vph_medio=5.98). En cambio, temáticas de `trabajo` (N=2, vph=1.9, muy poco fiable) y escenarios como `cocina2` (N=2, vph=2.44, muy poco fiable) pierden tracción.
* **Instagram (hipótesis, N=27):** Mencionar verbalmente el nombre `rosa` en el guion engancha mejor (N=5, vph=9.8, pct_visto=26.6) que darle el rol de protagonista principal (N=4, vph=2.74) o usar menciones como `conchaqueton` (N=7, vph=3.35).
* **YouTube (hipótesis, N=123):** Las tramas ambientadas en `salon3d` (N=8, vph=20.58) y `cocina3d` (N=6, vph=17.95) multiplican la media del canal (vph_medio=5.66), favorecidas por el interés en el ámbito `compras` (N=7, vph=18.64) y el gancho de `amenaza_con_plazo` (N=7, vph=18.65).
* **YouTube (hipótesis, N=123):** El público rechaza de pleno el contenido publicitario o de formato distinto (`promo_o_otro` con N=23, vph=0.09) y las escenas en el `salon` tradicional (N=11, vph=0.32). La mención a `Rosa Melano` muestra datos deficientes (N=2, vph=0.8, muy poco fiable).
* **TikTok (hipótesis, N=121):** El algoritmo premia las situaciones de `compras` (N=7, vph=2.99, pct_visto=5.0) y los vídeos sin coletilla fija (`coletilla` False con N=8, vph=1.54 y pct_visto=17.0), situándose muy por encima de la media de la plataforma (vph_medio=0.38).
* **TikTok (hipótesis, N=121):** Las historias ambientadas en `salon` (N=8, vph=0.13) o tipo `promo_o_otro` (N=23, vph=0.12) hunden la retención, mientras que `bar` (N=2, vph=0.01, muy poco fiable) y `terraza` (N=2, vph=0.01, muy poco fiable) caen a niveles mínimos.
---
### RECOMENDACIONES
1. **Escribir más sobre «compras» y «dinero de casa»:** Centra las tramas de los nuevos sketches en líos con pedidos, devoluciones y gastos domésticos. El ámbito `compras` destaca como ganador absoluto en YouTube (vph=18.64, N=7) y TikTok (vph=2.99, N=7), mientras que `dinero_de_casa` lidera en Instagram (vph=9.14, N=5).
2. **Escribir menos sketch de tipo promocional o temática laboral:** Elimina los guiones de tipo `promo_o_otro`, ya que destruyen el tráfico tanto en YouTube (vph=0.09, N=23) como en TikTok (vph=0.12, N=23). Evita también ubicar las historias en el ámbito de `trabajo` (vph=1.9 en Instagram, N=2, muy poco fiable).
3. **Estructurar los ganchos iniciales como «amenaza con plazo» y suprimir coletillas repetitivas:** En los primeros tres segundos de vídeo, plantea una cuenta atrás o un peligro inminente (este formato de gancho logra vph=18.65 en YouTube, N=7). Asimismo, elimina las coletillas prefabricadas al final del guion (`coletilla` False alcanza vph=1.54 y un pct_visto de 17.0 en TikTok, N=8).
4. **Acortar la extensión de los diálogos a menos de 45 segundos para Instagram:** Escribe diálogos más concisos y sin paja. La franja `<45s` es la más eficiente en Instagram, registrando un pct_visto del 43.3% y un vph de 13.24 (N=4), frente a la media general de la red (vph_medio=5.98).
5. **Mudar las tramas a los escenarios «salon3d» y «cocina3d»:** Sitúa la acción de las secuencias dentro de los decorados `salon3d` (vph=20.58 en YouTube, N=8) y `cocina3d` (vph=17.95 en YouTube, N=6; vph=1.4 en TikTok, N=6). Desecha por completo las escenas en el `salon` tradicional (vph=0.32 en YouTube, N=11; vph=0.13 en TikTok, N=8).
