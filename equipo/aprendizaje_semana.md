# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 12/12/2026 20:10 UTC · 171 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (29 piezas, estadisticas.json de 2026-12-12T19:36:48+00:00) · youtube: ok Data API (120 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube.upload); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (117 de 124 posts unidos a piezas)

## Instagram · N=24 · media 3.96 vistas/h · 21.0 % visto de media
Ganadores (rasgo → vistas/h):
- protagonista = felipe: N=3, 9.92 vistas/h (2.51× la media), 25.3 % visto, 0.0 comentarios de media · N pequeño (<8)
- escenario = portal: N=2, 9.26 vistas/h (2.34× la media), 15.7 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- gancho_tipo = amenaza_con_plazo: N=3, 7.7 vistas/h (1.95× la media), 22.1 % visto, 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- nombre_completo_dicho = rosa: N=6, 1.74 vistas/h (0.44× la media), 19.7 % visto, 0.0 comentarios de media · N pequeño (<8)
- ambito = dinero_de_casa: N=4, 1.76 vistas/h (0.44× la media), 14.4 % visto, 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = pregunta_abierta: N=11, 2.32 vistas/h (0.59× la media), 18.8 % visto, 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO HAY REVENTA DE CITAS DEL MÉDICO» 16.7/h · «CUANDO LA COMUNIDAD PIDE DERRAMA PARA EL» 11.91/h
Peores piezas: «La factura, bien. La retención, a ojo.» 1.13/h · «CUANDO PAGAS EL GIMNASIO Y NO VAS» 1.14/h

## Youtube · N=117 · media 5.37 vistas/h
Ganadores (rasgo → vistas/h):
- ambito = salud_y_citas: N=6, 25.38 vistas/h (4.73× la media), 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = amenaza_con_plazo: N=6, 25.04 vistas/h (4.67× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = portal: N=7, 18.36 vistas/h (3.42× la media), 0.0 comentarios de media · N pequeño (<8)
Perdedores:
- tipo = promo_o_otro: N=22, 0.1 vistas/h (0.02× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.19 vistas/h (0.04× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.34 vistas/h (0.06× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO HAY REVENTA DE CITAS DEL MÉDICO» 95.91/h · «CUANDO TE LLEGA EL SMS DEL PAQUETE SIN C» 47.63/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=115 · media 0.41 vistas/h · 4.8 % visto de media
Ganadores (rasgo → vistas/h):
- ambito = compras: N=6, 3.17 vistas/h (7.75× la media), 5.2 % visto, 0.0 comentarios de media · N pequeño (<8)
- coletilla = False: N=8, 1.75 vistas/h (4.29× la media), 17.0 % visto, 0.0 comentarios de media · N aceptable
- nombre_completo_dicho = rosa: N=13, 1.36 vistas/h (3.33× la media), 10.4 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = bar: N=2, 0.01 vistas/h (0.02× la media), 16.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- escenario = terraza: N=2, 0.02 vistas/h (0.04× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- ambito = barrio: N=7, 0.05 vistas/h (0.13× la media), 9.1 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 13.82/h · «CUANDO LA COMUNIDAD PIDE DERRAMA PARA EL» 5.64/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-3.5-flash con los números reales)
### POR QUÉ
* **Instagram — Hipótesis sobre ganchos y personajes:** En Instagram ($N=24$, VPH medio: 3,96), la audiencia responde mejor a ganchos de alta tensión como `amenaza_con_plazo` ($N=3$, VPH: 7,7) y al personaje `felipe` ($N=3$, VPH: 9,92). Por el contrario, arrancar con `pregunta_abierta` ($N=11$, VPH: 2,32) diluye la atención inicial respecto al promedio del canal.
* **Instagram — Hipótesis sobre escenarios:** La localización `portal` ($N=2$, VPH: 9,26; dato **muy poco fiable** por $N<3$) sugiere buena acogida visual, mientras que los vídeos ambientados en `cocina3d` ($N=4$, VPH: 2,47) pierden tracción frente a la media de 3,96.
* **YouTube — Hipótesis de alto rendimiento:** En YouTube ($N=117$, VPH medio: 5,37), el público busca la comedia sobre trámites y urgencias cotidianas. El ámbito `salud_y_citas` ($N=6$, VPH: 25,38) y el gancho `amenaza_con_plazo` ($N=6$, VPH: 25,04) multiplican casi por 5 la media de la red.
* **YouTube — Hipótesis de bajo rendimiento:** Las publicaciones encuadradas como `promo_o_otro` ($N=22$, VPH: 0,1) y las tramas en el `salon` ($N=11$, VPH: 0,34) desconectan totalmente al espectador. La mención a `Rosa Melano` ($N=2$, VPH: 0,86) también rinde bajo, aunque es un dato **muy poco fiable** ($N<3$).
* **TikTok — Hipótesis de éxito en compras y personaje:** En TikTok ($N=115$, VPH medio: 0,41), el humor sobre consumismo e indignación destaca notablemente: el ámbito `compras` ($N=6$, VPH: 3,17), la protagonista `rosa` ($N=13$, VPH: 1,36) y los ganchos de `afirmacion_imposible` ($N=13$, VPH: 1,34) rinden muy por encima del promedio.
* **TikTok — Hipótesis de pérdida de tracción:** El uso de escenarios estáticos como `salon` ($N=8$, VPH: 0,14) o secuencias en `bar` ($N=2$, VPH: 0,01; **muy poco fiable** por $N<3$) y `terraza` ($N=2$, VPH: 0,02; **muy poco fiable** por $N<3$) hunden el rendimiento respecto a la media de 0,41.
---
### RECOMENDACIONES
1. **Escribir más tramas de «salud_y_citas» y «compras» con el gancho «amenaza_con_plazo»:** 
   Priorizar guiones sobre la angustia de los plazos o timos cotidianos. En YouTube ($N=117$), `salud_y_citas` logra un VPH de 25,38 y `amenaza_con_plazo` un VPH de 25,04 (frente al VPH medio de 5,37). En Instagram ($N=24$), `amenaza_con_plazo` alcanza un VPH de 7,7 (frente al VPH medio de 3,96).
2. **Escribir más diálogo y protagonismo para Felipe en Instagram y para Rosa en TikTok:** 
   Darle más peso cómico como protagonista a `felipe` en las historias pensadas para Instagram, donde registra un VPH de 9,92 ($N=3$, frente a la media de 3,96). Para TikTok, escribir situaciones lideradas por `rosa`, que promedia un VPH de 1,36 ($N=13$, frente al VPH medio de 0,41).
3. **Sustituir la «pregunta_abierta» por «afirmacion_imposible» en las primeras frases del guion:** 
   Eliminar el arranque en forma de pregunta en Instagram, ya que `pregunta_abierta` se queda en un VPH de 2,32 ($N=11$, media de 3,96). En su lugar, escribir diálogos iniciales tajantes o imposibles, fórmula que en TikTok genera un VPH de 1,34 ($N=13$, frente a la media de 0,41).
4. **Reducir las escenas en el «salón» y eliminar los guiones de formato «promo_o_otro»:** 
   Cambiar los escenarios de interior estático como `salon`, que baja a VPH 0,34 en YouTube ($N=11$) y a VPH 0,14 en TikTok ($N=8$). Asimismo, el guionista debe dejar de redactar sketches de tipo promocional (`promo_o_otro`), que en YouTube ($N=22$) caen a un VPH de 0,1.
5. **Escribir remates orgánicos sin forzar coletillas repetitivas en TikTok:** 
   Evitar el uso de coletillas fijas al final del vídeo en TikTok; la ausencia de coletilla (`coletilla: False`) acumula un VPH de 1,75 ($N=8$) frente al VPH medio de 0,41 del canal. El remate debe ser un cierre de chiste natural.
