# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 02/12/2026 03:41 UTC · 98 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (29 piezas, estadisticas.json de 2026-12-02T02:13:17+00:00) · youtube: ok Data API (60 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.upload); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (59 de 64 posts unidos a piezas)

## Instagram · N=29 · media 2.43 vistas/h · 18.5 % visto de media
Ganadores (rasgo → vistas/h):
- nombre_completo_dicho = sindy: N=2, 6.21 vistas/h (2.55× la media), 14.3 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = salon2: N=5, 5.61 vistas/h (2.3× la media), 20.1 % visto, 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = conflicto_en_marcha: N=4, 4.91 vistas/h (2.02× la media), 21.3 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=10, 0.14 vistas/h (0.06× la media), 0.0 comentarios de media · N aceptable
- escenario = salon: N=8, 0.19 vistas/h (0.08× la media), 0.0 comentarios de media · N aceptable
- protagonista = felipe: N=2, 0.23 vistas/h (0.09× la media), 0.0 comentarios de media · muy poco fiable (N<3)
Mejores piezas: «El golpe: «¡Manda huevos! Le pagabas al » 12.29/h · «El golpe: «¡El Piezas saca el tubo pa ca» 10.74/h
Peores piezas: «Concha le debe tres meses a Rosa y siemp» 0.03/h · «Mamá: «¿ya me tomé la pastilla?»» 0.03/h

## Youtube · N=60 · media 1.75 vistas/h
Ganadores (rasgo → vistas/h):
- ambito = casa: N=2, 12.52 vistas/h (7.17× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- nombre_completo_dicho = felipe: N=2, 12.52 vistas/h (7.17× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- nombre_completo_dicho = sindy: N=2, 12.23 vistas/h (7.0× la media), 0.0 comentarios de media · muy poco fiable (N<3)
Perdedores:
- tipo = promo_o_otro: N=17, 0.12 vistas/h (0.07× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.37 vistas/h (0.21× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.9 vistas/h (0.51× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO CONSEGUIR CITA PREVIA REQUIERE UN» 23.17/h · «CUANDO TE CAMBIAN LA CLAVE DEL WIFI» 15.98/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=59 · media 0.87 vistas/h · 3.3 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = casa: N=2, 4.42 vistas/h (5.09× la media), 8.4 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- nombre_completo_dicho = felipe: N=2, 4.42 vistas/h (5.09× la media), 8.4 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- nombre_completo_dicho = sindy: N=2, 3.24 vistas/h (3.73× la media), 10.9 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Perdedores:
- protagonista = felipe: N=2, 0.15 vistas/h (0.17× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = salon: N=8, 0.38 vistas/h (0.44× la media), 0.1 % visto, 0.0 comentarios de media · N aceptable
- tipo = promo_o_otro: N=17, 0.55 vistas/h (0.63× la media), 1.1 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «Así empieza: cuando llega la derrama por» 7.99/h · «CUANDO LA NEVERA ES UN EXPERIMENTO BACTE» 7.41/h
Peores piezas: «¿Se te olvidan las pastillas?» 0.0/h · «¿Tu programa de facturas cumple Verifact» 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-3.5-flash con los números reales)
### POR QUÉ (Hipótesis sobre el rendimiento por red)
* **Efecto rechazo del contenido promocional**: Hipótesis: El tipo de contenido «promo_o_otro» destruye la retención y el alcance en las tres plataformas (Instagram N=10 con 0.14 vph; YouTube N=17 con 0.12 vph; TikTok N=17 con 0.55 vph y 1.1% visto), debido a que la audiencia detecta el tono comercial directo e interrumpe el visionado.
* **Impacto del espacio visual («salon2» vs «salon»)**: Hipótesis: El escenario «salon2» capta mucho mejor la atención que el «salon» tradicional en Instagram (N=5 con 5.61 vph vs N=8 con 0.19 vph), YouTube (N=5 con 10.66 vph vs N=11 con 0.9 vph) y TikTok (N=5 con 2.96 vph vs N=8 con 0.38 vph), posiblemente por un encuadre, iluminación o dinamismo visual superior que favorece el consumo en formato corto.
* **Efectividad del arranque por conflicto**: Hipótesis: En Instagram (N=29), iniciar con un «conflicto_en_marcha» genera mayor retención (N=4 con 4.91 vph y 21.3% visto) frente a una «afirmacion_imposible» (N=3 con 1.44 vph y 12.2% visto), porque sitúa al espectador inmediatamente en el nudo de la comedia sin rodeos explicativos.
* **Tracción de las situaciones domésticas y menciones clave**: Hipótesis: El ámbito «casa» y nombrar a «sindy» destacan positivamente en Instagram (casa: N=2 muy poco fiable, 4.78 vph; sindy: N=2 muy poco fiable, 6.21 vph), YouTube (casa: N=2 muy poco fiable, 12.52 vph; sindy: N=2 muy poco fiable, 12.23 vph) y TikTok (casa: N=2 muy poco fiable, 4.42 vph; sindy: N=2 muy poco fiable, 3.24 vph), indicando que el humor cotidiano hiperlocal genera fuerte empatía.
* **El rol del personaje Felipe**: Hipótesis: Plantear a «felipe» como el protagonista central disminuye el atractivo del vídeo en Instagram (N=2 muy poco fiable, 0.23 vph), YouTube (N=3 con 1.24 vph) y TikTok (N=2 muy poco fiable, 0.15 vph y 0.0% visto); sin embargo, utilizarlo como referencia nombrada por otros (YouTube N=2 muy poco fiable, 12.52 vph; TikTok N=2 muy poco fiable, 4.42 vph) funciona notablemente mejor.
* **Sensibilidad a la hora de publicación**: Hipótesis: La publicación en la franja «mañana(8-12)» perjudica el alcance en TikTok (N=13 con 0.57 vph y 1.0% visto) y la «madrugada(0-7)» en YouTube (N=4 con 0.37 vph), debido a que el consumo de comedia rápida de barrio se concentra en momentos de ocio por la tarde o la noche.
---
### RECOMENDACIONES PARA EL GUIONISTA
1. **Trasladar todas las tramas de interior al escenario «salon2»**: Dejar de escribir escenas localizadas en el «salon» convencional (que rinde a 0.19 vph en Instagram con N=8; 0.9 vph en YouTube con N=11; y 0.38 vph en TikTok con N=8). Reubicar los guiones domésticos en «salon2», donde los números suben a 5.61 vph en Instagram (N=5), 10.66 vph en YouTube (N=5) y 2.96 vph en TikTok (N=5).
2. **Escribir arranques con el gancho «conflicto_en_marcha» y descartar la «afirmacion_imposible»**: Iniciar los diálogos directamente en mitad de una disputa o problema ya iniciado (ej. discusiones sobre el WiFi o el menú caducado). El conflicto en marcha consigue en Instagram 4.91 vph y un 21.3% visto (N=4), superando claramente a la afirmación imposible (1.44 vph y 12.2% visto, N=3).
3. **Eliminar los guiones de formato promocional directo («promo_o_otro»)**: Suprimir la redacción de sketches centrados en vender servicios o apps (como los guiones peores con 0.0 vph sobre Verifactu o gestión de cobros). El tipo «promo_o_otro» registra resultados mediocres en Instagram (0.14 vph, N=10), YouTube (0.12 vph, N=17) y TikTok (0.55 vph, N=17). Integrar cualquier mensaje comercial de forma orgánica dentro del humor de barrio habitual.
4. **Potenciar las historias sobre el ámbito «casa» y los líos de «salud_y_citas» con Sindy**: Centrar las tramas en la convivencia diaria y trámites frustrantes (como «544_jambo_cita_previa_medico», que alcanza 23.17 vph en YouTube y 8.38 vph en Instagram). Aunque los rasgos específicos de «casa» (N=2 muy poco fiable) y «sindy» (N=2 muy poco fiable) tienen muestras pequeñas en las tres redes, sus promedios de vph duplican o triplican la media general de cada plataforma (2.43 en Instagram, 1.75 en YouTube, 0.87 en TikTok).
5. **Reconfigurar el papel de Felipe: escribirlo como secundario o mencionado, no como protagonista**: Evitar guiones estructurados con Felipe cargando con el peso del protagonismo (obtiene 0.23 vph en Instagram con N=2 muy poco fiable; 1.24 vph en YouTube con N=3; y 0.15 vph en TikTok con N=2 muy poco fiable). Utilizar su figura para que otros personajes reaccionen a sus acciones o lo mencionen en el diálogo.
