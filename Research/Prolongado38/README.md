# Capilar 38 · Precisión del T90 en rellenos prolongados

**El error absoluto medio bajó un 42,1 % en los mismos 147 cortes medidos** cuando la grabación terminó de 1 a 4,5 s después del T90. Los aciertos con error menor de medio segundo pasaron de 11 a 43. El lector se abstuvo en 813 de los 960 cortes y se adelantó al menos medio segundo en 86 de las 147 cifras. Con solo 1 s adicional acertó una vez en 320 videos.

Esta versión es un lector experimental para el Mac. Se evaluó en simulaciones. La aplicación distribuida de macOS, el proyecto para iPhone y la guía de grabación siguen igual. Aún falta demostrar la precisión en grabaciones reales. Estos resultados no justifican acortar las tomas ni activar una parada automática.

## Qué se contó

- **T90** es el tiempo desde el primer movimiento de retirada del dedo del operador hasta el 90 % de recuperación del color del pulpejo presionado. La referencia temporal de evaluación procede de la curva del simulador. El lector recibe los cuadros hasta el instante de corte y vuelve a localizar el dedo y el inicio en cada corte.
- **T99** aproxima la recuperación casi completa en el simulador. Se usa para definir una segunda forma de terminar el video. La cifra buscada sigue siendo el T90. Las pruebas tras T99 dan más tiempo al algoritmo. En ningún caso el lector recibe los tiempos verdaderos ni el margen de grabación.
- Un **acierto** exige error absoluto estrictamente menor de 0,50 s. La cobertura divide las cifras por los cortes disponibles. El error absoluto medio y la proporción de aciertos entre cifras se calculan sobre las lecturas emitidas. Una cifra en un control, una recuperación estancada por debajo del 90 % o un corte previo al T90 cuenta como falsa alarma.
- Las reglas y los pesos quedaron fijados antes de puntuar 38 en el examen. Se conservaron las decisiones de admisión de 37. Una opción de confirmación adicional puede vetar una lectura. [Plan](Plan.md) · [Política](datos/politica.json) · [Huellas del código](codigo38.sha256) · [Huellas del modelo](congelado38.sha256).

## Examen principal

320 manos distintas con T90 entre 10 y 16 s, con un control óptico emparejado por mano y una recuperación corta adicional en 120 de ellas. Cada fila corresponde a una duración del video. Las filas comparten manos. Se excluyeron 103 cortes tras T99 por superar 40 s de archivo y los 103 controles correspondientes. Eso puede favorecer a las recuperaciones más rápidas entre las disponibles tras T99. No se comparan los dos grupos como si fueran idénticos.

| Final de la grabación | Cifras / cortes | Cobertura | Aciertos 37 → 38 | Error medio absoluto 37 → 38 | Errores ≥ 1 s 37 → 38 |
|---|---:|---:|---:|---:|---:|
| T90 + 1 s | 21 / 320 | 6,6 % | 0 → 1 | 2,722 → 1,621 s | 20 → 13 |
| T90 + 3 s | 53 / 320 | 16,6 % | 5 → 19 | 2,070 → 1,196 s | 41 → 22 |
| T90 + 4,5 s | 73 / 320 | 22,8 % | 6 → 23 | 1,942 → 1,112 s | 52 → 31 |
| **Tres cortes tras T90** | **147 / 960** | **15,3 %** | **11 → 43** | **2,100 → 1,215 s** | **113 → 66** |
| T99 + 1 s | 69 / 297 | 23,2 % | 14 → 29 | 1,483 → 0,800 s | 47 → 20 |
| T99 + 3 s | 61 / 284 | 21,5 % | 13 → 27 | 1,560 → 0,786 s | 39 → 17 |
| T99 + 4,5 s | 52 / 276 | 18,8 % | 12 → 28 | 1,555 → 0,721 s | 35 → 15 |
| **Tres cortes tras T99** | **182 / 857** | **21,2 %** | **39 → 84** | **1,529 → 0,773 s** | **121 → 52** |

**Magnitud y alcance.** Se remuestrearon 5.000 veces manos completas, conservando los pares y las abstenciones. Los intervalos describen la variación entre manos de este simulador. Los promedios ponderan cada lectura por igual.

- Tras T90 las 147 cifras pertenecen a 88 manos. El error medio se redujo 0,885 s (intervalo del 95 % de 0,647 a 1,132 s). La tasa de aciertos entre cifras pasó de 7,5 % a 29,3 %. Se ganaron 36 aciertos y se perdieron 4. En todos los cortes disponibles se acertó en el 4,5 %.
- Tras T99 las 182 cifras pertenecen a 81 manos. La reducción fue 0,757 s (intervalo de 0,458 a 1,051 s). La tasa entre cifras pasó de 21,4 % a 46,2 %. Se ganaron 68 aciertos y se perdieron 23. Se acertó en el 9,8 % del total disponible.
- Los grupos más largos conservan pocos casos medidos. Entre 12 y 14 s hubo 16 aciertos de 41 cifras tras T90, frente a cero en 37. Entre 14 y 16 s hubo 2 de 24, frente a cero. Tras T99 hubo 29 de 55 y 7 de 17, respectivamente. En las tomas con guante tras T90 el error medio bajó de 2,079 a 1,390 s, frente a 2,130 y 0,969 s sin guante. Con tres dedos pasó de 2,344 a 1,622 s.

[Resultados completos por grupo](datos/resultado.json) · [Pares para los gráficos](datos/pares.json) · [Auditoría](datos/auditoria.json)

## Réplica con menos de cinco segundos adicionales

Una segunda prueba, decidida tras examinar los resultados principales, mantuvo los pesos y reglas intactos. Se simularon 240 manos nuevas con un control por mano y 60 T90 en cada tramo de dos segundos entre 10 y 18 s. Se sorteó un margen continuo de 0,50 a 4,99 s por mano, redondeado hacia abajo al cuadro disponible. Se aplicó tanto al T90 como al T99. Se incluyó un corte al 85 % del tiempo verdadero para buscar emisiones prematuras.

| Referencia para el corte | Cifras / disponibles | Aciertos 37 → 38 | Error absoluto medio 37 → 38 | Reducción media e intervalo del 95 % |
|---|---:|---:|---:|---:|
| T90 | 22 / 240 | 3 → 6 | 2,601 → 0,849 s | 1,751 s (1,151 a 2,400) |
| T99 | 18 / 209 | 2 → 7 | 1,621 → 1,034 s | 0,587 s (0,100 a 1,100) |

Se repitió la reducción del error, con pocos casos medidos. Los intervalos del cambio en la tasa de aciertos incluyen cero. Entre 16 y 18 s, 38 dio dos cifras tras T90 sin aciertos y ninguna en los 40 cortes disponibles tras T99. [Réplica y detalle por duración](datos/replica.json).

## Falsas alarmas y costo de la confirmación

El examen principal y las pruebas de estrés aportaron 1.000 archivos de 400 manos. La réplica aportó 480 archivos de otras 240. Los 9.000 cortes programados incluyen 268 que excedían 40 s. Se evaluaron 8.732 cortes. Los de esta tabla no contenían un T90 observable. Los cortes repetidos de un video están relacionados.

| Situación | Cortes | 37 | 38 | 38 con confirmación |
|---|---:|---:|---:|---:|
| Control sin recuperación en el pulpejo objetivo | 3.706 | 0 | 0 | 0 |
| Recuperación incompleta | 240 | 0 | 0 | 0 |
| Interrupción previa al T90 | 999 | 4 | 4 | 0 |
| **Total** | **4.945** | **4** | **4** | **0** |

Las cuatro salidas prematuras ocurrieron en los mismos archivos con 37 y 38. Tres tenían T90 superior a 10 s. La confirmación adicional las bloqueó. En el examen principal tras T90 también descartó 45 de las 147 cifras, incluidos 9 de los 43 aciertos. Tras T99 descartó 3 cifras y conservó los 84 aciertos. En la réplica descartó 11 cifras y 3 aciertos tras T90. El cero observado con confirmación no garantiza ausencia de falsas alarmas fuera de estas pruebas.

## Qué cambió en el modelo

1. **Más recuperación lenta y más soporte temporal.** De las 8.749 trayectorias positivas históricas, 474 superaron 10 s y solo una superó 12 s. Se generaron 768 videos en 384 familias, dejando que luz, cámara y movimiento siguieran su propio ritmo. Con registro anatómico suficiente se añadieron 525 trayectorias, 370 por encima de 10 s y 243 por encima de 12 s. Las cinco redes se entrenaron con 9.274 series. El desarrollo usó otras 120 manos y el conjunto de desarrollo de 37. No se emplearon videos personales ni la reserva 2.1.5. [Integridad](datos/integridad.json) · [Selección](datos/desarrollo.json).
2. **Tres estimaciones del cruce.** La observación llega a 35,25 s después de la retirada en una malla de 0,20 s. Se calculan contrastes entre dos regiones de 5 × 5 del pulpejo, la falange y el fondo. Tres redes estiman el cruce como fracción del registro visible y estiman si aún falta. Dos redes siguen la fase usando solo el presente y pasado de la señal ya registrada. La localización anatómica y las demás ramas sí pueden usar todo el corte disponible. La tercera estimación comprime el tiempo al 68 %, aplica el lector de 36 y vuelve a segundos. [Extracción](datos38.py) · [Fracción](fraccion38.py) · [Fase](fase38.py) · [Inferencia](inferir38.py).
3. **Corrección limitada.** Tras la admisión de 37, el peso del promedio de las tres estimaciones aumenta entre 9,2 y 10,7 s estimados por 37 o cuando las tres exceden 10 s. Se dejan intactas las cifras de 37 de hasta 7,8 s. La modificación está acotada entre −1,5 y +5 s y termina al menos 0,1 s antes del último dato útil. El reposo previo solo interviene como comprobación de 37. La confirmación opcional se abstiene si el cruce podría seguir pendiente. [Reglas exactas](politica38.py).
4. **Incertidumbre.** El ancho considera dispersión entre métodos, incertidumbre previa y dispersión de la rama de fracción. El multiplicador se eligió en las mismas 86 familias de desarrollo con cifras válidas, usando el percentil 90 del peor residuo normalizado por familia. Las bandas descriptivas incluyeron 132 de 147 T90 y 178 de 182 tras T99, con semianchos medianos de 2,41 y 2,46 s. Son demasiado anchas para certificar el objetivo de medio segundo en una toma.

## Qué sigue fallando

El inicio de la retirada tuvo un error medio de 0,010 s en los cortes medidos tras T90. A los 0,65 s de la retirada detectada, el centro de contacto estimado quedó dentro de un radio del centro simulado en las 147 lecturas. Esta comprobación puntual no demuestra que se siga el mismo tejido toda la toma. Entre los 813 cortes sin cifra hubo 422 rechazos por identidad o señal, 234 por dispersión o reflejo y 83 por color final o falta de reposo. La regla heredada que exige margen después del cruce estimado favorece las subestimaciones cuando el video termina pronto.

En rellenos de hasta 8 s ambas versiones obtuvieron 82 aciertos de 116 cifras. Entre más de 8 y 10 s los aciertos pasaron de 19 a 18 de 33, con error de 0,485 a 0,654 s. La regresión también apareció en el [examen histórico de 37](datos/historico.json), de 0,521 a 0,581 s en 110 cifras. En ese examen ya conocido, por encima de 10 s los aciertos subieron de 1 a 6 de 35 tras T90 y de 9 a 12 de 54 tras T99. El desplazamiento fijo obtuvo 8 y 19 respectivamente.

Al añadir 1,5 s al corte T90 + 3 s, el cambio mediano del tiempo estimado subió de 0,144 a 0,305 s en los 42 pares medidos. Entre T90 + 1 s y T99 + 4,5 s cambió de 0,666 a 0,718 s en 14 pares. En un [ensayo de escala](datos/escala.json) al comprimir al 60 % la señal y deshacer el factor, la rama de fracción quedó a 0,25 s o menos de su salida original en 184 de 329 lecturas y la de fase en 134. Ambas siguen dependiendo de la escala temporal.

### Comparadores y duración del archivo

Se consultó a Gemini 4 Neon con el nivel XHigh en el diseño y la revisión de resultados sintéticos. Se aplicaron sus propuestas de contrastar la fase causal, la compresión del tiempo y la estabilidad de la estimación. Se mantuvo la admisión de 37 para evaluar en los mismos casos y evitar nuevas falsas alarmas.

| Estimador en el examen principal | Error tras T90 | Aciertos de 147 | Error tras T99 | Aciertos de 182 |
|---|---:|---:|---:|---:|
| Suma gradual de 3,121 s fijada en desarrollo | 1,165 s | 43 | 1,217 s | 58 |
| Fracción de la curva visible | 1,332 s | 37 | 0,789 s | 84 |
| Fase causal | 1,318 s | 43 | 1,003 s | 69 |
| Tiempo comprimido | 1,048 s | 43 | 0,775 s | 82 |
| Capilar 38 | 1,215 s | 43 | 0,773 s | 84 |

Los componentes se comparan en bruto sobre las mismas admisiones. La compresión sola obtuvo menor error tras T90 y una diferencia pequeña tras T99. Elegirla con este examen produciría una comparación optimista. Se conservó la combinación predefinida. En los cortes a 16 s tras la retirada, el error de 37 a 38 bajó de 1,727 a 1,090 s en 69 cifras. Con cortes sorteados entre 8 y 27 s tras la retirada bajó de 1,845 a 1,308 s en 44 cifras donde el cruce ya era visible.

### Misma curva con grabaciones de 20, 27 y 35 s

La segunda revisión con Gemini Neon sugirió separar la duración de grabación del tiempo de relleno. Se generaron otros 300 videos de 39 s con 4 s iniciales y un T90 de 8 a 18 s. El corte es fijo desde la retirada para todas las manos. Se volvió a ejecutar el seguimiento para cada longitud. Esta prueba posterior de estabilidad se informa aparte de las ventanas de menos de 5 s y de las falsas alarmas.

| Tiempo desde la retirada | Cifras con T90 > 10 s | Error 37 | Error 38 | Error con compresión sola | Aciertos 37 / 38 / compresión |
|---|---:|---:|---:|---:|---:|
| 20 s | 48 / 240 | 2,484 s | 1,074 s | 1,079 s | 4 / 21 / 15 |
| 27 s | 40 / 240 | 2,414 s | 0,940 s | 0,945 s | 1 / 14 / 13 |
| 35 s | 38 / 240 | 2,617 s | 1,044 s | 1,095 s | 2 / 11 / 10 |

Solo 23 de las 240 manos recibieron cifras en los tres cortes. En esas 23, Capilar 38 logró 10, 9 y 4 aciertos. La compresión sola logró 8, 7 y 5. Con más video cambia también qué casos se pueden medir.

Para aislar la dependencia de la duración se tomó la señal ya registrada de 27 s en 30 casos que habían superado T99. Se repitió el último vector observado hasta 35 s, con la admisión y la cifra anterior de 37 fijas. Capilar 38 desplazó el resultado al menos 0,50 s en 13 de 30 casos, con cambio mediano de 0,381 s. La compresión sola lo hizo en 5 de 30. Es una perturbación artificial de la señal. En las grabaciones sin manipular con T99 ya alcanzado a 27 s y cifras a 27 y 35 s, 38 cambió al menos medio segundo en 7 de 20. [Datos de duración fija](datos/horizontes.json).

**Decisión.** Conservar el lector de laboratorio y la admisión original. La siguiente prueba prioritaria es enseñar al modelo que repetir una cola estable no debe mover el cruce y contrastar esa restricción en otras manos. También hay que proteger el intervalo de 8 a 10 s y mejorar la cobertura con poco margen. La confirmación adicional se activa en el selector local por las cuatro salidas prematuras.

## Uso y reproducción

En este equipo, abrir [Capilar38.command](Capilar38.command) y elegir una grabación. El selector procesa el archivo localmente. Informa en Terminal la estimación experimental con confirmación, la banda orientativa y los dos instantes del video, o el motivo de abstención. No se modifica el archivo. El comando necesita el entorno del proyecto y los modelos locales.

Para comparar los dos modos desde la raíz de Capilar, el primer comando de análisis reproduce el lector principal y el segundo el lector del selector.

```bash
cd Research/Prolongado38
export PYTHON="$PWD/../../../work/env/bin/python"
. ./entorno.sh
"$p" analizar38.py "/ruta/a/video.mov"
"$p" analizar38.py --confirmar "/ruta/a/video.mov"
PYTHON="$p" ./verificar.sh
"$p" informe38.py "$work/Capilar38.html"
```

El informe interactivo se genera sin internet, sin modelos y sin videos con `python3 informe38.py Capilar38.html` desde esta carpeta. [verificar.sh](verificar.sh) comprueba las huellas, la igualdad de los resultados originales y las [pruebas](pruebas38.py). La [mediana del tiempo de procesamiento](datos/tiempo.json) con modelos ya cargados en 16 cortes de desarrollo fue 0,298 s en 37 y 0,286 s en 38. El tamaño de la muestra impide afirmar que sea más rápido. No se cronometró en el iPhone.

[reproducir.sh](reproducir.sh) requiere otra copia sin pesos de 38 y con los artefactos de las rondas anteriores hasta 37, el entorno Python del proyecto y FFmpeg. Genera los resultados en `build/r38`. Reentrenar con MPS puede producir pesos y métricas diferentes. Los MP4 y modelos quedan locales. Se puede reconstruir el informe con otros resultados usando `--datos` seguido de la carpeta de salida.

En `resultado.csv`, `T` y `rest` son el T90 y el T99 cuando corresponden. `duration` es el instante solicitado desde la retirada real y `limit` el último dato usado desde la retirada estimada. `flag` distingue ventanas evaluables, controles, interrupciones, estancamientos o límite del archivo. `37`, `38` y `confirmado` son las tres salidas principales. Las celdas de estimación vacías indican ausencia de cifra. La réplica genera `replica.csv`, donde `delay` indica el margen sorteado por mano para los cortes posteriores. Las filas de control comparten el margen del positivo pareado.
