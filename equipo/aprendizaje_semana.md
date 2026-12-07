# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 07/12/2026 20:16 UTC · 145 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (28 piezas, estadisticas.json de 2026-12-07T18:13:20+00:00) · youtube: ok Data API (96 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.force-ssl); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (94 de 100 posts unidos a piezas)

## Instagram · N=27 · media 7.8 vistas/h · 23.2 % visto de media
Ganadores (rasgo → vistas/h):
- escenario = portal: N=3, 18.41 vistas/h (2.36× la media), 34.1 % visto, 0.0 comentarios de media · N pequeño (<8)
- ambito = barrio: N=4, 15.38 vistas/h (1.97× la media), 31.2 % visto, 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = conflicto_en_marcha: N=2, 15.12 vistas/h (1.94× la media), 21.7 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Perdedores:
- tipo = promo_o_otro: N=4, 2.12 vistas/h (0.27× la media), 0.0 comentarios de media · N pequeño (<8)
- ambito = compras: N=3, 3.08 vistas/h (0.39× la media), 19.3 % visto, 0.0 comentarios de media · N pequeño (<8)
- escenario = salon3d: N=2, 3.23 vistas/h (0.41× la media), 17.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Mejores piezas: «CUANDO EL VECINO TE PIDE LA CLAVE DEL WI» 27.32/h · «Cuando el vecino te pide la clave del wi» 25.55/h
Peores piezas: «El catálogo nuevo llegó en PDF. Otra vez» 0.55/h · «¿Tu patinete eléctrico está en regla?» 0.59/h

## Youtube · N=94 · media 6.41 vistas/h
Ganadores (rasgo → vistas/h):
- ambito = salud_y_citas: N=2, 47.06 vistas/h (7.34× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = terraza: N=2, 40.91 vistas/h (6.38× la media), 0.0 comentarios de media · muy poco fiable (N<3)
- nombre_completo_dicho = felipe: N=11, 26.88 vistas/h (4.2× la media), 0.18 comentarios de media · N aceptable
Perdedores:
- tipo = promo_o_otro: N=21, 0.17 vistas/h (0.03× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.24 vistas/h (0.04× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.48 vistas/h (0.07× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO PAGAS EL GIMNASIO Y NO VAS» 92.13/h · «EL GRUPO DE VECINOS ARDE POR UN SILLÓN» 49.58/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=94 · media 0.65 vistas/h · 4.7 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = compras: N=3, 11.21 vistas/h (17.22× la media), 0.9 % visto, 0.0 comentarios de media · N pequeño (<8)
- ambito = salud_y_citas: N=2, 5.58 vistas/h (8.58× la media), 12.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- nombre_completo_dicho = rosa: N=7, 4.97 vistas/h (7.64× la media), 13.9 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- escenario = salon3d: N=2, 0.02 vistas/h (0.03× la media), 25.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = dinero_de_casa: N=8, 0.03 vistas/h (0.05× la media), 8.5 % visto, 0.0 comentarios de media · N aceptable
- nombre_completo_dicho = conchaqueton: N=4, 0.04 vistas/h (0.07× la media), 4.5 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 33.62/h · «CUANDO PAGAS EL GIMNASIO Y NO VAS» 10.77/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «La respuesta de Neo: «Quien busca señal » 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-3.5-flash con los números reales)
### POR QUÉ
* **Hipótesis en Instagram ($N=27$)**: Los vídeos centrados en el ámbito «barrio» ($N=4$, VPH 15.38, 31.2% visto) y localizados en el «portal» ($N=3$, VPH 18.41) ganan tracción por generar una identificación vecinal inmediata. El protagonismo de «rosa» ($N=2$, VPH 15.02, muy poco fiable) y el «conflicto_en_marcha» ($N=2$, VPH 15.12, muy poco fiable) muestran un comportamiento positivo preliminar.
* **Hipótesis de bajas en Instagram ($N=27$)**: El contenido comercial o publicitario («tipo: promo_o_otro», $N=4$, VPH 2.12) y el ámbito «compras» ($N=3$, VPH 3.08) sufren un rechazo al romper el tono orgánico de la comedia. El escenario «salon3d» ($N=2$, VPH 3.23, muy poco fiable) también cae por debajo de la media (VPH medio 7.8).
* **Hipótesis en YouTube ($N=94$)**: Mencionar el nombre «felipe» ($N=11$, VPH 26.88) y ambientar en «cocina2» ($N=5$, VPH 26.25) incrementa notablemente las visualizaciones respecto a la media de la red (VPH medio 6.41). El escenario «terraza» ($N=2$, VPH 40.91, muy poco fiable) y el ámbito «salud_y_citas» ($N=2$, VPH 47.06, muy poco fiable) presentan indicios de fuerte interés.
* **Hipótesis de bajas en YouTube ($N=94$)**: El público penaliza drásticamente las piezas de «tipo: promo_o_otro» ($N=21$, VPH 0.17) y el escenario «salon» ($N=11$, VPH 0.48), posiblemente por percibirse como estáticos o corporativos. Publicar en «madrugada(0-7)» ($N=4$, VPH 0.24) frena el arranque del algoritmo.
* **Hipótesis en TikTok ($N=94$)**: El ámbito «compras» ($N=3$, VPH 11.21) y el nombre «rosa» ($N=7$, VPH 4.97) logran conectar mejor con las tendencias de consumo rápido de la plataforma (VPH medio 0.65). Evitar coletillas («coletilla: False», $N=8$, VPH 4.31) favorece un cierre más natural. El ámbito «salud_y_citas» ($N=2$, VPH 5.58, muy poco fiable) muestra potencial positivo.
* **Hipótesis de bajas en TikTok ($N=94$)**: Las duraciones largas («franja_duracion: >60s», $N=9$, VPH 0.05) y la temática «dinero_de_casa» ($N=8$, VPH 0.03) fracasan por la falta de dinamismo inicial. El recurso «conchaqueton» ($N=4$, VPH 0.04) y el escenario «salon3d» ($N=2$, VPH 0.02, muy poco fiable) desconectan por completo a la audiencia.
---
### RECOMENDACIONES
1. **Escribir más tramas cotidianas de «barrio» y ambientarlas en el «portal» o «cocina2»**: Centra los nuevos guiones en enredos de la comunidad de vecinos y espacios comunes. En Instagram, el ámbito «barrio» rinde a un VPH de 15.38 ($N=4$) y el «portal» alcanza un VPH de 18.41 ($N=3$); mientras que en YouTube la localización en «cocina2» obtiene un VPH de 26.25 ($N=5$).
2. **Eliminar el formato publicitario directo («promo_o_otro»)**: Deja de redactar bocetos o piezas promocionales puras. Este tipo de contenido desploma el rendimiento a un VPH de 0.17 en YouTube ($N=21$) frente al VPH medio de 6.41 de la plataforma, y cae a un VPH de 2.12 en Instagram ($N=4$) sobre un VPH medio de 7.8.
3. **Reducir la duración a menos de 60 segundos y enfocar TikTok en anécdotas de «compras»**: Escribe guiones breves y directos al grano. En TikTok, los vídeos que superan el minuto («>60s») se hunden con un VPH de 0.05 ($N=9$). En su lugar, explota sketches de consumo impulsivo o desastres en pedidos online (ámbito «compras»: VPH 11.21, $N=3$), imitando la estructura del éxito "CUANDO EL CHOLLO DE INTERNET LLEGA EN TALLA BEBÉ" (VPH 33.62, 1657 vistas).
4. **Sustituir el escenario del «salon» y desestimar la temática «dinero_de_casa»**: Modifica las localizaciones de los diálogos evitando el salón tradicional (VPH de 0.48 en YouTube, $N=11$). Asimismo, reduce los guiones enfocados en finanzas domésticas («dinero_de_casa»), ya que fallan tanto en TikTok (VPH 0.03, $N=8$) como en Instagram (VPH 3.93, $N=3$).
5. **Dar prioridad en los diálogos a los nombres/personajes «felipe» y «rosa», retirando «conchaqueton»**: Escribe más interacciones donde se mencione explícitamente a «felipe» (VPH 26.88 en YouTube, $N=11$) y a «rosa» (VPH 4.97 en TikTok, $N=7$). Por el contrario, suprime del guion las referencias al término/personaje «conchaqueton», que arrastra un VPH de solo 0.04 en TikTok ($N=4$).
