# Capilar · ¿cambia el contraste o cambia el tiempo?

15 de diciembre de 2026. Comparación de dos revisiones opcionales del T90 en videos simulados. Se midieron 2.800 escenas distintas y se analizaron 400 copias de 200 de ellas. Son 3.200 archivos. Las copias se describen aparte.

## Qué se prueba

El motor conserva la retirada del operador como inicio, el pulpejo identificado y el instante en que la señal conjunta alcanza el 90 % de recuperación. A veces las cuatro zonas presentan intensidades de color distintas aunque recuperan el color a la vez. Fable 5.2 sugirió contrastar el instante por zona y medir la dispersión. La implementación utiliza las curvas ya normalizadas de cada zona junto con las muestras RGB. Las condiciones exactas se congelaron en [puente.py](puente.py).

1. Se exige identidad fiable, meseta estable, tiempo de observación suficiente, trayectoria consistente y ausencia de alertas de destello o luz variable. La segunda referencia de meseta queda excluida. Se reutilizan los pesos de la ronda 20. La diferencia con el ajuste no puede superar 0,40 s.
2. A cada lado del T90 se examina una ventana entre 0,18 y 0,40 s. En al menos tres de cuatro zonas, la mediana de la palidez residual debe pasar de al menos 10,3 % a como máximo 9,7 %. En cada una se exigen muestras con cambio de color a ambos lados, separadas por un máximo de 0,32 s. Si el reloj salta más de 0,105 s dentro de la ventana se descarta la adición.
3. En esas mismas zonas se interpola el primer cruce. Cada voto requiere una diferencia de hasta 0,20 s con el conjunto. La mediana de los votos debe quedar a 0,10 s o menos del cruce común y la desviación absoluta mediana tampoco puede superar 0,10 s. Este criterio mide concordancia. Las zonas comparten iluminación, dedo y cámara y pueden equivocarse juntas.

El simulador dibuja piel, textura, presión y retirada directamente a 162 × 288 o 324 × 576. La resolución se asigna a escenas distintas, así que comparar sus cifras no permite aislar el efecto causal del tamaño. Se varían las curvas de recuperación, la presencia y el color del guante, los dedos vecinos, el movimiento, la exposición, la frecuencia de muestreo y las pausas artificiales. Un reloj correcto puede coincidir con cuadros visualmente idénticos.

## Ensayo inicial

| Grupo | Completos | Cifra o intervalo | Cifras previas → propuestas | Aciertos de la propuesta | Mayor error añadido |
|---|---:|---:|---:|---:|---:|
| Lote A | 480 | 223 | 50 → 55 | 54 | 0,284 s |
| Réplica B | 240 | 106 | 12 → 12 | 12 | — |
| Originales de A con copia | 130 | 63 | 13 → 15 | 14 | 0,182 s |
| Copias HEVC | 130 | 48 | 3 → 4 | 4 | 0,216 s |
| Copias H.264 | 130 | 53 | 2 → 3 | 1 | 0,162 s |

**El ensayo inicial falló.** La réplica de 400 escenas a la resolución menor, con otra distribución de compresión, contraste y pausas, no recuperó cifras. Las ganancias de HEVC y H.264 proceden de una sola maniobra (0068). Los 360 controles originales y las 102 copias de control no produjeron cifras ni intervalos. Los 120 cortes y sus 38 copias no produjeron cifras. En 46 cortes originales y 14 copias hubo intervalos. El protocolo excluye estos casos del denominador de recuperaciones completas.

### Errores anteriores que conserva la propuesta

| Escena | Archivo | T90 de referencia | T90 observado | Error de inicio | Retraso del final |
|---|---|---:|---:|---:|---:|
| 0244 | Original | 3,288 s | 3,852 s | 0,000 s | 0,563 s |
| 0500 | H.264 | 8,084 s | 8,960 s | 0,000 s | 0,876 s |
| 0676 | H.264 | 1,566 s | 2,086 s | 0,000 s | 0,520 s |

Las dos copias H.264 tenían un operador con guante azul. Una contenía tres dedos y pausas. Sus originales se desviaron 0,271 y 0,209 s respectivamente. La diferencia se produjo al situar el final. Aquí el error de cada instante se mide con toda la precisión interna antes de redondear, de ahí posibles diferencias de una milésima. Dos casos no bastan para atribuir el fallo al guante o al códec.

[Plan inicial](Plan.md) · [Datos iniciales](ensayo.json) · [Plan de confirmación](Confirmacion.md) · [Reproducción y definiciones](Reproducir.md)

## Confirmación con dos lotes de igual diseño

Se mantuvieron los criterios de lectura congelados. La nueva prueba cumplió el plan de confirmación, con ganancias en ambos lotes y en las dos resoluciones. La revisión experimental de macOS y del prototipo de iPhone incorpora la regla. El resultado principal, el intervalo y el CSV se conservan.

| Escenas completas | Videos | Cifras antes → ahora | Cifras con error < 0,50 s ahora |
|---|---:|---:|---:|
| Lote A | 480 | 48 → 53 | 52 |
| Lote B | 480 | 34 → 35 | 33 |
| Total | 960 | 82 → 88 | 85 |
| 162 × 288 | 463 | 31 → 32 | 31 |
| 324 × 576 | 497 | 51 → 56 | 54 |
| Con guante | 480 | 38 → 42 | 40 |
| Sin guante | 480 | 44 → 46 | 45 |
| Varios dedos | 480 | 38 → 41 | 40 |
| Un dedo | 480 | 44 → 47 | 45 |
| Con pausas simuladas | 245 | 29 → 31 | 29 |
| Sin pausas simuladas | 715 | 53 → 57 | 56 |
| T90 menor de 3 s | 289 | 36 → 40 | 38 |
| 3 a menos de 5 s | 193 | 20 → 20 | 20 |
| 5 a menos de 7 s | 193 | 16 → 17 | 17 |
| 7 s o más | 285 | 10 → 11 | 10 |

Los desgloses se solapan entre sí. En 425 de los 960 videos completos hubo lectura (44,3 %), con 88 cifras y 337 intervalos en el perfil experimental. Los 535 restantes se rechazaron. Las tres causas de rechazo más frecuentes fueron cambios simultáneos en los canales de color (107), discordancia entre las mitades del pulpejo (88) y posible destello local (58). Cada motivo describe lo que detectó el algoritmo. La lista no implica que todos los destellos sospechados fueran reales.

Las cifras con error menor de medio segundo pasaron de 79 a 85. El error absoluto medio de las cifras pasó de 0,188 a 0,184 s. Las seis nuevas tuvieron una media de 0,131 s y un máximo conservador de 0,266 s. Persistieron tres errores de al menos medio segundo en recuperaciones completas, con un máximo de 0,630 s. La decisión principal de la aplicación siguió entregando 41 cifras y 39 aciertos. Ninguno de los 160 cortes recibió cifra, aunque 56 dieron intervalos.

**Un control produjo una cifra falsa antes y después de la ampliación.** El control 0736 del lote B de confirmación (semilla de lote 4041000041) simula un reflejo localizado en una escena de dos dedos sin guante y sin recuperación. Fuentes19 admitió 1,88 s y el resultado principal conservó un intervalo. Incluso el contraste temporal entre cuadrantes fue concordante. El candidato nuevo por sí solo no habría aceptado esa medición. El panel experimental conserva las decisiones previas y advierte que un reflejo puede imitar el relleno. El control queda documentado para probar un futuro detector de iluminación con otros lotes independientes. El resultado es 1/480 falsos positivos puntuales en esta prueba, sin incremento.

## Balance y límites

En las 1.680 recuperaciones originales de todos los ensayos de esta ronda, la revisión pasó de 144 a 155 cifras. Los aciertos pasaron de 140 a 151. Las once cifras añadidas cumplieron el objetivo. El error absoluto medio pasó de 0,182 a 0,178 s. La tasa de cifras falsas se mantuvo en 1/840 controles originales. Los resultados agregados son descriptivos. Los ensayos no tienen la misma distribución y la réplica inicial no mejoró. La mejora en copias corresponde a una sola escena, por lo que la evidencia de generalización a compresión es escasa. Once adiciones son insuficientes para establecer una garantía por video.

En Mac se verificaron 490 lecturas del ensayo inicial con una nueva decodificación y se contrastaron las 482 de confirmación con la implementación Python sobre las mismas señales. Las decisiones coincidieron. Pasaron cinco patrones RGB, cinco videos de referencia y pruebas específicas de pausas, pendientes, falta de muestras y avisos de seguimiento. La compilación de iOS es genérica sin firma. No se ha comprobado en el teléfono físico. No hay validación clínica.

[Datos de confirmación](confirmacion.json) · [Cómo ejecutar las pruebas](Reproducir.md)
