# Retención y gancho: lecciones para el Guionista (lo escribe `herramientas/retencion.py`)
Generado 01/01/2027 11:14 UTC · fuente: YouTube Analytics API · 74 piezas con retención de 305 publicadas (excluidas: 0).
Métrica de gancho: retención a los 3 s. Con N pequeño es orientativo, nunca una ley: probar y volver a medir.
LECCIONES (cada una con su N y su fiabilidad):
- duración = «>60 s»: retención a los 3 s 105.5% frente a 111.4% en el resto (-5.9; N=15 vs 29; N aceptable; diferencia clara) → evitarlo o cambiarlo.
- momento del giro = «<15 s»: retención a los 3 s 116.5% frente a 106.7% en el resto (+9.9; N=12 vs 32; N aceptable; dentro del ruido) → repetirlo.
- tipo de gancho = «conflicto_en_marcha»: retención a los 3 s 106.5% frente a 115.0% en el resto (-8.5; N=18 vs 14; N aceptable; dentro del ruido) → evitarlo o cambiarlo.
- momento del giro = «15-30 s»: retención a los 3 s 106.5% frente a 111.9% en el resto (-5.4; N=21 vs 23; N aceptable; dentro del ruido) → evitarlo o cambiarlo.
- franja horaria = «tarde(13-17)»: retención a los 3 s 113.1% frente a 108.0% en el resto (+5.2; N=12 vs 32; N aceptable; dentro del ruido) → repetirlo.
- ámbito = «dinero_de_casa»: retención a los 3 s 113.7% frente a 109.1% en el resto (+4.6; N=8 vs 24; N aceptable; dentro del ruido) → repetirlo.
- nº de escenas = «9-11»: retención a los 3 s 107.5% frente a 111.7% en el resto (-4.2; N=25 vs 19; N aceptable; dentro del ruido) → evitarlo o cambiarlo.
- nº de escenas = «≥12»: retención a los 3 s 111.7% frente a 107.5% en el resto (+4.2; N=19 vs 25; N aceptable; dentro del ruido) → repetirlo.
- palabras del gancho = «≤8»: retención a los 3 s 110.2% frente a 106.0% en el resto (+4.2; N=35 vs 9; N aceptable; dentro del ruido) → repetirlo.
- palabras del gancho = «9-14»: retención a los 3 s 106.0% frente a 110.2% en el resto (-4.2; N=9 vs 35; N aceptable; dentro del ruido) → evitarlo o cambiarlo.
- franja horaria = «noche(18-23)»: retención a los 3 s 106.6% frente a 110.8% en el resto (-4.2; N=15 vs 29; N aceptable; dentro del ruido) → evitarlo o cambiarlo.
- duración = «51-60 s»: retención a los 3 s 106.5% frente a 110.4% en el resto (-4.0; N=12 vs 32; N aceptable; dentro del ruido) → evitarlo o cambiarlo.
- momento del giro = «>30 s»: retención a los 3 s 106.9% frente a 110.2% en el resto (-3.2; N=11 vs 33; N aceptable; dentro del ruido) → evitarlo o cambiarlo.
- tipo de pieza = «jambo»: retención a los 3 s 110.0% frente a 107.3% en el resto (+2.7; N=33 vs 11; N aceptable; dentro del ruido) → repetirlo.
- tipo de gancho = «amenaza_con_plazo»: segundos vistos de media 6.2 s frente a 12.2 s en el resto (-6.0; N=8 vs 45; N aceptable; diferencia clara) → evitarlo o cambiarlo.
- escenario = «salon2»: segundos vistos de media 17.3 s frente a 11.0 s en el resto (+6.3; N=9 vs 60; N aceptable; dentro del ruido) → repetirlo.
- palabras del gancho = «≤8»: segundos vistos de media 11.0 s frente a 16.6 s en el resto (-5.6; N=59 vs 10; N aceptable; dentro del ruido) → evitarlo o cambiarlo.
- palabras del gancho = «9-14»: segundos vistos de media 16.6 s frente a 11.0 s en el resto (+5.6; N=10 vs 59; N aceptable; dentro del ruido) → repetirlo.



## Estado de las fuentes
- youtube_analytics: ok (74 vídeos con curva de 80 candidatos; 6 sin datos aún)
- youtube_studio: foto del 2026-12-19 disponible (no se usa: hay API)
## A/B pausa tras la primera frase (sin concluir: faltan hasta 8 por variante)
- A: N=1 · retención a 8 s 64.8 % · pierde el 50 % en 12.0 s (N=1)
- B: N=0 · retención a 8 s None % · pierde el 50 % en None s (N=0)
## Mejores y peores piezas por gancho
Mejores: «CUANDO INTENTAS DEVOLVER ROPA USADA EL D» 159.1 (caída máx. a los 6.6 s) · «CUANDO DEJAS LA DERRAMA PARA LA SEMANA Q» 142.6 (caída máx. a los 21.0 s) · «CUANDO TE ATIENDEN EN TRES MINUTOS Y NAD» 126.7 (caída máx. a los 5.8 s)
Peores: «CUANDO SU PADRE TE COBRA POR VERLA» 100.0 (caída máx. a los 5.9 s) · «CUANDO ALGUIEN VE PINGÜINOS EN TU TELE» 100.0 (caída máx. a los 8.7 s) · «CUANDO TU SILENCIO VALE UN SACO DE PIPAS» 100.0 (caída máx. a los 5.3 s)
## Promos de app (para el productor del hueco de 13:40)
Retención de las promos: promos N=0 frente a resto N=44 (muy poco fiable: hacen falta ≥3 de cada). Copiar el gancho de las que más retienen, no el de las que menos.
## Guiños a países (`guino_pais`)
4 piezas con guiño a 2 países (N pequeño mientras no haya ≥8).
- AR: peso del país 12.6 % con guiño vs 17.6 % sin él; % visto allí 22.8 vs 56.4 (N=1 vs 26; N pequeño (<8)).
- VE: N=1 (muy poco fiable (N<3)); sin desglose por país por vídeo (la foto de Studio solo lo da a nivel de canal): se compara la métrica total de la pieza: 103.2 con guiño vs 109.9 sin él.
## Audiencia por país (% de vistas): México 29.4 · Argentina 12.5 · Colombia 6.7 · Chile 6.1 · Perú 5.6 · EE. UU. 5.6 · Venezuela 5.2 · Ecuador 4.4
## Canal: origen del tráfico (API): SHORTS 98.4 % · YT_SEARCH 1.2 % · YT_CHANNEL 0.2 % · YT_OTHER_PAGE 0.1 %
## Por qué y qué probar (redactado por gemini-3.5-flash con las cifras reales)
### POR QUÉ
* **Giro muy temprano («<15 s»):** Hipótesis: Plantear la vuelta de tuerca antes de los 15 segundos incrementa la retención a los 3 s hasta el **116.5% frente al 106.7%** en el resto (**N=12 vs 32**), posiblemente porque genera una expectativa inmediata que evita que el espectador ponga el pulgar en marcha para deslizar.
* **Ganchos breves en texto («≤8» palabras):** Hipótesis: Un arranque directo y visualmente digerible facilita la lectura instantánea, logrando una retención a los 3 s del **110.2% frente al 106.0%** de los ganchos de 9-14 palabras (**N=35 vs 9**).
* **Entrar con «conflicto_en_marcha»:** Hipótesis:Arrancar con la pelea o lío ya empezado desorienta en el primer golpe de vista, penalizando la retención a los 3 s (**106.5% frente al 115.0%** en el resto; **N=18 vs 14**), aunque una vez enganchados retenga más tiempo medio (**14.2 s frente a 9.2 s**; **N=23 vs 30**).
* **Duraciones excesivas («>60 s»):** Hipótesis: Superar el minuto de duración resiente el arranque inicial (**105.5% frente a 111.4%** a los 3 s; **N=15 vs 29**), probablemente porque el planteamiento de guion se percibe más denso o menos dinámico desde los primeros fotogramas.
* **Rendimiento del guiño a Venezuela:** Hipótesis: La bajada de retención registrada en la pieza con guiño a Venezuela (**103.2% frente a 109.9%**) es **muy poco fiable** debido a su muestra insuficiente (**N=1**).
---
### QUÉ PROBAR ESTA SEMANA
* **Gancho:** Redactar arranques de máximo 8 palabras (**«≤8» palabras**, retención a los 3 s del **110.2%**, **N=35**) e ir directos al grano, descartando fórmulas de 9 a 14 palabras (**106.0%**, **N=9**) o arranques desorientadores de tipo conflicto en marcha para los primeros 3 segundos.
* **Giro y ritmo de montaje:** Adelantar el giro argumental a los primeros 15 segundos (**«<15 s»**, retención a los 3 s del **116.5%**, **N=12**) e imprimir mayor dinamismo visual al guion planificando un corte picado de **«≥12» escenas** (**111.7%** a los 3 s, **N=19** frente al **107.5%** de 9-11 escenas, **N=25**).
* **Estructura y temática:** Acotar la duración de los guiones por debajo del minuto para evitar el tramo **«>60 s»** (**105.5%**, **N=15**) y priorizar tramas enfocadas en el ámbito **«dinero_de_casa»** (**113.7%**, **N=8**) bajo el formato tradicional de tipo **«jambo»** (**110.0%**, **N=33**).
