# Selector 630 · Corregir el reloj y decidir si se informa

El objetivo es distinguir dos errores que se confunden al optimizar la cobertura. Un reloj puede sesgar un T90 que sí existe. También puede marcar una hora precisa en una toma donde la recuperación nunca alcanzó el 90 %. Los dos errores se entrenan por separado. Se usa exclusivamente la información de una toma de Directa 570. La retirada y la región observada ya vienen determinadas. Todo el estudio corresponde a simulaciones.

## Ajuste y controles

En las 17 series de 618–621 se usaron los 25.709 ejemplos que superaron el control de entrada, con reloj corregido por 625 en (0, 8,5] s y datos finitos. Esa extensión sirve para aprender la frontera temporal durante el ajuste. Las dos exposiciones de las familias de luz reciben medio peso cada una. Hay 10.892 llegadas programadas con T90 en la ventana de medida. La salida de cualquier modo está limitada a (0, 8] s.

A los 53 predictores de 625 se añaden su puntuación y reloj, seis diferencias con signo entre relojes y tres contrastes de la fase final. No se introducen identificadores de la escena, tipo de cámara, número de réplica, semilla, etiqueta, otra exposición ni estadísticas de las demás filas durante la inferencia. La corrección usa los 10 segundos disponibles tras la retirada. Es retrospectiva.

| Componente | Objetivo | Configuración |
|---|---|---|
| Corrección por árboles | Mediana del error temporal con signo en las llegadas | 140 árboles aditivos, máximo de 15 hojas, pérdida absoluta |
| Corrección neuronal | Error temporal con signo en las llegadas | Cuatro redes de 64 entradas, dos capas de 48 y 16 unidades SiLU, pérdida robusta con escala de 25 ms |
| Respaldo de la lectura | Existencia de un T90 en la ventana | 140 árboles aditivos con pérdida logística en las 25.709 tomas |

El ajuste de reloj combina el 55 % de la corrección de los árboles y el 45 % de la media de las cuatro redes, limitado a ±0,22 s. La puntuación del clasificador es un margen interno. No es una probabilidad calibrada.

- **630T** conserva todas las decisiones de admisión de 629 en entradas válidas. Si la corrección sale de la ventana, prevalece la cifra anterior.
- **630S** añade un veto si el margen es inferior a −0,75, o inferior a −0,4 con un reloj de al menos 7,5 s y señal de cruce tardío positiva. Para recuperar una abstención de 621 que 629 tampoco resolvió exige margen superior a 4,75, acuerdo de los relojes a menos de 0,18 s y ambas cifras por debajo de 7,85 s. Tanto la proyección centro-periferia como el tejido estimado deben tener un déficit entre el 0 y el 10 %, con diferencias inferiores a tres puntos frente a otras dos estimaciones del déficit. Exige además puntuación de 625 superior a 2,4 y margen de la peor réplica de 624 superior a 2. Las señales comparten información, por lo que su acuerdo no equivale a observaciones independientes.

La exploración incluyó ajustes alternativos de la red y de los árboles por separado y en combinación, distintos grados de atenuación y varios puntos de corte del margen y del veto. En el desarrollo 620–621, con el corte exploratorio 4,3 y reglas más laxas, se admitieron dos controles mixtos de luz. Eso motivó un corte más conservador y las comprobaciones de fase. El procedimiento de selección de estas reglas utiliza 627 y 629 como desarrollo. La evaluación en familias nuevas debe analizarse por separado.

## Comparación de desarrollo

Cada fila compara los mismos casos con 629. Las exposiciones ordinaria y adaptada comparten familias y otras series enteras. No se suman. Las cifras válidas incluyen errores de 0,5 s o más. La columna de aciertos cuenta solo los errores absolutos estrictamente inferiores a 0,5 s.

| Banco y exposición | Lector | Cifras válidas | Aciertos | MAE en cifras válidas (s) | FP | Cruces anticipados |
|---|---|---:|---:|---:|---:|---:|
| 627 ordinaria | 629 | 1.524 | 1.515 | 0,06796 | 208 | 8 |
| 627 ordinaria | 630T | 1.524 | 1.513 | 0,06614 | 208 | 8 |
| 627 ordinaria | 630S | 1.556 | 1.545 | 0,06544 | 206 | 6 |
| 627 adaptada | 629 | 1.548 | 1.510 | 0,10345 | 215 | 34 |
| 627 adaptada | 630T | 1.548 | 1.510 | 0,09727 | 215 | 34 |
| 627 adaptada | 630S | 1.558 | 1.520 | 0,09772 | 211 | 31 |
| 629 ordinaria | 629 | 1.208 | 1.203 | 0,06949 | 135 | 8 |
| 629 ordinaria | 630T | 1.208 | 1.203 | 0,06843 | 135 | 8 |
| 629 ordinaria | 630S | 1.253 | 1.248 | 0,06752 | 133 | 7 |
| 629 adaptada | 629 | 1.266 | 1.239 | 0,11559 | 136 | 34 |
| 629 adaptada | 630T | 1.266 | 1.246 | 0,10811 | 136 | 34 |
| 629 adaptada | 630S | 1.279 | 1.257 | 0,10953 | 133 | 31 |

En desarrollo 629, 630S sumó 49 mediciones válidas y retiró cuatro en el escenario ordinario. Sumó 17 y retiró cuatro con cámara adaptada. No añadió falsas alarmas ni anticipaciones por identidad en estas cuatro comparaciones. En las cifras comunes el MAE ordinario pasó de 0,06953 a 0,06846 s y el adaptado de 0,11586 a 0,10824 s. Hay pérdidas concretas. En la serie general de 629 se perdieron dos cifras y dos aciertos. En la serie de luz ordinaria, el MAE común subió de 0,05514 a 0,05695 s. Las cifras correctas de 6 a 8 s pasaron de 627 a 661 en el escenario ordinario y de 671 a 680 en el adaptado.

## Reproducción

Desde Research/Ciclos630, con las dependencias de 629, cargar el entorno y ejecutar las pruebas. El lector necesita NumPy para evaluar los árboles y las redes de esta etapa. No usa archivos pickle. Las etapas anteriores del lector siguen necesitando PyTorch.

```bash
. ./entorno.sh
"$P" -B -m unittest pruebas_selector630
```

Para repetir el ajuste desde las cachés locales de 625 de las series de 618–621 se usaron Python 3.12, scikit-learn 1.10, PyTorch y CPU. El destino debe ser nuevo.

```bash
OMP_NUM_THREADS=3 "$P" -B entrenar_selector630.py "$B/replica-selector630.json"
cmp PesosSelector630.json "$B/replica-selector630.json"
```

Se verificó la conversión a NumPy con los ejemplos del ajuste y se repitió el entrenamiento con el mismo SHA-256 local. Las 26 tomas del ensayo adicional procesadas una por una desde las señales de entrada de 629 reprodujeron las decisiones del lote en ambos modos. La diferencia máxima entre tiempos finitos fue inferior a un microsegundo. El acuerdo de ejecución no cuantifica la precisión en personas.
