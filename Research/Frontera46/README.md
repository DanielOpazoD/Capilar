# Capilar 46 · Anticipar el final y comprobar el cruce

**16 de diciembre de 2026.** El color permite formular un pronóstico. En los ensayos nuevos no alcanzamos el objetivo de aumentar la precisión en 89–90 % con menos de 5 s adicionales, conservando cobertura y falsos positivos. Se conservan los motores anteriores. Las apps de macOS y iPhone no cambian. Todo el estudio de esta ronda utiliza simulación. No hay validación clínica.

[Preguntas, evidencia y protocolo de observación](Evidencia.md) · [Plan y dos adendas](Plan.md) · [Resultados completos por grupo](datos/Resultados46.json)

## Decisión

Mantener T90 como referencia técnica desde el primer movimiento de retirada sobre el mismo pulpejo. Separar tres salidas en investigación.

- **Pronóstico condicional.** Estimación revisable mientras siga el cambio. Puede haber una pausa o no ocurrir el cruce. No autoriza una cifra final.
- **Medición confirmada.** Se fija una sola vez con evidencia de que el cambio ocurrió. El instante estimado y la demora para confirmarlo se informan por separado.
- **Sin cruce confirmado.** Oclusión, cambio de sitio, luz ambigua o falta de señal pueden justificar abstención. Cuando la evolución es compatible con varias explicaciones, conservar la incertidumbre.

El indicador de un punto porcentual queda como prueba de esfuerzo del modelo. Darle prioridad clínica exigiría otra evidencia. El siguiente objetivo técnico es recuperar referencias estables de amplitud, cuantificar si el tejido sigue cambiando y mostrar cuándo grabar más puede resolver la ambigüedad.

## Examen 1 · 192 parejas independientes

En cada mano hubo dos MP4 de 40 s. Uno se detuvo en el 89 % y otro llegó al 90 %. El motor recibió un solo archivo cada vez. Se verificaron 98.643 cuadros idénticos antes de que las trayectorias comenzaran a separarse. La cobertura divide las confirmaciones posteriores al cruce por las 192 tomas con T90. El error es absoluto medio, calculado solo sobre confirmaciones posteriores al cruce. Los falsos incluyen los tardíos en las 192 tomas negativas y los cierres prematuros en positivas.

| Motor | Confirmadas | Cobertura | Error medio | Error <0,50 s | Confirmadas con demora <5 s | Falsos al 89 % | Prematuras | Pares resueltos en plazo |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 44 | 11 | 5,7 % | 1,43 s | 4 | 4 | 9 | 1 | 0 |
| 45D | 17 | 8,9 % | 2,02 s | 3 | 3 | 12 | 0 | 0 |
| 45E, referencia | 31 | 16,1 % | 1,54 s | 7 | 5 | 19 | 0 | 0 |
| 46, principal | 31 | 16,1 % | 1,59 s | 5 | 5 | 19 | 0 | 0 |
| 46B, experimental | 27 | 14,1 % | 1,70 s | 3 | 12 | 16 | 0 | 1 |

Un par se resuelve en plazo solo si hay cifra tras el T90 con demora <5 s, error <0,50 s y ninguna cifra en el negativo durante 40 s. El 46 principal se abstuvo en 334 de 384 videos, incluidos 159 pares con doble abstención. Sin exigir precisión ni plazo distinguió correctamente 14 pares. En otros 17 dio cifra en ambos y en dos solo en el negativo. La mediana de demora fue 8,84 s. Ninguna de las cinco confirmaciones rápidas acertó dentro de medio segundo.

46B adelantó siete confirmaciones netas respecto de 45E. En toda la toma ganó seis y perdió diez. Sobre las 21 lecturas comunes, el error pasó de 1,65 a 1,72 s. Hubo dos falsos nuevos, aunque el total bajó de 19 a 16. Las diferencias emparejadas por mano, con 5.000 remuestreos, fueron +7 confirmaciones rápidas (intervalo percentil del 95 % de +2 a +13), −4 confirmaciones totales (−12 a +4) y −3 falsos (−8 a +2). Una sola pareja resuelta en plazo es evidencia insuficiente para promover el motor.

En las 90 manos sin guante, 46 confirmó 12 y produjo 6 falsos. En las 102 con guante confirmó 19 y produjo 13 falsos. La diferencia descriptiva no demuestra un efecto causal del guante. La banda descriptiva mediana de 46 midió 10,16 s de ancho. Cubrir las 31 cifras correctas en cuanto a existencia del cruce con bandas tan anchas no supone precisión.

## Examen 2 · 96 manos nuevas y 192 videos de otro tipo

Hubo 96 recuperaciones continuas, 48 reanudaciones y 48 controles sin blanqueamiento. El denominador de cobertura es 144. Las dos columnas de falsos permiten ver fallos donde el color alcanzaría el 90 % después.

| Motor | Confirmadas | Cobertura | Error medio | Error <0,50 s | Demora <5 s | Aciertos con demora <5 s | Falsos en controles | Prematuras |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 44 | 18 | 12,5 % | 1,18 s | 6 | 10 | 3 | 0 | 1 |
| 45D | 51 | 35,4 % | 1,75 s | 12 | 9 | 1 | 0 | 0 |
| 45E | 60 | 41,7 % | 2,03 s | 8 | 13 | 1 | 0 | 0 |
| 46 | 60 | 41,7 % | 1,92 s | 8 | 13 | 1 | 0 | 0 |
| 46B | 61 | 42,4 % | 1,84 s | 12 | 19 | 3 | 0 | 2 |

46 mejora el error medio en estas mismas 60 tomas y conserva el número de aciertos estrictos. En las continuas, 41 de 96 se confirmaron, con error medio de 1,66 s. Tras una pausa, fueron 19 de 48, con error medio de 2,47 s. 46 se abstuvo en 132 de 192 videos. La banda descriptiva cubrió 55 de 60 tiempos con ancho mediano de 11,82 s. 46B tuvo dos cierres prematuros nuevos, lo que incumple el criterio de seguridad. En desarrollo el 46 principal había pasado de 10 a 18 aciertos en 61 lecturas. Esa mejora no se reprodujo en las nuevas series.

### Comprobación causal y anatómica

Se releyeron 446 emisiones sumadas entre los cinco motores. Se comparó el MP4 completo, un archivo cortado en la confirmación y la sustitución de los fotogramas posteriores por blanco. Todas reprodujeron la cifra. El centro de contacto de las 110 emisiones de 46 correspondió al dedo correcto según la geometría del simulador. Esa prueba audita un punto de contacto, no la identidad de cada píxel en toda la secuencia. Los 326 primeros pronósticos del primer modelo se reprodujeron a partir de archivos cortados. Ninguna de estas comprobaciones garantiza acierto del tiempo.

## ¿Podemos predecir el cruce antes?

En 163 parejas hubo 1.364 comparaciones de pronóstico sobre un prefijo idéntico, todas con la misma respuesta. En 84 parejas se emitió la primera hipótesis antes de la divergencia en ambos archivos. En cada una, la trayectoria al 89 % invalidó la predicción de un T90 finito. El primer modelo emitió 114 pronósticos de cruce en los 192 negativos. Ninguno de esos pronósticos, por sí solo, se guardó como confirmación.

En las positivas de frontera se pudo evaluar el último segundo entero disponible al menos 1 s antes del T90 en 157 de 192 casos. En idénticos instantes el error medio de la mediana de entrenamiento fue 3,35 s, el del ajuste libre de curvas 9,53 s y el de la red 3,23 s. El ajuste libre suele encontrar varias combinaciones de escala y asíntota compatibles con la porción inicial.

### Réplica separada de predicción

Se agregaron 192 manos distintas, con 96 curvas continuas, 48 reanudadas, 24 detenidas y 24 sin blanqueamiento. Se distribuyó la duración de base en seis bandas desde 2 hasta 24 s. La pausa puede prolongarla. Ambos bosques se entrenaron con 56.022 prefijos de material previo de 44 y 45. La referencia temporal conoce la edad estimada desde la retirada. Ambos modelos se comparan donde el seguimiento está disponible. La red se conserva como tercer comparador.

| Anticipación mínima | Evaluables de 144 | Error usando solo tiempo | Error combinando color y tiempo | Error de la primera red | Aciertos del combinado |
|---|---:|---:|---:|---:|---:|
| 1 s | 88 | 3,55 s | 3,36 s | 3,68 s | 9 |
| 3 s | 83 | 3,27 s | 3,41 s | 3,61 s | 4 |
| 5 s | 70 | 3,74 s | 3,66 s | 3,80 s | 5 |

La ventana se eligió retrospectivamente para puntuar. Se incluyeron también estimaciones que situaban el cruce en el pasado. A 1 s, la diferencia media del combinado frente al reloj fue −0,19 s, con intervalo bootstrap del 95 % de −0,60 a +0,22 s. Los tres intervalos incluyen cero. No se ha demostrado superioridad consistente.

En una prueba prospectiva, sin conocer el horizonte futuro, el combinado solo avisó cuatro veces en 192 videos. Tres avisos precedieron al cruce y uno llegó después. Ninguno de los tres acertó dentro de 0,50 s. No avisó en los 48 negativos. La primera red avisó 108 veces, incluidas 20 en negativos. La puntuación de Brier para la probabilidad de cruce en los próximos cinco segundos, con el mismo peso por mano, pasó de 0,1358 a 0,1323 entre los dos bosques en las 155 manos evaluables. Un valor menor es mejor. Es un indicio exploratorio con cobertura insuficiente para comunicar una predicción puntual.

## Referencias y óptica · 192 manos adicionales

Para cada mano se generaron dos ensayos al 89 y al 90 % con ruido independiente y dos grabaciones auxiliares imposibles de obtener simultáneamente en el uso real. Una muestra el color en máximo blanqueamiento y la otra el reposo con la misma trayectoria de luz. Se midió el residuo al mismo instante de ambas películas, 4,5 s después del cruce de la positiva. Es una prueba diagnóstica del modelo, con información del simulador solo para la auditoría.

En 138 parejas con todos los indicadores disponibles, el área bajo la curva ROC del residuo de 45E fue 0,547 (intervalo 95 % de 0,504 a 0,594). Con las referencias experimentales fue 0,621 (0,565 a 0,676). Al usar además la ubicación conocida y una proyección de dos colores fue 0,610 en esas manos y 0,601 en las 192. Un AUC de 0,5 indica ordenación al azar y 1 separación perfecta. No es el porcentaje de videos interpretados.

Fable 5.2, consultado con esfuerzo máximo, propuso contrastar el anclaje y el ruido. Acertó al anticipar AUC bajo con la referencia estimada. Las referencias experimentales no alcanzaron su hipótesis de 0,85. Estas películas conservan ruido y compresión, por lo que no son una medición exacta de los colores latentes. Gemini Neon, consultado con esfuerzo xhigh, sugirió comparar contrastes logarítmicos, limitar intentos repetidos y controlar los falsos tardíos. 46B permite una sola propuesta adicional y conserva el seguimiento del resto del video. La cuantización de un píxel por sí sola no demuestra imposibilidad de discriminar mediante muchos píxeles. Las dos revisiones se hicieron sobre código y resultados sintéticos. Las conclusiones y decisiones de esta ronda proceden de las comprobaciones locales.

## Reproducción local

Los modelos nuevos y los MP4 están en `build/r46` fuera de Git. Se requieren el entorno existente, FFmpeg, los lectores y pesos de las rondas anteriores y las cachés históricas de 44 y 45. Desde la raíz de Capilar, con el entorno de este equipo, ejecutar lo siguiente para analizar un video en investigación.

```sh
cd Research/Frontera46
export PYTHON="$PWD/../../../work/env/bin/python"
. ./entorno.sh
"$PYTHON" analizar46.py /ruta/al/video.mp4
```

El orden de reproducción completa en el mismo entorno es el siguiente. Los sellos verifican pesos y código en los exámenes. El ajuste en otras versiones de bibliotecas o de CPU puede generar pesos diferentes. No sustituir los sellos para presentar esos nuevos pesos como los del examen.

```sh
"$PYTHON" preparar46.py
"$PYTHON" curso46.py
"$PYTHON" entrenar46.py
"$PYTHON" formas46.py
"$PYTHON" aprender46.py
"$PYTHON" reloj46.py
"$PYTHON" desarrollo46.py
"$PYTHON" banco46.py
"$PYTHON" examen46.py
"$PYTHON" resumen46.py
"$PYTHON" auditar46.py
"$PYTHON" anclas46.py
"$PYTHON" diagnostico46.py
"$PYTHON" futuro46.py
"$PYTHON" horizonte46.py
"$PYTHON" comparar_futuro46.py
"$PYTHON" laboratorio46.py
"$PYTHON" observador46.py
"$PYTHON" panel46.py
"$PYTHON" pruebas46.py
"$PYTHON" entrega46.py
```

El paquete local contiene **Explorar.html**, **Prueba-humana.html**, la evidencia y **Mediciones.csv**. La tabla tiene una fila por motor y video. El primer pronóstico de la red se repite en esas cinco filas, por lo que se debe contar una vez por identificador de video. El archivo ZIP se debe descomprimir antes de abrir los HTML, conservando sus subcarpetas.

Los guiones de navegador usan Chrome y playwright-core con perfiles temporales. Requieren las variables Y y U apuntando a outputs/Capilar-46 y build/r46. Se comprobaron pulsaciones, continuidad local, fotogramas, resultado, exportación CSV, ajuste a pantalla estrecha y navegación de las parejas. Los datos de comprobación del navegador son ficticios. El cronómetro humano no alimenta el entrenamiento ni altera umbrales del programa. Se mantuvo intacta la reserva 2.1.5.
