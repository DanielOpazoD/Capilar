# Capilar 37 · El final de los rellenos lentos

**Resultado de laboratorio.** En 240 manos simuladas con T90 entre 6 y 12 s, Capilar 37 encuentra más cruces correctos con menos de 5 s adicionales. El resultado depende mucho del momento del corte. Con 3 s de video después del T90, los aciertos pasan de 1 a 10 sobre 240. Con 1 s, las seis cifras emitidas se adelantan. No hay base para acortar la guía de grabación ni para activar la parada automática.

El lector es experimental y se ejecuta en el Mac. Las aplicaciones de iPhone y Mac conservan su motor. Se utilizaron exclusivamente simulaciones, sin material personal, datos de pacientes ni la reserva 2.1.5. No hay validación clínica.

[Plan previo](Plan.md) · [Resultados](datos/resultado.json) · [Integridad](datos/integridad.json) · [Auditoría posterior](datos/auditoria.json) · [Repetición de 36](datos/historico.json)

## Dos maneras de medir el tiempo extra

El **T90** empieza con el primer movimiento de retirada del operador y termina al recuperar el 90 % de la señal del tejido del pulpejo presionado. El tiempo hasta que se descubre el sitio está incluido. Toda cifra emitida sigue estimando ese T90.

El **T99** solo aproxima un reposo casi completo en el simulador. No sabemos qué instante correspondería al final percibido por una persona. Los cortes después del T90 prueban si se puede estimar ese instante con una cola todavía cambiante. Los cortes después del T99 representan la situación en que el operador ve el color casi recuperado y continúa grabando un poco más.

Los mismos archivos se vuelven a procesar en cada corte. Un acierto tiene error absoluto **menor de 0,50 s**. La cobertura divide las cifras por los cortes observables. El error medio absoluto se calcula solo entre las cifras. Cuando el lector se abstiene no hay error que promediar. Una cifra equivocada en un video con recuperación es un error de tiempo. Las falsas alarmas se cuentan por separado.

| Origen del tiempo extra | Extra | Cortes | Cifras 36 → 37 | Aciertos 36 → 37 | Cobertura 37 | Error medio 36 → 37 |
|---|---:|---:|---:|---:|---:|---:|
| T99 | 1 s | 240 | 41 → 59 | 18 → 24 | 24,6 % | 0,76 → 0,85 s |
| T99 | 3 s | 236 | 36 → 54 | 14 → 21 | 22,9 % | 0,81 → 0,79 s |
| T99 | 4,5 s | 234 | 38 → 58 | 13 → 22 | 24,8 % | 0,85 → 0,84 s |
| T90 | 1 s | 240 | 0 → 6 | 0 → 0 | 2,5 % | — → 1,40 s |
| T90 | 3 s | 240 | 7 → 33 | 1 → 10 | 13,8 % | 1,29 → 0,85 s |
| T90 | 4,5 s | 240 | 17 → 44 | 3 → 10 | 18,3 % | 0,97 → 0,95 s |

Diez de los 720 cortes positivos previstos después del T99 superarían 40 s, por lo que se omiten junto con sus diez controles equivalentes. El seguimiento se rehace hasta el corte. La serie de color se detiene como máximo a 21,25 s desde la retirada detectada. En 193 de los 710 cortes pos-T99 de los lentos llegó a ese límite. Grabar más allá de ese tiempo puede cambiar la localización, pero no amplía la malla de color.

## Ganancias y costes

| Conjunto de lentos | Lector | Cifras | Aciertos | Aciertos entre cifras | Error medio | Errores ≥ 1 s |
|---|---|---:|---:|---:|---:|---:|
| 710 cortes pos-T99 | 36 | 115 | 45 | 39,1 % | 0,81 s | 39 |
| 710 cortes pos-T99 | 37 | 171 | 67 | 39,2 % | 0,83 s | 57 |
| 720 cortes pos-T90 | 36 | 24 | 4 | 16,7 % | 1,07 s | 13 |
| 720 cortes pos-T90 | 37 | 83 | 20 | 24,1 % | 0,94 s | 36 |

Las 115 cifras originales después del T99 y las 24 originales después del T90 se mantienen idénticas. La mejora se debe a las lecturas nuevas. De las 56 adicionales tras T99, 22 acertaron y 18 tuvieron error de un segundo o más. De las 59 adicionales tras T90, acertaron 16. Al menos uno de los tres cortes dio un acierto en 35 de las 240 manos pos-T99 frente a 22 en 36 y en 14 frente a 3 pos-T90. Elegir el mejor corte a posteriori no es una estrategia de lectura.

En 5.000 remuestreos de las 240 manos completas, la ganancia estimada por cada 100 cortes fue de 3,10 aciertos pos-T99 (intervalo del 95 % de 1,69 a 4,79) y 2,22 pos-T90 (0,97 a 3,61). La diferencia de error medio entre las cifras fue +0,02 s pos-T99 (−0,08 a +0,13) y −0,12 s pos-T90 (−0,34 a +0,09). **No se demuestra una mejora de precisión individual.** Cada brazo admite una selección distinta.

En la repetición histórica de 36, las cifras pasaron de 29 a 50 en 342 cortes pos-T99 de 114 maniobras lentas, y los aciertos de 20 a 28. El error medio aumentó de 0,33 a 0,54 s. Ninguno de los dos lectores produjo alarmas en ese banco. Es una comprobación de regresión sobre datos ya conocidos.

## Falsas alarmas

En el examen nuevo y los dos ensayos de estrés hubo 432 familias, 1.080 MP4 y 6.840 cortes programados. Veinte cortes quedaron fuera del límite. Para cada peligro se cuenta una sola vez cada archivo con al menos una emisión indebida.

| Situación | Archivos | Cortes disponibles | 36 | 37 | 36 con límite de dispersión de 0,85 |
|---|---:|---:|---:|---:|---:|
| Ausencia de relleno en el pulpejo objetivo | 492 | 3.266 | 0 | 0 | 0 |
| Grabación que acaba antes del T90 verdadero | 396 | 673 | 0 | 0 | 2 |
| Recuperación parcial sin cruce | 192 | 576 | 0 | 0 | 2 |

El cambio aislado de 0,60 a 0,85 añadió seis emisiones indebidas en cuatro archivos. La política principal y la variante estricta de 37 dieron cero en las tres categorías. Con cero alarmas en los controles de 432 familias independientes, el límite superior unilateral del 95 % es aproximadamente 0,69 % por familia bajo el mismo mecanismo de simulación. No es una estimación de riesgo en pacientes.

## Qué limita el resultado

- **Solo 1 s después de T90.** Las seis cifras nuevas se adelantaron entre 0,91 y 2,01 s. La política necesita observar más de 1,5 s después del cruce estimado. Con una retirada bien localizada, ese requisito excluye de forma matemática un acierto a menos de 0,50 s si el video termina un segundo después del T90. En desarrollo ninguno de los 120 cortes de este tipo llegó siquiera al filtro de margen. Los 120 fallaron antes por identidad o señal (55), cruce incierto (39), dispersión o reflejo (17), reposo (7) o doble confirmación (2). Acortar solo ese margen no resolvió el problema.
- **Sitio e inicio.** En las 83 cifras pos-T90 y las 171 pos-T99, el error máximo de inicio fue 0,05 s. El centro estimado al comenzar el seguimiento quedó a menos de medio radio de la posición proyectada del contacto simulado alrededor de 0,65 s. La auditoría no comprueba cada cuadro posterior. En los 710 cortes pos-T99, hubo 303 abstenciones por identidad o señal y 191 por dispersión o reflejo.
- **Estabilidad.** Entre +3 y +4,5 s tras T99, 45 casos con dos cifras tuvieron cambio absoluto mediano de 0,10 s y 22 se admitieron en un solo corte. Tras T90 fueron 27, 0,10 s y 23. La estabilidad de una estimación tampoco garantiza su exactitud.
- **Duraciones extremas.** En los cortes pos-T99 de 10 a 12 s de T90 hubo 9 aciertos entre 54 cifras. Pos-T90 hubo uno entre 35. Con tres dedos se acertó en 7 de 31 y 0 de 11, respectivamente. En los de menos de 6 s los aciertos pos-T99 pasaron de 50 a 54 entre 180 cortes y pos-T90 de 32 a 33 entre 180.
- **Duración independiente.** Al cortar siempre a 12 s desde la retirada, 36 acertó en sus cuatro cifras sobre 240 videos lentos y 37 en 11 de 28. En los cortes aleatorios de 4 a 18 s, 157 de los lentos habían cruzado. Los dos acertaron en tres, sobre 10 y 22 cifras respectivamente. El resto de los 240 todavía no había cruzado y ninguno recibió una cifra.
- **Incertidumbre.** La banda de las lecturas añadidas se calculó con el peor residuo normalizado de cada una de 19 manos de selección. Su semiancho mediano en el examen fue de 2,32 s pos-T99 y 2,08 s pos-T90. Es descriptiva. No se calibró con datos clínicos ni con una muestra independiente.

## Cómo se construyó

La revisión de Gemini Neon, con el nivel xhigh, propuso separar la evidencia de T90 de la de T99, usar una red causal sin saturar el tiempo y probar falsas mesetas. Se implementaron y midieron estos cambios. La decisión final conserva la vía anterior y solo abre una vía adicional bajo concordancia.

1. [Simulación](banco37.py) con tiempos continuos, curvas con inicio compartido, mezclas nuevas en examen, compresión H.264, 20 a 30 imágenes por segundo, variaciones de luz, guantes y vecinos. Cada control replica la escena de su positivo, sin la recuperación local. Se corta antes de volver a localizar y registrar el pulpejo.
2. [Reloj local](reloj37.py) con tres inicializaciones y distintas escalas alrededor de la retirada, más [dos redes causales](pasado37.py) con rezagos de hasta 10,4 s y normalización por instante. Las cinco redes se entrenaron sobre 10.921 trayectorias de formación previas. La rama causal estima el déficit y el tiempo desde el cruce. El detector de identidad y el registro previos pueden usar el prefijo de video completo.
3. [Lectura](inferir37.py) y [decisión](politica37.py). El resultado de 36 se conserva cuando existe. Para añadir una cifra se exige concordancia del cruce, baja dispersión, poco reflejo o estabilidad y consistencia del color final con el inicial. Se aproxima el reposo con los primeros 0,8 s en la ubicación estimada del contacto. No se utiliza para fijar el nivel de cruce. Una toma que empiece con presión, movimiento o un cambio de encuadre puede invalidar esta comprobación.
4. Se eligen las reglas sobre 120 manos de desarrollo y 48 de falsas mesetas. La [política](datos/politica.json), los [pesos](congelado37.sha256) y el [código del lector](codigo37.sha256) se identifican mediante huellas antes del examen. Los pesos y videos permanecen en el directorio de trabajo local. Los datos de desarrollo y examen no participan en el ajuste de pesos.

## Uso y reproducción local

En este espacio de trabajo se puede abrir [Capilar37.command](Capilar37.command) y elegir un video local. El selector muestra el resultado en Terminal. También se puede ejecutar desde la raíz de Capilar con el entorno del laboratorio.

```bash
cd Research/Lentos37
export PYTHON="$PWD/../../../work/env/bin/python"
. ./entorno.sh
"$p" analizar37.py "/ruta/a/video.mov"
"$p" analizar37.py "/ruta/a/video.mov" --estricto
PYTHON="$p" ./verificar.sh
"$p" informe37.py "$work/Capilar37.html"
```

La vía «36» mantiene el valor anterior. «luz baja» indica que el reflejo estimado es pequeño. «estabilidad» requiere concordancia temporal y entre redes. En 15 archivos de desarrollo, con cinco casos de cada tipo de resultado (cifra anterior, adicional o abstención), el [tiempo mediano local](datos/tiempo.json) fue 0,227 s en 36 y 0,222 s en 37. Es una muestra pequeña con los modelos ya cargados. No se midió el rendimiento en el iPhone.

[reproducir.sh](reproducir.sh) requiere otra copia con los artefactos de formación y prueba hasta 36, el entorno Python del proyecto y FFmpeg. El reentrenamiento MPS puede producir huellas y resultados distintos. [verificar.sh](verificar.sh) contrasta el ensayo local original y [pruebas37.py](pruebas37.py) valida la lectura de MP4 anónimos, la separación de bancos, la causalidad, las abstenciones y los totales. El informe interactivo se reconstruye desde los agregados de Git sin los videos ni los modelos.

En el CSV, `T` y `rest` son T90 y T99 del simulador cuando existen. `duration` es el tiempo del corte desde la retirada verdadera, `end` la última muestra usada desde la retirada detectada y `flag` indica si se puede evaluar la estimación. `36`, `37` y `estricto` contienen las cifras emitidas. `simple` y `sin_reposo` son comparadores de diagnóstico. Las celdas de tiempo vacías indican abstención. Las filas con límite de archivo se excluyen del análisis.
