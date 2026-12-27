# Capilar · Qué cambia el tiempo medido

**Investigación técnica sobre 2.1.5 · 14 de diciembre de 2026**

La aplicación conserva el intervalo desde el primer movimiento de retirada hasta el retorno del 90 % de la amplitud visible. Se aceleró la lectura del vídeo y se aisló el cálculo en [Signal.swift](../../Sources/Signal.swift). El ajuste exponencial y la regla de pendiente solo se ejecutan en el laboratorio. Ningún resultado de esta revisión acredita precisión clínica.

## Orden de trabajo y decisiones

1. **P1 y P6.** Comprobar la matemática con señales controladas y probar por separado vídeos completos con distintos finales. Se publican los rechazos y el error firmado además del error absoluto.
2. **P2 y P3.** Comparar el cronómetro actual con un ajuste de origen fijo y estimar el coste de exigir una pendiente terminal pequeña. Conservar el reloj y los umbrales actuales. Una señal cortada puede cruzar un umbral sesgado. Ese cruce por sí mismo tampoco justifica mostrar una cota «≥ X».
3. **E0, E1, E4, S2 y S4.** Medir antes y después, evitar la segunda decodificación cuando cabe el vídeo, reutilizar el intervalo mediano, centralizar las ventanas temporales y proteger el acceso a la red de uñas. La guía de la app explica el riesgo de parar pronto y propone fijar exposición y balance de blancos.
4. **Siguiente fase.** Antes de cambiar la cifra o mostrar incertidumbre, evaluar P4 y P5 con inicios entre fotogramas, calibrar intervalos con referencias externas y comprobar HDR en dispositivos reales (P9). Un veto observado como primer rechazo no demuestra cuántos controles identifica por sí solo. P7 requiere repetir el motor con cada veto desactivado y conservar las clases de control. El [protocolo propuesto](Protocolo.md) aborda P8.
5. Se posponen WMO en la app, la precompilación de modelos, más paralelismo, cambios de rotación y reintentos, SwiftPM y la migración de errores a tipos. Conviene medirlos por separado, en especial el pico de memoria y la compatibilidad de los modelos distribuidos.

## P1 · Pruebas del cálculo compartido

El ensayo llama directamente a la curva central, la mediana, el suavizado triangular, el ajuste isotónico decreciente, la concordancia de los cuatro cuadrantes y la interpolación que usa la aplicación. Se ensaya la proyección RGB principal. El ensayo de señal omite la anatomía, la detección de retirada, los reintentos y los vetos de vídeo. Las pruebas unitarias también ejercitan la vía cromática, series mal formadas, cambios de origen, señales planas y cuadrantes incompatibles.

Se generaron **338.688 ensayos en 34.560 celdas**. La curva residual es 10^(−(t/T)^p). T toma doce valores de 0,4 a 8 s y p vale 0,85, 1 o 1,6. Se usan 15, 24, 30 y 60 fps, además de intervalos aleatorios de 0,6/30 a 1,4/30 s. La señal comienza a los 0, 0,07, 0,14 o 0,30 s. Se corta en T o se añade 0,33 s, 1 s, 2 s, T o 2T. Dos reglas pueden dar la misma duración nominal. La última muestra se toma hasta el último cuadro disponible.

En cada zona, el verde parte de 105 niveles más 28 veces la señal residual. Rojo y azul se mantienen en 180 y 80. El ruido gaussiano por zona tiene desviación del 0, 1, 2 o 3 % de la amplitud de 28 niveles. La mitad de su varianza es común a las zonas. Se contrasta el cálculo continuo con redondeo a niveles enteros de 8 bits. Se reutilizan semillas entre las condiciones pareadas. Hay 12 réplicas para las celdas con ruido o tiempos irregulares y una para cada celda determinista. No son pacientes, pruebas independientes ni una estimación de prevalencia.

[Tabla completa comprimida](resultados/celdas.csv.gz) · [Ejemplos sin ruido](resultados/sin-ruido.csv) · [Control de pendiente](resultados/pendiente.csv)

| T programado | Vídeo hasta T | T + 0,33 s | T + 1 s | T + 2 s | Hasta 2T | Hasta 3T |
|---|---:|---:|---:|---:|---:|---:|
| 0,6 s | Sin lectura | Sin lectura | 0,593 | 0,603 | 0,560 | 0,598 |
| 1,5 s | 0,990 | 1,136 | 1,352 | 1,466 | 1,428 | 1,494 |
| 3 s | 2,074 | 2,218 | 2,489 | 2,738 | 2,872 | 2,987 |
| 5 s | 3,518 | 3,661 | 3,956 | 4,286 | 4,797 | 4,979 |
| 8 s | 5,682 | 5,825 | 6,133 | 6,515 | 7,685 | 7,967 |

Tiempos medidos en segundos, exponencial simple a 30 fps, sin oclusión, ruido ni redondeo. Con una referencia de 3 s, parar a los 3 s produjo 2,074 s. El modelo que utiliza únicamente la última muestra predecía 2,164 s. En cambio, el motor emplea la mediana de los últimos 0,38 s. Si en ese intervalo todavía cambia el color, esa referencia adelanta el cruce. La prueba de estabilidad actual acepta este ejemplo.

De las 338.688 señales, 293.008 pasaron la curva central y 292.551 también el consenso. La tabla conserva el denominador y las dos etapas. Las métricas se calculan solo si hay lecturas. DE es la desviación estándar muestral del error y queda vacía con menos de dos lecturas. MAE es el error absoluto medio. El sesgo es lectura menos referencia, en segundos. Se incluyen dos referencias distintas.

- **Desde la retirada.** La referencia es T, el instante programado en que queda el 10 % de la amplitud original.
- **Amplitud al despejar.** Si h es el tiempo oculto, el cruce ideal con referencia final conocida es C(h) = (T^p + h^p)^(1/p), medido también desde la retirada. Para informar un intervalo puramente visible habría que restar h a C(h). El campo de la app t90_visible_s parte del pico detectado, que puede ser posterior al despeje.

En una exponencial simple, C(h) = T + h. Con T de 0,6 s, 0,14 s ocultos y una grabación de 1,8 s, la estimación fue 0,734 s. La tabla descompone el sesgo en desplazamiento por oclusión, retraso del pico, desplazamiento previsto por la mediana terminal ideal y resto. El resto agrupa causas sin identificar. No es una medida exclusiva del códec. La columna de redondeo mide cuánto añadiría usar el cuadro de confirmación directamente.

## Qué explican los vídeos completos

Se comparó la etiqueta v2.1.5 con el motor congelado en b9058be. Las dos series son simulaciones de las mismas familias con semillas distintas. Cada serie contiene 524 escenas. Variantes del operador comparten escena. Ambas rutas dieron exactamente los mismos archivos de predicciones por vídeo, incluidos tiempos, coordenadas, indicadores y motivos de rechazo.

| Resultado | Serie 5 conocida | Serie 6 nueva |
|---|---:|---:|
| Con lectura | 356/720 | 320/720 |
| Sin lectura | 364/720 | 400/720 |
| Lecturas completas según las tolerancias de 2.1.5 | 344 | 305 |
| Falsos positivos en controles | 2/1.020 | 1/1.020 |
| Sesgo desde la retirada | +0,109 s | +0,125 s |
| DE del error | 0,181 s | 0,195 s |
| Límites descriptivos, media ± 1,96 DE | −0,247 a +0,464 s | −0,258 a +0,507 s |
| MAE | 0,157 s | 0,174 s |
| Sesgo respecto a la amplitud al despejar | −0,004 s | +0,025 s |
| Mediana retirada → despeje | 0,139 s | 0,133 s |
| Mediana retirada → pico | 0,160 s | 0,150 s |

Los dos controles de la serie 5 y el único de la serie 6 fallaron en las dos versiones. El de la serie nueva es banco6/0311 con recuperación desincronizada y lectura de 1,776 s. La diferencia entre series refleja la muestra. No hubo ganancia de cobertura ni de precisión atribuible a la optimización. En el simulador de vídeo, la liberación se alinea al cuadro y la primera posición distinta llega un cuadro después. Las referencias anteriores conservan la corrección de un periodo de muestreo. El ensayo analítico empieza en cero y no necesita esa corrección.

En la serie 5, las 38 lecturas por debajo de 0,8 s tuvieron sesgo de +0,205 s. Al retirar la contribución ideal de la oclusión aún quedan +0,096 s. Al repetir las mismas marcas temporales con señales ideales, el sesgo respecto al cruce visible es −0,002 s en continuo y −0,001 s con redondeo a 8 bits. El redondeo aislado con ese contraste no reproduce el residuo del vídeo. Queda separar el efecto del códec, la trayectoria, el contraste espacial y la iluminación. Solo 4 de 720 maniobras de cada serie alcanzaban 2,5 s de referencia.

[Desglose de la serie 5](resultados/desglose-215.csv) · [Serie 6 por intervalo y fps](resultados/desglose-6.csv) · [Control temporal pareado](resultados/contraste.csv) · [Huellas de predicciones nuevas](resultados/salidas6.sha256)

## P2 y P3 · Experimentos fuera de la aplicación

A las lecturas ya admitidas se aplicó un ajuste de la señal RGB central desde el pico. Se proyecta el color sobre el vector entre el primer punto y la mediana final, con la misma corrección de ganancia disponible. Se estima b + A × 10^(−(t/T)^p) con origen en la retirada, b libre, A positiva, T entre 0,1 y 12 s y p de 0,5 a 2,5. Se minimiza la pérdida robusta soft_l1 con escala 0,03. No se entrega al ajuste la verdad del simulador. La proyección central también difiere del estimador por cuadrantes, por lo que la comparación evalúa los métodos completos.

El ajuste libre alcanzó 12 s ante una referencia de 0,765 s. Después de observar ese fallo se definió un ajuste **acotado**. Se mantiene el tiempo original si el ajuste falla, si T queda fuera de los fotogramas observados o si un parámetro restringido cae a menos de 0,001 de su frontera. Las series 5 y 6 son exploratorias para esa regla. Se fijó antes de observar los resultados de las 360 tomas adicionales. El ajuste usa la misma familia matemática que la señal simulada, lo que puede favorecerlo.

| Error absoluto medio en segundos | Actual | Ajuste libre | Acotado |
|---|---:|---:|---:|
| Serie 5, 356 lecturas | 0,157 | 0,113 | 0,104 |
| Serie 6, 320 lecturas | 0,174 | 0,185 | 0,119 |
| Prueba de duración, 116 lecturas | 0,758 | 0,634 | 0,520 |

La prueba de duración usa 24 escenas base, cinco apariencias de operador y tres finales. Hay seis T de 0,6 a 8 s con dedo aislado, tres dedos, presión sobre el derecho y retirada gradual. El tiempo se emite en 32 de 120 cortes en T, 35 de 120 con 0,33 s adicionales y 49 de 120 hasta 2,5T. En 28 pares con lectura en ambos extremos, al prolongar la grabación aumentó el tiempo estimado en 1,768 s de media. Las tomas se codificaron por separado. El ensayo carece de controles negativos. En la vía acotada aún hay 45 de 116 errores mayores de 0,5 s y un máximo de 3,130 s. Grabar más ayuda a observar el final, pero no garantiza exactitud.

También se ensayó exigir una pendiente absoluta inferior al 2,5 % de la amplitud por segundo en la ventana final de duración máx(1 s, 0,5 × tiempo medido), limitada a las muestras disponibles. Con la proyección central de vídeo habrían sobrevivido 103 de 356 y 102 de 320 lecturas. Con la curva central del banco analítico sobrevivirían 93.872 de 292.551. La regla se descartó como veto general. [Resultados con denominadores](resultados/metodos.csv).

## Rendimiento y comprobaciones

En cinco archivos sintéticos se ejecutaron las dos rutas en orden alternado, seis repeticiones por ruta y vídeo tras calentamiento. Se excluyeron el arranque, la exportación y la interfaz. Se verificó el mismo CSV o el mismo rechazo. La mediana del tiempo total pasó de **286,72 a 160,74 ms** y el tiempo de CPU de 156,17 a 89,25 ms. El equipo tenía carga variable. La medición describe estas tomas y esta máquina. [Mediciones individuales](resultados/perfil.csv).

La app conserva los fotogramas RGB si caben a la escala original de análisis dentro del presupuesto de 42 millones de píxeles. Si hace falta menor resolución vuelve a decodificar tras conocer el número de muestras. El cambio de modo regenera las rejillas que necesita. Se verificaron los giros, el inicio en negro, el límite de memoria, los dos métodos cromáticos y las pruebas existentes. La etiqueta de versión se conserva para las comparaciones y los CSV. La compilación de investigación se distingue por la rama y el commit.

## Reproducción

Desde la raíz del repositorio en Apple Silicon, con Swift, Python 3 y FFmpeg disponibles. Los generadores de vídeo necesitan NumPy y OpenCV. El ajuste requiere además SciPy. La ejecución no necesita datos personales.

~~~bash
./signal-test.sh
python3 Research/T90/banco.py
python3 Research/T90/visor.py
python3 Research/T90/desglose.py
python3 Research/T90/contraste.py
./Research/T90/perfil.sh > build/T90/perfil.csv
./reproducir215.sh
./pulpejo-test.sh
./panel-test.sh
./motion-test.sh
./reverse-test.sh
./safety.sh
./build.sh
~~~

La primera tabla se guarda en build/T90/celdas.csv y el visor en build/T90/Visor.html. Para reejecutar la serie conocida se usa el ZIP de la distribución 2.1.5. La serie nueva se genera desde la etiqueta en un clon completo. En las variables se indican las carpetas temporales que imprime cada comando.

~~~bash
./reproducir215.sh --reserva ../Capilar-2.1.5-1740-simulaciones.zip
./Research/T90/serie6.sh
./Research/T90/series.sh
python3 Research/T90/ajuste.py "$SERIE5/build" "$SERIE5/actual" 5
python3 Research/T90/ajuste.py "$SERIE6/escenas/build" "$SERIE6/despues" 6
python3 Research/T90/colas.py
mkdir -p build/post
DEST=build/post python3 Research/Pulp/runner.py colas
python3 Research/T90/ajuste.py build build/post colas
python3 Research/T90/tablas.py
~~~

Usar un directorio de trabajo limpio al regenerar colas. Los resultados pueden variar con el códec, el sistema operativo y Core ML. Las cifras de error no están validadas en personas.
