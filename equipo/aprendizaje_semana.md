# Aprendizaje de la semana (qué funciona en cada red y por qué)
Generado: 18/12/2026 13:27 UTC · 215 piezas publicadas (últimos 60 días) · lo escribe `herramientas/aprendizaje.py`.
Métrica: vistas por hora desde la publicación (piezas de menos de 6 h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.
Fuentes: instagram: ok (30 piezas, estadisticas.json de 2026-12-18T13:12:24+00:00) · youtube: ok Data API (155 vídeos) · youtube_analytics: FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly en YOUTUBE_REFRESH_TOKEN (alcances actuales: https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.upload); sin él no hay retención ni % visto de YouTube · facebook: ok (0 vídeos): SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas) · errores: Facebook HTTP 400: {"error":{"message":"(#100) Tried accessing nonexisting field (reactions)","type":"OAuthException","code":100,"fbtrace_id · tiktok: ok Zernio (149 de 156 posts unidos a piezas)

## Instagram · N=27 · media 2.61 vistas/h · 20.8 % visto de media
Ganadores (rasgo → vistas/h):
- escenario = salon2: N=3, 5.2 vistas/h (1.99× la media), 16.4 % visto, 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = amenaza_con_plazo: N=3, 4.67 vistas/h (1.79× la media), 24.2 % visto, 0.0 comentarios de media · N pequeño (<8)
- protagonista = felipe: N=2, 4.41 vistas/h (1.69× la media), 15.3 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Perdedores:
- tipo = promo_o_otro: N=3, 0.58 vistas/h (0.22× la media), 0.0 comentarios de media · N pequeño (<8)
- gancho_tipo = afirmacion_imposible: N=2, 1.19 vistas/h (0.46× la media), 14.9 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- coletilla = False: N=2, 1.4 vistas/h (0.54× la media), 18.6 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
Mejores piezas: «CUANDO DEJAS LA DERRAMA PARA LA SEMANA Q» 7.2/h · «CUANDO COMPRAS UN TRASTO QUE NO VAS A US» 6.43/h
Peores piezas: «Hablas. Tu secretario organiza el día.» 0.31/h · «¿Cuántos días le quedan al seguro de tu » 0.47/h

## Youtube · N=152 · media 3.61 vistas/h
Ganadores (rasgo → vistas/h):
- protagonista = conchaqueton: N=4, 20.81 vistas/h (5.77× la media), 0.0 comentarios de media · N pequeño (<8)
- ambito = compras: N=16, 10.62 vistas/h (2.95× la media), 0.0 comentarios de media · N aceptable
- nombre_completo_dicho = conchaqueton: N=14, 8.81 vistas/h (2.44× la media), 0.0 comentarios de media · N aceptable
Perdedores:
- tipo = promo_o_otro: N=27, 0.08 vistas/h (0.02× la media), 0.0 comentarios de media · N aceptable
- franja_hora = madrugada(0-7): N=4, 0.15 vistas/h (0.04× la media), 0.0 comentarios de media · N pequeño (<8)
- escenario = salon: N=11, 0.26 vistas/h (0.07× la media), 0.0 comentarios de media · N aceptable
Mejores piezas: «CUANDO DICES QUE SÍ A TODO POR TELÉFONO» 50.23/h · «CUANDO DEJAS LAS CARTAS PARA LA SEMANA Q» 40.9/h
Peores piezas: «POV: preguntan el precio de un tinte a l» 0.0/h · «¿Y si el móvil leyera tus recetas? 📷» 0.0/h

## Facebook
Sin piezas con métricas suficientes todavía.

## Tiktok · N=148 · media 0.21 vistas/h · 5.6 % visto de media
Ganadores (rasgo → vistas/h):
- coletilla = False: N=8, 0.97 vistas/h (4.58× la media), 15.9 % visto, 0.0 comentarios de media · N aceptable
- ambito = compras: N=16, 0.65 vistas/h (3.08× la media), 11.3 % visto, 0.0 comentarios de media · N aceptable
- gancho_tipo = afirmacion_imposible: N=14, 0.65 vistas/h (3.07× la media), 6.3 % visto, 0.0 comentarios de media · N aceptable
Perdedores:
- escenario = terraza: N=2, 0.01 vistas/h (0.04× la media), 0.0 % visto, 0.0 comentarios de media · muy poco fiable (N<3)
- protagonista = felipe: N=9, 0.06 vistas/h (0.3× la media), 1.2 % visto, 0.0 comentarios de media · N aceptable
- protagonista = conchaqueton: N=4, 0.07 vistas/h (0.35× la media), 1.6 % visto, 0.0 comentarios de media · N pequeño (<8)
Mejores piezas: «CUANDO EL CHOLLO DE INTERNET LLEGA EN TA» 7.63/h · «Hablas. Tu secretario organiza el día.» 1.67/h
Peores piezas: «La respuesta de Neo: «Hacer deberes ajen» 0.0/h · «Así empieza: cuando te cambian la clave » 0.0/h

## Por qué y recomendaciones para el Guionista (redactado por gemini-3.5-flash con los números reales)
### POR QUÉ
* **Instagram ($N=27$, VPH medio: $2,61$):** Como hipótesis, la audiencia de Instagram conecta mejor con la tensión inmediata, ya que el gancho «amenaza_con_plazo» logra un VPH de $4,67$ ($N=3$) y el personaje «conchaqueton» alcanza un $4,01$ ($N=4$). El dato de «felipe» ($VPH=4,41$, $N=2$) se considera muy poco fiable.
* **Instagram (Perdedores):** La causa probable de la caída de rendimiento es la falta de encaje orgánico con los formatos comerciales: los contenidos de tipo «promo_o_otro» caen a un VPH de $0,58$ ($N=3$). Las métricas para «afirmacion_imposible» ($VPH=1,19$, $N=2$) y «ocio_y_viajes» ($VPH=1,4$, $N=2$) son muy poco fiables.
* **YouTube ($N=152$, VPH medio: $3,61$):** Hipótesis: el público de YouTube busca personajes consolidados y situaciones cotidianas de consumo; el personaje «conchaqueton» se dispara a un VPH de $20,81$ ($N=4$) y el ámbito «compras» logra un $10,62$ ($N=16$).
* **YouTube (Perdedores):** Hipótesis: la audiencia penaliza el contenido abiertamente publicitario o los escenarios estáticos; los vídeos tipo «promo_o_otro» caen a un VPH de $0,08$ ($N=27$) y el escenario «salon» a $0,26$ ($N=11$). El dato para el personaje «Rosa Melano» ($VPH=0,61$, $N=2$) es muy poco fiable.
* **TikTok ($N=148$, VPH medio: $0,21$):** Hipótesis: el consumo rápido en TikTok favorece las dinámicas de compras y ganchos impactantes sin cierres artificiales; la ausencia de coletilla (`coletilla: False`) genera un VPH de $0,97$ ($N=8$) y la temática «compras» logra un $0,65$ ($N=16$), destacando el personaje «rosa» con un VPH de $0,56$ ($N=21$).
* **TikTok (Perdedores):** Hipótesis: los personajes con ritmos más pausados pierden retención en esta red; «conchaqueton» cae a un VPH de $0,07$ ($N=4$) y «felipe» a $0,06$ ($N=9$). El dato del escenario «terraza» ($VPH=0,01$, $N=2$) es muy poco fiable.
---
### RECOMENDACIONES
1. **Escribir más guiones centrados en el personaje «conchaqueton» y el ámbito «compras» para YouTube:** 
   Escribe tramas sobre líos en tiendas o gastos del hogar. «Conchaqueton» lidera YouTube con un VPH de $20,81$ ($N=4$) y la temática de «compras» alcanza un VPH de $10,62$ ($N=16$), situándose muy por encima de la media de la plataforma ($3,61$).
2. **Potenciar a «rosa» en TikTok y reducir la presencia de «conchaqueton» y «felipe» en esta red:** 
   Escribe más gags dinámicos con «rosa» como líder de la escena, ya que en TikTok obtiene un VPH de $0,56$ ($N=21$) frente al promedio de $0,21$. En cambio, reduce los guiones para «felipe» ($VPH=0,06$, $N=9$) y «conchaqueton» ($VPH=0,07$, $N=4$) en esta plataforma.
3. **Utilizar el gancho de «amenaza_con_plazo» para los arranques de Instagram:** 
   Escribe los primeros 3 segundos planteando un ultimátum o una cuenta atrás inmediata. Este tipo de gancho consigue en Instagram un VPH de $4,67$ y un $24,2\%$ de porcentaje visto ($N=3$), superando holgadamente la media de $2,61$ VPH y $20,8\%$ visto.
4. **Eliminar los guiones de formato «promo_o_otro» o camuflarlos completamente en la trama de barrio:** 
   Disminuye la escritura de bocetos puramente promocionales. En YouTube se hunden a un VPH de $0,08$ ($N=27$) y en Instagram a $0,58$ ($N=3$). Integrar el producto dentro de un conflicto costumbrista evitará la fuga del espectador.
5. **Eliminar las coletillas finales y usar ganchos de «afirmacion_imposible» para los guiones de TikTok:** 
   Escribe diálogos directos que terminen de golpe sin frases hechas de cierre (`coletilla: False` rinde a $0,97$ VPH y $15,9\%$ visto, $N=8$). Además, abre los vídeos con frases absurdas o chocantes («afirmacion_imposible»), que registran un VPH de $0,65$ ($N=14$).
