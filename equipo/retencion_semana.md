# Retención y gancho: lecciones para el Guionista (lo escribe `herramientas/retencion.py`)
Generado 01/01/2027 15:35 UTC · fuente: YouTube Analytics API · 74 piezas con retención de 307 publicadas (excluidas: 0).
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
## Por qué y qué probar (redactado por gemini-flash-latest con las cifras reales)
### POR QUÉ (Hipótesis de retención a los 3 s)
* **Giro temprano frente a giro tardío:** La regla de momento del giro «<15 s» marca un 116.5% frente al 106.7% del resto (N=12 vs 32). *Hipótesis:* anticipar el quiebre de la historia casi de salida obliga a plantear un detonante inmediato en los primeros compases, evitando introducciones lentas que provocan el deslizamiento del espectador.
* **Tipo de gancho:** El gancho de «conflicto_en_marcha» cae a un 106.5% frente al 115.0% en el resto (N=18 vs 14). *Hipótesis:* meter al espectador de golpe en una discusión de barrio sin situarle mínimamente le descoloca y genera fricción en los primeros 3 segundos.
* **Longitud del texto inicial:** Usar «≤8 palabras» en el gancho logra un 110.2% frente al 106.0% con 9-14 palabras (N=35 vs 9). *Hipótesis:* una frase concisa y directa al grano se procesa de forma instantánea antes de que el usuario decida pasar al siguiente vídeo.
* **Duración total y cadencia visual:** Las piezas de «>60 s» caen al 105.5% frente al 111.4% (N=15 vs 29), mientras que meter «≥12 escenas» sube al 111.7% frente al 107.5% (N=19 vs 25). *Hipótesis:* los guiones planteados para vídeos largos suelen dilatar la entrada, mientras que una estructura picada con más cortes imprime un ritmo visual ágil desde el primer segundo.
* **Temática e internacionalización:** El ámbito «dinero_de_casa» sube al 113.7% frente al 109.1% (N=8 vs 24), mientras que el guiño internacional a VE marca 103.2% frente a 109.9%, aunque este último dato es muy poco fiable (N=1; N<3). *Hipótesis:* los problemas cotidianos de pasta conectan de inmediato por pura identificación barrial frente a referencias externas no testadas.
---
### QUÉ PROBAR ESTA SEMANA (Para Guion)
* **Gancho:** Escribir arranques ultracortos de «≤8 palabras» (110.2% de retención a los 3 s; N=35) y centrarse en temáticas cotidianas como «dinero_de_casa» (113.7%; N=8), eliminando entradas en «conflicto_en_marcha» (106.5%; N=18).
* **Ritmo:** Estructurar el guion visualmente para alcanzar «≥12 escenas» mediante cambios de plano rápidos desde el inicio (111.7%; N=19) y recortar el metraje final para evitar duraciones de «>60 s» (105.5%; N=15) o «51-60 s» (106.5%; N=12).
* **Giro:** Meter el primer punto de giro o revelación en «<15 s» (116.5%; N=12), evitando posponer la sorpresa al tramo «15-30 s» (106.5%; N=21) o a más de 30 s (106.9%; N=11).
