# Capilar 31 · Repetibilidad y color al final de la grabación

**Resultado útil.** Combinar el color observado en dos momentos permitió medir mejor las recuperaciones de 8 s o más. En el último examen sintético, de 214 lecturas en ese tramo, 49 acertaron con la ventana corta y 99 con la combinación adaptativa. En el tramo de 6 a menos de 8 s se perdieron cuatro aciertos. El método sigue en el laboratorio. No se han cambiado los lectores de macOS ni del iPhone.

[Plan previo al examen](Plan.md) · [Protocolo de adaptación](Adaptacion.md) · [Ronda 30](../Ritmo30/README.md)

## Lectura de los resultados

La medición comienza con el primer movimiento de retirada del operador. El objetivo es estimar cuándo se ha recuperado el 90 % de la señal de perfusión del pulpejo de la persona evaluada. El simulador conoce ese instante. Los modelos reciben los fotogramas y su reloj. Cada predicción se obtiene de un solo archivo, sin etiquetas, información de la familia, cámara simulada, forma de curva ni estimación humana.

Una cifra en una recuperación es una lectura. Un error absoluto estrictamente menor de 0,50 s es un acierto. Toda cifra en un control sin recuperación cuenta como falso positivo. La cobertura se calcula sobre las recuperaciones, incluidos los rechazos. El error absoluto medio se calcula entre las lecturas. Un sesgo negativo significa adelanto.

Se generaron 10.628 MP4. Las tres pruebas responden preguntas diferentes, por lo que se presentan por separado.

| Prueba | Desarrollo nuevo | Recuperaciones primarias | Controles primarios | Réplicas de examen |
|---|---:|---:|---:|---:|
| 1 · Estabilidad del reloj | 1.476 | 2.304 | 1.176 | 1.160 |
| 2 · Cambiar el color final en el mismo archivo | 0 | 960 | 240 | 0 |
| 3 · Aprender a combinar dos ventanas | 1.632 | 1.344 | 336 | 0 |

Se mantuvo el detector congelado de 30. **La igualdad de cobertura y de falsos positivos dentro de cada comparación se impuso por diseño** y se comprobó por archivo. No es una mejora de detección. La tasa de 1,90 % de la ronda anterior correspondía a otros controles. Los intervalos de los cambios se calcularon con 10.000 remuestreos de familias completas dentro de cada banco. La simulación no demuestra rendimiento clínico, superioridad frente a personas ni equivalencia entre dispositivos.

## 1 · Estabilidad sin borrar diferencias reales

El lector nuevo incorpora contrastes cromáticos entre centro, anillo y falange a dos escalas temporales. Recibe también el color sin proyectar. Se entrenaron tres redes con 8.015 trayectorias positivas de formación procedentes de las rondas 27 a 30. El testigo y el modelo pareado compartieron arquitectura, semilla, lotes y 989 repeticiones utilizables. El pareado penalizó las diferencias de tiempo y de distribución acumulada entre dos versiones con distinto ruido. La tercera red también varió el ritmo de la parte tardía de la señal y de su etiqueta conjuntamente.

El banco de selección eligió 25 % del tiempo de 30 y 37,5 % de cada red pareada. Se calibraron intervalos con una señal por familia admitida, con semilla fija y rango 93 de 102. La decisión de emitir una cifra se toma antes de aplicar el reloj nuevo. [Selección de modelos](datos/seleccion31.json) · [Resultados del primer examen](datos/Resultados.json).

| Indicador en 420 familias nuevas | 30 | 31 |
|---|---:|---:|
| Lecturas / 2.304 | 1.489 · 64,6 % | 1.489 · 64,6 % |
| Aciertos / lecturas | 698 · 46,9 % | 725 · 48,7 % |
| Aciertos / todas las recuperaciones | 30,3 % | 31,5 % |
| Error absoluto medio | 0,888 s | 0,880 s |
| Falsas alarmas / 1.176 controles | 7 · 0,60 % | 7 · 0,60 % |
| Aciertos en 752 lecturas de T90 ≥ 6 s | 286 | 301 |
| Aciertos en 276 lecturas de T90 ≥ 8 s | 72 | 69 |
| Aciertos con guantes y un dedo vecino, entre 269 lecturas | 137 | 146 |

El cambio de aciertos entre lecturas fue de +1,81 puntos porcentuales con intervalo del 95 % de −0,26 a +3,89. La diferencia de error medio fue de −0,008 s con intervalo de −0,028 a +0,013 s. Ambos incluyen cero. De los 815 rechazos con señal, 240 se debieron al seguimiento y 575 al detector. Se observaron falsos positivos en seis familias de 420. La cota binomial unilateral del 95 % por familia es 2,80 % si son intercambiables. Una fracción observada de controles por debajo del 1 % en un banco no garantiza ese rendimiento en otros.

### Repeticiones con otro ruido

De 768 pares con señal, 439 dieron dos cifras, 206 ninguna y 123 sólo una. Entre estos 123, siete perdieron seguimiento en un miembro. El detector rechazó el otro miembro de los 116 restantes pese a contar con seguimiento. La decisión permanece fija entre versiones. En 392 pares de controles hubo dos pares con dos falsas alarmas y uno con una sola.

| Indicador en los mismos pares | 30 | 31 |
|---|---:|---:|
| Cambio absoluto mediano por ruido | 0,371 s | 0,319 s |
| Cambio absoluto medio | 0,544 s | 0,475 s |
| Percentil 95 del cambio | 1,678 s | 1,458 s |
| Pares con cambio inferior a medio segundo | 268 / 439 | 285 / 439 |
| Pendiente de respuesta ante cambio real de T90 con inicio común | 0,481 | 0,458 |
| Percentil 95 dividido por la pendiente | 3,49 s | 3,19 s |

La diferencia de medianas tuvo un intervalo del 95 % de −0,100 a −0,011 s. Para el percentil 95 fue de −0,506 a +0,005 s. En 116 pares admitidos de los 192 pares extremos con inicio común, una diferencia real media de 4,17 s se reflejó en 2,00 s con 30 y 1,89 s con 31. La caída de la pendiente fue de −0,023 (intervalo de −0,040 a −0,006). La estabilidad mejoró en parte a costa de sensibilidad temporal.

La comparación controlada respalda esa cautela. La penalización redujo la mediana de 0,409 a 0,335 s frente al testigo pero también redujo la pendiente de 0,487 a 0,448 y los aciertos de 690 a 683. El éxito conjunto previsto en el plan quedó pendiente.

## 2 · Intervención sobre el color de referencia

Fable 5.2 recibió código y resultados sintéticos para revisión, con esfuerzo máximo solicitado. Señaló que la mediana de los últimos 1,4 s puede ocultar déficit residual y propuso contrastar la repetibilidad con la respuesta a cambios reales. Astra diseñó e implementó la comparación y tomó la decisión de mantener los métodos en investigación.

El [diagnóstico de desarrollo](datos/ancla.json) estimó un adelanto aparente de 1,32 s en 114 lecturas de 8 s o más si se usara como reposo el déficit verdadero de la ventana final. El adelanto observado fue 1,45 s. La asociación podía depender de la forma de la curva. A continuación se varió la referencia dentro de cada uno de 1.200 MP4 nuevos, sin utilizar la duración verdadera para elegir el estimador.

El lector localiza la retirada dentro de los primeros 10 s y fija la geometría y la admisión en una ventana corta. Se mantiene el mismo seguimiento inicial y se vuelve a localizar la misma plantilla para medir el color entre 22,6 y 24 s tras la retirada. Sólo se sustituye la referencia de color. Las medianas de los últimos instantes observados fueron 13,95 y 23,92 s. Hubo referencia larga utilizable en las 586 lecturas. Se produjo una falsa alarma en 240 controles. [Resultados del cambio de ventana](datos/Ventanas.json).

| T90 | Lecturas | Aciertos de 31 con 14 s | Aciertos de 31 con 24 s | Error absoluto medio con 14 → 24 s |
|---|---:|---:|---:|---:|
| Menos de 6 s | 300 | 167 | 171 | 0,724 → 0,707 s |
| 6 a menos de 8 s | 151 | 70 | 44 | 0,805 → 1,021 s |
| 8 s o más | 135 | 23 | 56 | 1,521 → 0,989 s |
| Todas | 586 | 260 | 271 | 0,918 → 0,853 s |

El sesgo de los rellenos de 8 s o más fue de −1,430 s con 30 y la ventana corta y de −0,298 s con 31 y la larga. Su magnitud cayó a menos de la mitad. Con 31 contra sí mismo pasó de −1,480 a −0,298 s. El propio 30 con la ventana larga obtuvo un sesgo de −0,064 s y 43 aciertos. Un sesgo cercano a cero puede coexistir con errores individuales grandes. En el tramo de 6 a menos de 8 s, el sesgo de 31 cambió de −0,296 a +0,554 s. No se justifica elegir siempre la referencia más tardía.

## 3 · Referencia adaptativa en escenas nuevas

La [prueba adicional](Adaptacion.md) utilizó 144 familias nuevas para entrenamiento y 60 para calibración. Se compararon, en seis particiones separadas por familia, dos modelos logísticos y un conjunto de árboles. Ganaron los árboles. También se ajustó una mezcla constante que asignó el 52,94 % del peso a la referencia larga. Se calibró el intervalo con una señal por familia admitida, en 46 familias. El estimador calcula un peso por archivo con las dos estimaciones, desacuerdo entre redes, cambios de color entre ventanas, pendiente y ruido de la cola. La predicción no puede salir del intervalo entre las dos estimaciones. Si la referencia larga falta, conserva la corta. [Selección](datos/comparacionL.json) · [Examen final](datos/Adaptacion.json).

En las 168 familias del examen final hubo 877 lecturas de 1.344 recuperaciones (65,3 %) y tres falsas alarmas en 336 controles (0,89 %). Todos los casos admitidos disponían de referencia larga. En 111 señales faltó seguimiento y en 356 el detector se abstuvo pese al seguimiento. Ningún lector alcanzó aún el 90 % de cobertura o el 90 % de aciertos entre cifras.

| Estrategia | Aciertos / 877 | Aciertos entre cifras | Error absoluto medio | Errores ≥ 2 s |
|---|---:|---:|---:|---:|
| 30 con 14 s | 407 | 46,4 % | 0,890 s | 108 |
| 31 con 14 s | 398 | 45,4 % | 0,909 s | 100 |
| 31 con 24 s | 381 | 43,4 % | 0,882 s | 81 |
| 31 con mezcla fija | 440 | 50,2 % | 0,806 s | 74 |
| 31 adaptativo | 447 | 51,0 % | 0,786 s | 70 |

| Duración | Lecturas | 31 corto | 31 largo | Mezcla fija | Adaptativo | Error medio corto → adaptativo |
|---|---:|---:|---:|---:|---:|---:|
| Menos de 6 s | 433 | 242 | 226 | 245 | 245 | 0,724 → 0,736 s |
| 6 a menos de 8 s | 230 | 107 | 67 | 95 | 103 | 0,795 → 0,757 s |
| 8 s o más | 214 | 49 | 88 | 100 | 99 | 1,407 → 0,920 s |

El adaptativo acertó en el 33,3 % de todas las recuperaciones frente al 29,6 % del lector corto de 31. Entre las lecturas ganó 112 aciertos y perdió 63. La mejora fue de 5,59 puntos porcentuales (IC del 95 % de 2,91 a 8,24). El error absoluto medio bajó 0,123 s (intervalo de 0,087 a 0,160 s de reducción). Con las cámaras que mezclan canales pasó de 79 a 89 aciertos en 182 lecturas.

**El beneficio principal provino de combinar ventanas.** El adaptativo superó a la mezcla fija en siete aciertos. La diferencia fue de +0,80 puntos entre lecturas (intervalo de −1,06 a +2,64). El error medio sí bajó 0,020 s (intervalo de 0,010 a 0,030 s de reducción). Aún falta demostrar una ventaja clara en aciertos sobre una mezcla simple.

Quedó pendiente el objetivo de proteger el tramo de 6 a menos de 8 s. Allí hubo cuatro aciertos menos que con la referencia corta aunque mejoró el error medio. El intervalo nominal del 90 % cubrió el 94,9 % de las lecturas en el examen completo, con anchura mediana de 4,12 s. No aporta una garantía individual de medio segundo. El intervalo y la referencia larga en grabaciones incompletas requieren evaluación aparte.

## Eficiencia y reproducción

En el Mac Apple M5 Max se midieron en caliente 24 archivos sintéticos de desarrollo con 30 y 31, alternando el orden. Medianas de 0,086 y 0,084 s. En otros 24 archivos con seguimiento largo, el adaptativo tardó una mediana de 0,106 s. Los videos son de 108 × 192 píxeles. Estas medidas no permiten inferir velocidad en un iPhone ni en material de alta resolución. [Detalle de tiempos](datos/Coste.json).

El visor local Capilar31.html compara los tres bancos de examen y permite explorar cuatro pares de ruido ilustrativos. Los videos incrustados son sintéticos. El análisis individual normal se ejecuta con el primer comando de lectura. El segundo sirve para ensayos con retirada en los primeros diez segundos y seguimiento largo.

Ejecutar desde `Research/Estabilidad31` en el entorno original del laboratorio. Los nombres de salida deben ser nuevos.

```bash
export PYTHON="$PWD/../../../work/env/bin/python"
"$PYTHON" analizar31.py /ruta/al/video.mov /ruta/a/resultado.json
"$PYTHON" analizar_adaptativo31.py /ruta/al/video.mov /ruta/a/adaptativo.json
./verificar.sh
```

El código usa las dependencias de la [ronda 30](../Ritmo30/README.md), sus datos de formación y modelos anteriores en build, junto con Node y FFmpeg. Los pesos binarios, cachés y grabaciones permanecen fuera de Git. La verificación revisa manifiestos, separación por familia, pares, detección, predicciones, intervalos y tablas. Reabre una muestra de 103 videos para comparar lector individual y lote. El visor se comprueba con pruebas de JavaScript sobre los datos, los filtros y los controles de reproducción simulados.

La receta `./reproducir.sh` reconstruye la ronda en otro directorio usando los artefactos previos. Se ejecutaron las etapas por separado y se repitió la evaluación con los pesos congelados. No se repitió el entrenamiento completo desde cero. Una réplica con Metal puede diferir numéricamente y genera sus propios manifiestos.

## Decisión

Mantener el modelo en investigación y conservar la mezcla fija como comparador obligatorio de la siguiente prueba. Hay que distinguir cuándo el color sigue cambiando por recuperación y cuándo cambia por deriva de la cámara. Se necesita una prueba con sesiones, personas y dispositivos separados, referencias independientes y controles reales. No se recomienda cambiar la duración de grabación clínica ni sustituir la aplicación instalada basándose en este simulador.
