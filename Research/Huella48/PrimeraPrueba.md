# Capilar 48 · Primer examen con el modelo fijado

**La primera versión aumentó la cobertura y añadió dos falsos positivos.** Se conserva como comparación. El análisis de los errores motivó [48B](PlanB.md). Los resultados siguientes corresponden a videos simulados en cuatro series independientes de los datos de entrenamiento. Hay 1.032 manos y 3.720 archivos. Los videos de una mano no son muestras independientes.

## Cómo leer las cifras

El reloj parte con el primer movimiento de retirada. Se considera que hay un cruce si el déficit óptico programado en el pulpejo llega a 0,10 dentro de los 10 s observados. Una **cifra tras el cruce** se emitió cuando ya había ocurrido el cruce, independientemente del error al fecharlo. La cobertura divide esas cifras por todos los cruces, incluidos los casos sin mapa. Un **acierto** exige además que el error absoluto sea menor de 0,50 s. Un **falso positivo** es cualquier cifra en ausencia de cruce o emitida antes de que ocurriera. Una fecha estimada demasiado temprana emitida después del cruce cuenta como error de tiempo. El error medio se calcula solo en cifras posteriores al cruce.

| Examen | Videos | Cruces | Cifras 47 → 48 | Aciertos 47 → 48 | Falsos 47 → 48 | Error medio de cada selección, s |
|---|---:|---:|---:|---:|---:|---:|
| Principal | 960 | 480 | 118 → 135 | 67 → 77 | 4 → 4 | 0,772 → 0,776 |
| Gradientes, luz y pausas | 576 | 384 | 137 → 160 | 73 → 83 | 2 → 2 | 0,656 → 0,667 |
| Detención suave y recorte | 384 | 192 | 31 → 38 | 15 → 20 | 3 → 3 | 0,539 → 0,536 |
| Intervención sobre velocidad | 1.800 | 1.200 | 285 → 343 | 175 → 211 | 24 → 26 | 0,538 → 0,537 |
| **Total** | **3.720** | **2.256** | **571 → 676** | **330 → 391** | **33 → 35** | **0,615 → 0,615** |

Las cifras correctas en el sentido temporal de emisión subieron del 25,3 % al 30,0 % de los cruces. Frente a las 571 cifras comunes, el error medio bajó de 0,615 a 0,596 s. La diferencia de medias por remuestreo emparejado de manos tuvo un intervalo percentil del 95 % de −0,030 a −0,008 s. Entre las 105 nuevas cifras tras el cruce, 48 acertaron a menos de medio segundo y el error medio fue 0,723 s. Los aciertos con demora adicional menor de 5 s pasaron de 285 a 329. Los plazos, el ruido y la gama de manos sintéticas determinan esta mezcla de casos.

En el conjunto principal, 5.000 remuestreos por mano dieron una ganancia de 17 cifras [9, 26] y de 10 aciertos [3, 18]. El error entre las 118 cifras comunes bajó de 0,772 a 0,748 s. Las 17 nuevas tuvieron error medio de 0,966 s, con 5 aciertos. A los 8 s, antes de la revisión tardía, ambos motores habían dado 85 cifras tras el cruce, con 54 y 58 aciertos y 3 falsos cada uno. La cobertura adicional llegó después.

## Cuánto aporta el espacio

**Dirección.** En 96 pares de igual recuperación media, el modelo tuvo mapa en los dos videos de 92 pares y ordenó bien 78. Los aciertos fueron 59/69 en gradientes laterales y 19/23 en los radiales. Al cambiar también la iluminación en uno de los videos, obtuvo 64/87. La orientación de una toma aislada con luz cambiada coincidió en 48/88. Comparar pares es una tarea más sencilla que inferir una dirección absoluta en un video desconocido. El simulador impone una dirección que no se ha demostrado en pacientes.

**Separación de luz y tejido.** En los pares a T90 fijo con luz diferente hubo 19/96 con dos cifras posteriores al cruce. La diferencia absoluta mediana entre tiempos fue 0,737 s y solo 3/19 difirieron menos de 0,25 s. En 47 fueron 16/96, con mediana de 0,570 s y 3/16 por debajo de 0,25 s. Como los pares leídos no son idénticos, la diferencia de medianas tampoco demuestra un deterioro causal. La estabilidad sigue siendo insuficiente.

**Ablación.** Al eliminar los descriptores espaciales nuevos y conservar las zonas anatómicas de referencia se obtuvieron 680 cifras, 391 aciertos y 35 falsos. Con el mapa completo se alcanzaron 676, 391 y 35. La diferencia de error medio en las cifras comunes fue −0,003 s, con intervalo de −0,013 a +0,007 s. Por tanto, estas pruebas no permiten atribuir la ganancia frente a 47 a la información espacial por sí sola.

**Anatomía.** Los 711 cierres de 48, incluidos los falsos, situaron el centro en el dedo objetivo según la escena simulada. Hubo 3.411 mapas utilizables. En 317.909 instantes con apoyo, el centro del mapa permaneció en el dedo objetivo. De 7.947.725 centros de parches, 7.648.812 cayeron sobre ese dedo, 24.412 sobre un vecino y los demás fuera de los dedos. Los contactos con el vecino aparecieron en 76 tomas y se concentraron en el anillo exterior. El núcleo de nueve puntos no invadió al vecino. Estas comprobaciones se refieren al dueño geométrico de cada posición, sin certificar que se estuviera viendo la misma célula de piel ni que el operador ya la hubiera despejado.

## Qué aporta el tiempo

En la intervención de 600 manos con dos velocidades, hubo dos cifras tras los cruces en 116 parejas de 48 frente a 89 de 47. El orden de ambos tiempos fue correcto en las 116 parejas evaluables de 48. La pendiente de las diferencias dentro de mano, forzada por el origen, fue 1,020 y el error absoluto medio del cambio fue 0,458 s. Faltó al menos una cifra comparable en 484 parejas.

| T90 programado | Cruces | Cifras 47 → 48 | Aciertos de 48 |
|---|---:|---:|---:|
| Menos de 2 s | 242 | 110 → 112 | 82 |
| 2 a <4 s | 652 | 268 → 288 | 202 |
| 4 a <6 s | 693 | 177 → 226 | 87 |
| 6 a <8 s | 385 | 16 → 50 | 20 |
| 8 a 10 s | 284 | 0 → 0 | 0 |

En pausas con reanudación, la cifra fue posterior al cruce en 43 de 240 tomas, pero solo 3 cumplieron la precisión solicitada. Los dos videos de cada pareja de pausa y detención de la serie espacial compartieron exactamente los cuadros previos a la reanudación. En los 96 pares, ninguno de los dos motores cerró en ese prefijo común.

**Sensibilidad a los extremos.** En un análisis separado, se utilizó la curva ideal del simulador sin ruido ni cámara. Si se toma como rango total lo que varía entre 0,50 y 9,80 s, el cruce aparente se atrasa una mediana de 0,316 s en los rellenos de menos de 2 s y se adelanta 1,851 s en los de 8 a 10 s. En estos últimos ninguno de los 284 casos queda por debajo del error de 0,50 s con esa regla. La propia regla fabrica un cruce en las 1.080 detenciones con cambio visible y en los 96 casos aún activos al terminar. Esta prueba ilustra el sesgo de normalizar por los extremos visibles. Los errores de esta prueba no se atribuyen al lector. En 48, de las 284 abstenciones de 8 a 10 s, 239 tenían evidencia ambigua, 32 carecían de mapa y 13 fallaron otros controles.

## Por qué se conserva el reposo

Cambiar únicamente el control de reposo de la vía adicional por una copia de la cola del registro hizo pasar los falsos de 4 a 43 en la serie principal y de 35 a 275 en el conjunto. Los descriptores de fecha se mantuvieron invariables. El reposo puede vetar un cierre aunque no cambie el reloj. Usar la propia cola como verificación independiente introduce una circularidad.

En las 600 detenciones del desafío adicional, 47 emitió 23 cifras falsas y 48 emitió 25. Las 25 se repartieron en 16/300 detenciones planas y 9/300 suaves. Hubo además una emisión prematura en una toma que sí cruzaba, común a ambas versiones. El objetivo de cero cierres en 600 detenciones no se alcanzó.

Los 711 cierres de 48 se reprodujeron en archivos cortados físicamente en la fecha de emisión. Se alteraron también los cuadros posteriores en 173 casos sin modificar su resultado. Estas verificaciones prueban reproducibilidad de esos prefijos, sin garantizar exactitud de la medición.

[Resultados completos](datos/Resultados48.json) · [Trayectorias](datos/Anatomia48.json) · [Sensibilidad al recorte](datos/Limites48.json) · [Método](Metodo.md)
