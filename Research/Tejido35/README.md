# Capilar 35 · Separación de reflejos y finales lentos

**Resultado de laboratorio.** En 392 lecturas lentas el error absoluto medio bajó de 1,42 a 1,17 s frente a la variante más precisa de 34 en el examen nuevo. El sesgo pasó de anticipar el final en 0,89 s de media a anticiparlo en 0,30 s. En 1.680 controles hubo 32 falsas alarmas frente a 34, todas en archivos que ya engañaban al lector anterior. Sigue habiendo errores importantes con cambios pequeños del final, con grabaciones cortas y en escenarios anteriores. **Las aplicaciones de iPhone y Mac conservan su motor actual.**

Se mide el T90 del pulpejo presionado desde el primer movimiento de retirada del operador. La referencia del simulador llega al 90 % cuando queda un 10 % del déficit local del tejido, antes de proyectar iluminación, movimiento, oclusión y cámara. No equivale necesariamente a un cambio del 90 % en un canal RGB. El color anterior a la presión sirve para comprobar el reposo en los rescates. La estimación usa una referencia posterior. El primer instante visible de piel blanca no fija el origen del reloj.

Todos los ensayos usan simulaciones. Se excluyeron videos personales, pacientes y la reserva 2.1.5. No hay validación clínica ni comparación nueva con personas.

## Examen nuevo

El [plan](Plan.md) fija la admisión de 34 con rescate por señal, sin contorno. La [política de 35](datos/politica.json) y los [hashes de los nueve modelos](congelado35.sha256) se registraron antes de puntuar. Ambos lectores de 34 miden exactamente los mismos archivos. La variante de gemelos de 34 se entrenó con pares que difieren en el ruido. Su resultado sobre estas familias es la comparación más exigente para los aciertos.

Un acierto exige error absoluto **menor de 0,50 s**. Un falso positivo es cualquier cifra en un control sin recuperación en el pulpejo objetivo. Una medición errónea en una maniobra positiva cuenta como error. La cobertura divide las cifras emitidas por todas las maniobras positivas. El error medio y el percentil 95 se calculan solo entre cifras.

| Lector | Cifras / 960 | Aciertos | Aciertos entre cifras | Aciertos sobre 960 | Error absoluto medio | P95 | FP / 1.120 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 34 combinado | 587 | 158 | 26,9 % | 16,5 % | 1,42 s | 3,98 s | 12 |
| 34 con gemelos | 587 | 204 | 34,8 % | 21,3 % | 1,34 s | 4,07 s | 12 |
| **35** | **587** | **217** | **37,0 %** | **22,6 %** | **1,16 s** | **3,53 s** | **12** |

[Examen y comparaciones pareadas](datos/examen.json). La cobertura fue del 61,1 % en los tres lectores. De las 373 abstenciones, 198 obedecieron al seguimiento, 105 a falta de señal según 34 y 70 a las comprobaciones de sitio, continuidad o identidad. De las 587 cifras, 370 tuvieron un error de al menos 0,50 s y 256 tuvieron un error de al menos un segundo. El error absoluto medio del instante de retirada fue 0,002 s frente a 1,158 s en el final. Esta facilidad para detectar la retirada es propia de las escenas simuladas.

Frente a 34 con gemelos se ganaron 96 aciertos y se perdieron 83. Con 5.000 remuestreos por familia, el intervalo del 95 % para el cambio del error medio fue de −0,315 a −0,048 s. Para el porcentaje acertado sobre todas las maniobras fue de −1,67 a +4,38 puntos. La reducción del error medio tiene más respaldo que el aumento de aciertos. En los lentos se ganaron 67 y se perdieron 61, con cambio de error medio entre −0,439 y −0,086 s. También aquí el intervalo de cambio de aciertos sobre todas las maniobras lentas incluye cero.

| Escenario | Maniobras | Cifras, ambos | Aciertos 34 gemelos → 35 | Error medio 34 gemelos → 35 |
|---|---:|---:|---:|---:|
| T90 menor de 3 s | 160 | 96 | 64 → 64 | 0,81 → 0,76 s |
| 3 a menos de 6 s | 160 | 99 | 25 → 32 | 1,51 → 1,51 s |
| 6 a menos de 8 s | 151 | 104 | 22 → 23 | 1,28 → 1,28 s |
| Desde 8 s | 489 | 288 | 93 → 98 | 1,48 → 1,12 s |
| **Desde 6 s, agregado** | **640** | **392** | **115 → 121** | **1,42 → 1,17 s** |
| Operador con guante | 516 | 302 | 99 → 108 | 1,39 → 1,19 s |
| Sin guante | 444 | 285 | 105 → 109 | 1,29 → 1,13 s |
| Mano con tres dedos visibles | 318 | 145 | 51 → 50 | 1,30 → 1,35 s |
| Mano con dos dedos visibles | 642 | 442 | 153 → 167 | 1,35 → 1,10 s |
| Cambio en el vecino | 489 | 304 | 102 → 105 | 1,28 → 1,19 s |

Los tiempos indican duración del relleno. Los escenarios se solapan. Predominan los rellenos largos a propósito. El ensayo no estima la prevalencia de estos escenarios en la práctica.

### Incertidumbre

La calibración nominal del 90 % usó la razón entre error y dispersión de los modelos en una maniobra preasignada por familia. Solo 26 de las 48 familias aportaron una cifra para esa maniobra. En examen el intervalo incluyó el T90 en 563/587 lecturas (95,9 %), con semiancho mediano de **2,81 s**. Ese margen es amplio respecto al objetivo de 0,50 s. No garantiza cobertura por duración ni fuera de estas simulaciones.

## Qué cambió

Se consultó a Claude Fable 5.2 con esfuerzo máximo y a Gemini 4 Neon con esfuerzo XHigh. Recibieron la pregunta y extractos técnicos de la ronda 34, sin videos personales ni etiquetas de examen. Ambos señalaron que una luz blanca puede adquirir color por el balance de la cámara y que el cálculo de la referencia final afecta a la sensibilidad del T90. La respuesta de Fable llegó tras fijar el lector principal. Motivó pruebas adicionales con más focos, cruces monótonos y una referencia ideal.

1. **Posición y luz.** Se conserva el seguimiento de la anatomía y se analiza una [serie de 106 instantes](campos35.py) entre 0,25 y 21,25 s. Hay dos mallas de 5 × 5 en el pulpejo, 36 puntos de falange, una referencia de fondo y una máscara de visibilidad. La señal de referencia de cada zona es la media logarítmica de los últimos 1,95 s observables. Los cambios en la falange y el fondo ayudan a compensar la ganancia de la cámara.
2. **Reflexión y absorción.** La [separación óptica](optica35.py) aproxima RGB lineal con exponente 2,2. Estima el color del foco por diferencias locales rápidas y ajusta dos componentes por zona. Una representa luz aditiva y la otra una posible variación difusa del tejido. Rebaja el peso de saturación, reflejo y residuos grandes. Conserva también señales con pesos fijos. La separación es aproximada y puede amplificar ruido.
3. **Tiempo.** La [red temporal](red35.py) aprende la curva de déficit, la distribución del cruce, la probabilidad de que aún falte recuperación y la presencia del fenómeno. La [pérdida](formar35.py) enfatiza el entorno del 10 % restante y compara diferencias entre pares. Cada archivo se analiza por separado. Se entrenaron tres semillas por variante, 136.036 parámetros por red y 22 épocas sobre 10.332 trayectorias, con 706 contrastes de final y 1.078 pares de repetición. El brazo de ritmo añadió 5.780 series con una variación de velocidad posterior al inicio.
4. **Decisión.** La [selección](datos/eleccion.json) por cinco grupos de familias de desarrollo fijó una combinación gradual de relojes según la mediana de sus estimaciones. Los pesos principales corresponden a ritmo (59–60 %) y tejido (22–23 %). Un [veto](decidir35.py) descarta una cifra si falta seguimiento hasta el tiempo predicho o hay luz intensa con evidencia insuficiente de recuperación. Nunca añade archivos a la admisión de 34. Esto impide nuevas falsas alarmas respecto a 34 sobre los mismos archivos, a costa de no recuperar sus abstenciones.

| Cambio de representación sobre las mismas 587 cifras | Aciertos | Error absoluto medio | Error en lentos |
|---|---:|---:|---:|
| Color sin separación explícita | 186 | 1,28 s | 1,28 s |
| Con separación de tejido y luz | 200 | 1,24 s | 1,20 s |
| Separación y variación de ritmo | 211 | 1,21 s | 1,21 s |
| Combinación con los relojes de 34 | 217 | 1,16 s | 1,17 s |

## ¿Se distingue el final de un relleno lento?

En las [160 familias de tríos](datos/prefijos-examen.json), los cuadros iniciales decodificados fueron idénticos hasta el punto en que se separan las curvas. De 320 pares adyacentes hubo 185 con dos cifras y 17 con una sola. El T90 difería en promedio 0,995 s. El lector 34 con gemelos distinguió 0,081 s y ordenó bien 101 pares. **35 distinguió 0,209 s y ordenó bien 131**. La pendiente de la diferencia estimada respecto a la real pasó de 0,064 a 0,194 (intervalo del 95 % de 0,101 a 0,279). El límite inferior exigido era 0,70. Con ruido independiente la pendiente fue 0,195. El lector sigue acercando demasiado entre sí dos finales distintos.

[Intervenciones sobre la cola](datos/colas-examen.json). Al intercambiar los colores tardíos de dos curvas después del tramo común y recalcular la referencia, la pendiente de la rama de tejido pasó de +0,238 a −0,263. Al igualar las colas cayó a +0,026. Al limitar la observación a 14 s cayó a +0,076. Estas pruebas mantienen el seguimiento original. La rama de color sin separación dio mayor sensibilidad aislada (+0,303) pero peor error global. La nueva señal no domina en todos los criterios.

El [cruce monótono](datos/cruce.json) del déficit que predicen las redes obtuvo 214 aciertos y error de 1,23 s, con pendiente 0,214. La comparación se conserva en la traza de diagnóstico. En un [ensayo ideal](datos/ideal.json) de 64 familias se introdujeron la localización exacta del tejido y una película adicional de la misma escena con déficit conocido del 10 %. Se recuperaron 0,884 s de 0,964 s reales en 128 pares y se acertaron 136/192 cifras con error medio de 0,413 s. Esa información privilegiada existe solo en el simulador. El ensayo sugiere investigar por separado la localización y la estimación de la referencia. No estima el rendimiento de la aplicación.

## Qué reflejos se confunden con el tejido

La [prueba de señal](datos/optica-examen.json) compara dos videos de la misma mano. Se promedia la diferencia absoluta de las muestras comunes entre 0,65 y 14 s y se divide por la amplitud típica de cada señal en formación. Al añadir el foco móvil, la perturbación mediana bajó del 13,0 % al 10,5 % en 112 pares seguidos. Al variar solo el ruido aumentó del 5,0 % al 10,5 % en 114 pares. La separación tiene un coste.

| Cambio en la misma mano | Pares con dos cifras / 160 | Solo una cifra | Diferencia absoluta media 34 gemelos → 35 | P95 34 gemelos → 35 | Cambios de al menos 0,50 s en 35 |
|---|---:|---:|---:|---:|---:|
| Foco móvil | 90 | 21 | 0,846 → 0,772 s | 2,89 → 2,42 s | 49 |
| Otro ruido | 89 | 11 | 0,344 → 0,378 s | 1,29 → 0,97 s | 22 |

En ambos casos los intervalos de los cambios del P95 incluyen cero. Las diferencias de tiempo se calculan solo cuando se admitieron las dos grabaciones. Los pares seguidos admiten análisis de color aunque falte la decisión final.

### Controles sin recuperación en el objetivo

| Banco | Controles | FP en ambos 34 | FP en 35 | FP nuevos |
|---|---:|---:|---:|---:|
| Sin foco móvil, examen | 480 | 0 | 0 | 0 |
| Con foco móvil, examen | 640 | 12 | 12 | 0 |
| Con foco móvil, ampliación | 560 | 22 | 20 | 0 |
| **Total sin duplicados** | **1.680** | **34 (2,02 %)** | **32 (1,90 %)** | **0** |

La [ampliación](datos/destellos.json) aporta 280 familias de dos controles y se distingue del examen predefinido. De 1.200 controles móviles se aceptaron por error 32 (2,67 %), en 21 de 600 familias. Dieciséis ocurrieron con vecino activo y dieciséis sin él. En 23 de los 32 se informó un tiempo de al menos 6 s. Las dos alarmas retiradas corresponden a la ampliación. La muestra no demuestra que la caída de dos alarmas se mantenga en otras cámaras.

**Diagnóstico posterior.** Se volvieron a generar los 32 archivos de las falsas alarmas. Se comprobaron los hashes y el resultado original antes de cambiar un factor por vez. Estos resultados describen únicamente fallos ya seleccionados. [Detalle por caso](datos/atribucion.json).

| Intervención en el simulador | Alertas que persistieron |
|---|---:|
| Conservar la escena original | 32/32 |
| Quitar el foco móvil | 0/32 |
| Quitar solo el brillo fijo | 18/32 |
| Quitar ambos | 0/32 |
| Hacer neutro el color del foco móvil | 9/32 |
| Desactivar el cambio de color del vecino, cuando lo había | 14/16 |

Otros dos vetos quedaron separados del modelo principal. En el examen de 1.120 controles, [exigir más zonas visibles](datos/veto.json) evitó una alarma a costa de 17 cifras y 4 aciertos. En los 1.680 controles, [el primer clasificador adicional](datos/sombra.json) dejó 30 alarmas y 585 cifras sin perder ninguno de los 217 aciertos. Ningún veto secundario se usa para volver a puntuar la política original.

## Qué ocurre si la grabación termina pronto

En el [ensayo de la curva aislada](datos/cruce.json) se mantuvo el seguimiento original y se interrumpió la observación un segundo antes del T90 real. De 392 lecturas lentas, 363 quedaron por debajo del mínimo temporal de la prueba y el cruce monótono se adelantó en las otras 29.

Luego se [recortaron los archivos](datos/recorte.json) sin recomprimir y se repitió el análisis completo, incluida la detección del dedo. El T90 conocido intervino únicamente para definir el corte.

| Duración tras la retirada | Cifras del motor / 392 | Aciertos | Intervalos que exceden el seguimiento | Cifras con la protección posterior |
|---|---:|---:|---:|---:|
| Un segundo antes del T90 | 17 | 0 | 2 | 0 |
| Un segundo después del T90 | 139 | 0 | 1 | 0 |
| Grabación completa | 392 | 121 | 0 | 392 |

El intervalo por sí solo omitió 15 de 17 finales prematuros. El lector depende de la referencia de los últimos instantes y puede presentar un intervalo contenido en el video aun cuando el T90 queda fuera.

**Medida posterior al examen.** La herramienta de investigación por archivo ahora se abstiene si falta seguimiento hasta 21,25 s después de la retirada estimada. Ese tiempo es el extremo de la malla observada en las pruebas largas. Es una precaución experimental y no establece cuánto debe durar una grabación clínica. Se comprobó que todas las cifras del examen y la ampliación tenían este soporte. Las tablas históricas describen el modelo congelado sin esta condición posterior.

Se hicieron otras [960 lecturas de archivos](datos/ventana.json) en 48 manos nuevas con tres maniobras por mano y 48 distintas con dos controles cada una. Se analizaron cuatro duraciones de cada escena. Cada fila contiene los mismos 144 positivos y 96 controles, con nuevo seguimiento.

| Duración | Cifras del motor | Aciertos | Error medio | Aciertos lentos | FP | Cifras tras la protección |
|---|---:|---:|---:|---:|---:|---:|
| 12 s | 76 | 17 | 1,70 s | 2/48 | 1 | 0 |
| 15 s | 85 | 23 | 1,35 s | 9/56 | 1 | 0 |
| 18 s | 100 | 28 | 1,26 s | 13/67 | 1 | 0 |
| Completa, 21,5 a 23,3 s | 98 | 31 | 1,20 s | 18/66 | 0 | 98 |

La protección descarta incluso cifras correctas en los videos breves. En las 90 maniobras con cifra tanto a 18 s como en el video completo, el error medio fue 1,19 s en ambos. La longitud fija es una solución provisional. Falta un detector que decida por video si el color final es fiable sin confundir un reflejo con la recuperación.

## Repetición de bancos anteriores

[Resultados históricos](datos/anteriores.json). Se conservaron las trayectorias y la admisión histórica de 34 y se volvió a calcular el tiempo y el veto de 35. Estos bancos se conocían antes de la ronda. Las filas no se deben sumar ni se usaron para ajustar umbrales. Cada celda muestra aciertos entre las cifras y el error absoluto medio.

| Banco | 34 combinado | 34 con gemelos | 35 | FP en los tres |
|---|---:|---:|---:|---:|
| Examen de 31 | 709/1.489 · 0,87 s | 609/1.489 · 1,05 s | 600/1.479 · 1,02 s | 7/1.176 |
| Transferencia de 31 | 155/388 · 0,99 s | 145/388 · 1,10 s | 152/383 · 1,03 s | 5/360 |
| Examen de 33 | 502/899 · 0,68 s | 524/899 · 0,71 s | 511/899 · 0,73 s | 0/1.568 |
| Lentos de 33 | 132/231 · 0,55 s | 125/231 · 0,59 s | 138/231 · 0,51 s | Sin controles |
| Pares finos de 33 | 146/281 · 0,60 s | 128/281 · 0,66 s | 159/281 · 0,57 s | Sin controles |
| Examen de 34 | 362/835 · 0,93 s | 435/835 · 0,81 s | 456/835 · 0,77 s | 0/1.440 |
| Réplica de 34 | 218/538 · 0,90 s | 267/538 · 0,76 s | 263/537 · 0,79 s | 2/896 |

El lector original de 31 había obtenido 725 aciertos con 0,88 s de error en su examen. El modelo 35 se mantiene por debajo de ese resultado. Tampoco alcanzó la sensibilidad requerida para los finales cercanos. Ambas condiciones impiden recomendar el cambio de motor en las aplicaciones.

## Nuevo examen de reflejos intensos

Después del diagnóstico de las alarmas se [registró un ensayo adicional](Plan.md#experimento-adicional-con-focos-de-color). El [filtro de tinte](tinte35.py) usa dos ajustes espaciales por malla y fotograma. Relaciona el exceso de verde y azul con el de rojo y comprueba los residuos a lo largo del tiempo y entre mallas. Se entrenaron 384 árboles con 1.664 trayectorias, incluidas 128 familias nuevas de formación. El [corte de 0,186](datos/tinte.json) se eligió para conservar las 175 cifras positivas de desarrollo con indicios de luz. Se [fijó](tinte35.sha256) antes de puntuar otras 192 manos con tres recuperaciones y dos controles cada una, con el mismo foco móvil dentro de cada familia. La luz es intensa en positivos y controles, con una gama de colores más amplia que la usada en esta formación.

[Resultados independientes del primer examen](datos/color.json), apartado `validation`. La admisión fue del 33,2 % en esta prueba más difícil.

| Lector | Cifras / 576 | Aciertos | Error medio | Aciertos en 124 lecturas lentas | Error en lentos | FP / 384 |
|---|---:|---:|---:|---:|---:|---:|
| 34 con gemelos | 191 | 41 | 1,89 s | 22 | 1,85 s | 17 |
| 35 | 191 | 42 | 1,82 s | 21 | 1,53 s | 14 |
| 35 con filtro de tinte | 191 | 42 | 1,82 s | 21 | 1,53 s | 14 |

**El filtro adicional no superó el criterio.** La mediana de su puntuación fue de 0,477 en las 14 falsas alarmas y de 0,807 en los 182 positivos admitidos con indicios de luz. Sin embargo, la falsa alarma de menor puntuación llegó a 0,367 y una lectura correcta obtuvo solo 0,217. Subir el corte lo suficiente para evitar la primera alarma también eliminaría al menos un acierto. No se modificó el umbral. La relectura descriptiva del primer examen y su ampliación conservó 32 alarmas. La opción permanece desactivada. Los tres falsos positivos que se evitaron frente a 34 en estas 192 familias se deben al veto incorporado al motor 35 antes del ensayo.

## Decisión

La mejora más consistente es la reducción del error absoluto en los tiempos largos. El porcentaje de lecturas realmente dentro de medio segundo sigue siendo bajo y, con luz intensa, el acierto en lentos cayó de 22 a 21 pese al menor error medio. El próximo ensayo debería contrastar una referencia de color estable por región con un detector explícito de final aún no observado. Conviene entrenar con cortes de duración independientes del tiempo real, incluir videos sin meseta y exigir que la decisión final conserve la identidad del pulpejo al retirar o mover el reflejo. Cualquier evaluación en videos reales necesitaría una referencia temporal independiente.

## Ejecución local

El [inventario principal](datos/inventario.json) registra 6.272 MP4 únicos, repartidos en formación, selección, veto de brillo, calibración, examen y controles. El [estudio del filtro de color](datos/inventario-luz.json) añade 1.600 MP4. Se verificó el SHA-256 de cada archivo. Los 64 videos ideales, los recortes, las duraciones adicionales y las modificaciones de los fallos son diagnósticos separados. No se añaden a los denominadores del examen.

El examen principal usa 160 manos con seis recuperaciones, tres controles y dos variantes cada una, además de 160 manos con cuatro controles difíciles. Las 320 variantes se usan solo en comparaciones de pares. El conjunto de formación y los ensayos se separaron por familias. El [simulador](simular35.py) cambia la ley temporal de los finales emparejados entre formación y prueba. La longitud grabada se genera independientemente del T90. El entrenamiento usa también datos de formación de las rondas anteriores. El localizador puede consultar el último cuadro. La prueba de intercambio de color mantiene las posiciones fijadas y el recorte de MP4 vuelve a detectarlas.

Se usaron Python 3.12.16, NumPy 2.5.5, SciPy 1.18.1, PyTorch 2.15.0, scikit-learn 1.10.0, OpenCV headless 5.1.0.95 y FFmpeg 9.1. El [entorno](entorno.sh) reutiliza los bancos y pesos locales de [34](../Espacio34/README.md) y de rondas anteriores. Los pesos, MP4, trazas y CSV se mantienen en `build/r35`. Los archivos de Git por sí solos no incluyen esos datos.

Desde la raíz del repositorio, con los artefactos locales de este ensayo, se puede ejecutar lo siguiente.

```bash
export PYTHON="$PWD/../work/env/bin/python"
cd Research/Tejido35
./verificar.sh
. ./entorno.sh
"$PYTHON" analizar35.py /ruta/al/video.mp4 --traza /tmp/lectura35.json
"$PYTHON" analizar35.py /ruta/al/video.mp4 --filtro-tinte
"$PYTHON" ejemplo35.py /tmp/Capilar35.html
"$PYTHON" resumen35.py /tmp/Capilar35.svg
```

[El lector](analizar35.py) procesa un único archivo local, hasta 40 s. Exige seguimiento hasta 21,25 s tras la retirada. Si acepta, devuelve retirada y final en segundos desde el inicio del archivo, T90 en segundos desde la retirada e intervalo experimental sobre ese tiempo. La traza opcional se crea en una ruta nueva y contiene los relojes, el cruce monótono y las señales ópticas. Solo se deben interpretar instantes con `seen` igual a uno. La opción `--filtro-tinte` activa exclusivamente el veto complementario. La demostración interactiva muestrea una escena de desarrollo elegida por una regla fija entre las de mayor intensidad de luz y error intermedio. La gráfica de resultados solo requiere los JSON de Git.

En los CSV, `T=0` indica control, `rep=True` identifica repeticiones y las estimaciones vacías indican abstención. En `examen.csv` y `destellos.csv`, `base` es 34 combinado, `stable` es 34 con gemelos, `comun` es la combinación 35 previa al veto y `final` es 35 tras el veto. El semiancho `radius` corresponde a la combinación 35. En `color.csv`, `tinte` es el resultado de añadir el filtro de color y `bank=luzPrueba` identifica las familias de confirmación independientes del primer examen.

El [coste local](datos/coste.json) se midió tras calentar ambos lectores, alternando el orden en diez MP4 admitidos de desarrollo con dos hilos de PyTorch. Las medianas fueron 0,663 s para 34 con rescate y comparación, y 0,659 s para 35 sin el filtro adicional. No se infiere ventaja de velocidad ni coste en iPhone de esta prueba pequeña.

Para reconstruir, ejecutar [reproducir.sh](reproducir.sh) en una copia con los bancos previos y sin resultados de 35. Los cálculos en MPS pueden variar al reentrenar. [verificar.sh](verificar.sh) comprueba los hashes del ensayo original y sus pruebas de regresión. El entrenamiento desde cero puede generar otros hashes.
