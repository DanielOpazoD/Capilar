# Cruce observado y ajuste experimental del T90

14 de diciembre de 2026 · Capilar 2.1.6 para macOS · Ensayos de ingeniería

**Conclusión.** Conservar el cruce al 90 % como referencia principal y el ajuste en paralelo. El ajuste redujo el error medio en los vídeos habituales con ambos cálculos disponibles. En la última prueba independiente, con una componente lenta y el final cortado, ambos métodos se adelantaron y el ajuste obtuvo mayor error. Los datos no respaldan sustituir el método principal ni mostrar un límite inferior garantizado.

## Antes y después

Se compara la versión base 88ca7d2 con la regla final de 4e90736. Se cuentan todas las respuestas, incluso cuando la interfaz solo da un intervalo. Cada variante de vídeo cuenta una vez. Las variantes de una escena, los pares corto y largo y las sucesivas ejecuciones no son observaciones independientes. Se excluye la serie de calibración de estos totales.

| Lote | Maniobras | Lecturas antes | Lecturas después | Cifras puntuales | Controles | FP antes | FP después |
|---|---:|---:|---:|---:|---:|---:|---:|
| Serie 8 habitual | 720 | 347 | 349 | 4 | 1.020 | 1 | 1 |
| Dos componentes y deriva de color | 240 | 82 | 82 | 1 | 320 | 2 | 2 |
| Grabación breve | 80 | 39 | 39 | 0 | — | — | — |
| Guía de grabación y controles prolongados | 80 | 32 | 33 | 2 | 60 | 0 | 0 |
| Dos componentes con pesos variables | 400 | 88 | 88 | 0 | 160 | 2 | 2 |
| Último ensayo independiente de cortes | 120 | 20 | 21 | 0 | 80 | 0 | 0 |
| **Total** | **1.640** | **608** | **612** | **7** | **1.640** | **5** | **5** |

La cobertura de cualquier lectura pasó del 37,1 % al 37,3 %. De las 612, **605 fueron solo intervalos**. Las cuatro nuevas lecturas son intervalos en clips con guante. En las muestras compartidas se comprobó la igualdad exacta de la retirada, el despeje, el pico visible, las coordenadas y el cruce. No mejoró la precisión del cruce existente en esas muestras. La restricción para presentar una cifra es mucho más exigente que en la versión anterior.

Los [cinco falsos positivos](resultados/controles.csv) aparecen en los mismos controles con ambas versiones. Dos son recuperaciones desincronizadas y tres son cambios asimétricos en escenas con varios dedos. Ninguno recibió una cifra puntual. El aviso de meseta protege la presentación pero no resuelve el error de detección. No se detectaron nuevos falsos positivos en estos lotes. Esto no establece la tasa de error en personas.

En la [serie 8](resultados/comparacion.csv) la cobertura pasó del 48,2 % al 48,5 %. Con etiqueta explícita de guante pasó de 243 a 245 de 512. Sin guante quedó en 57 de 128. El subconjunto con varios dedos permaneció en 149 de 336. Estos grupos se superponen. Se cumplieron a la vez el criterio temporal, la localización y la exclusión del operador en 340 de 720, frente a 338 anteriormente. La referencia de duración se cuenta desde el primer movimiento observable de la simulación.

## Precisión de los dos métodos

El error absoluto medio se calcula en los mismos vídeos con ambos métodos disponibles. La columna de intervalos indica cuántas referencias programadas quedaron dentro del rango mostrado de cada método, sobre todas las lecturas disponibles para ese método.

| Lote | Pares calculables | Error del cruce | Error del ajuste | Intervalos del cruce | Intervalos del ajuste |
|---|---:|---:|---:|---:|---:|
| Habitual | 338 | 0,137 s | 0,100 s | 340/349 | 323/338 |
| Dos componentes | 65 | 0,903 s | 0,721 s | 51/82 | 42/65 |
| Breve | 36 | 0,224 s | 0,235 s | 39/39 | 36/36 |
| Guía | 30 | 0,785 s | 0,266 s | 30/33 | 30/30 |
| Pesos variables | 57 | 0,993 s | 0,784 s | 56/88 | 34/57 |
| Cortes independientes | 14 | 1,549 s | 1,590 s | 8/21 | 1/14 |

En la serie habitual, al agrupar las variantes, el intervalo del cruce cubrió todas las variantes con lectura en 131 de 139 escenas. El ajuste lo hizo en 123 de 136. Las amplitudes medianas fueron 0,854 y 0,577 s. En los pares de esta serie se produjeron cinco errores mayores de 0,5 s con cada método.

**La incertidumbre técnica no cubre bien el error de modelo.** En los [pares recortados](resultados/pares.csv), solo 6 de 29 intervalos cortos contenían el cruce del vídeo largo. En la [segunda familia](resultados/pares_confirmacion.csv) fueron 8 de 26. Los dos análisis comparten cámara, oclusión y cambios de color, y pueden coincidir en una estimación equivocada. Una toma nueva con un final más largo permite comprobar la estabilización. Los [80 pares de la guía](resultados/grabacion.csv) dieron más mesetas observables con la toma larga, pero menos lecturas totales. Los conjuntos con lectura disponible difieren. No puede atribuirse al tiempo de grabación la diferencia de errores medios entre esos grupos.

## Laboratorio de señal

Se programaron 1, 2, 3 y 5 s con grabaciones de 1, 1,5, 2 y 3 veces cada duración, a 30 cuadros/s sin oclusión. Se probaron exponentes 0,85, 1 y 1,7. Hay una realización sin ruido y 12 con ruido del 2 % por combinación. Los 624 ensayos incluyen 45 rechazos del núcleo anterior al cálculo de la meseta. Los rechazos se contabilizan por separado. El margen es el mayor entre 0,15 s y el 5 % del tiempo programado.

| Ruido | Ensayos | Rechazos | Solo intervalo | Con cifra | Fuera de margen antes | Cifras fuera después | Error cruce | Error ajuste |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 % | 48 | 3 | 30 | 12 | 20 | 0 | 0,303 s | 0,004 s |
| 2 % | 576 | 42 | 472 | 65 | 240 | 0 | 0,323 s | 0,064 s |

La regla de presentación se desarrolló con este laboratorio. Las 77 cifras dentro de margen no equivalen a 624 tiempos correctos. En esta familia, el ajuste comparte la forma matemática con el simulador. Los resultados de las mezclas muestran el límite de esa coincidencia. Consulta las [624 filas](resultados/laboratorio.csv).

## Qué cambió entre iteraciones

1. El primer motor permitió una cifra en dos vídeos cortados con componente lenta. [Resultados iniciales](resultados/inicial/pares.csv).
2. Exigir más seguimiento eliminó esas dos cifras. En otro lote, una escena de tres dedos y guante azul con reposo aparentemente concordante dio una cifra 2,14 s demasiado corta. [Segunda evaluación](resultados/segunda/confirmacion.csv).
3. Se eliminó la excepción que reducía el seguimiento por coincidencia con el reposo. Se volvió a ejecutar el motor y se añadió un [lote independiente](resultados/cortes.csv) de 120 cortes y 80 controles. No hubo cifras ni mesetas confirmadas en esos cortes. La mala cobertura de los intervalos sigue sin resolverse. Esta última prueba no verifica la sensibilidad con tomas completas.

Solo el último lote se mantuvo separado hasta cerrar la tercera iteración. Los anteriores pasan a ser regresiones. Cinco vídeos externos de uña fueron rechazados al probar el modo Pulpejo. Ni esos negativos ni un ejemplo personal sin tiempo de referencia permiten estimar la exactitud en personas. No se midió superioridad sobre observadores humanos. La aplicación es experimental.

[Detalles del método, diccionario CSV y reproducción](README.md)
