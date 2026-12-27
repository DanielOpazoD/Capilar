# Capilar 2.1.7 · Comparación por contexto

El modo Pulpejo mantiene el T90 desde el primer movimiento de retirada. El botón **Motores** explica qué método se puede contrastar con la lectura y cuándo falta información. La comparación nunca elige otro dedo, atribuye color al tramo oculto ni convierte un rechazo en una medición.

**Resultado principal.** Los ensayos respaldan mantener los métodos en paralelo. En los 56 vídeos nuevos con selección, el error absoluto medio fue 0,359 s frente a 0,367 s del ajuste libre. Las diferencias entre escenas son demasiado grandes para concluir que el selector es superior. El motor de meseta fija tampoco produjo selecciones adicionales en ausencia del ajuste libre. Los resultados son técnicos y se limitan a simulaciones.

[Plan previo](Plan.md) · [Evaluación completa](resultados/evaluacion.csv) · [Decisiones por motivo](resultados/evaluacion_decisiones.csv) · [Errores por escena](resultados/evaluacion_escenas.csv)

## Qué hace cada motor

| Método | Cuándo se utiliza | Limitación |
|---|---|---|
| Cruce observado | El T90 principal interpola la recuperación del 90 % del color visible en cuatro sectores. Se señala como referencia del contraste si ya cumple los criterios de cifra puntual. | Puede acortarse al truncar la cola o alargarse si el operador cubrió el pico. |
| Ajuste con asíntota libre | Ajusta la amplitud, el tiempo, la forma y el nivel final. Sirve de comparación cuando el nivel final fijo no se puede comprobar y hay suficiente seguimiento. | Una cola lenta y un cambio de luz pueden confundirse con otro nivel final. |
| Ajuste con meseta fija | Mide el nivel final en el último cuarto visible, hasta 2 s. Centra la señal, fija el término constante en cero y estima amplitud, T90 y forma. | Una meseta aparente puede ocultar una segunda componente de recuperación. |
| Sin selección | Informa del factor limitante y propone cómo mejorar la grabación. Los campos del método elegido quedan vacíos. | El CSV conserva los cálculos previos con su estado original. |

El ajuste de meseta fija exige dos pendientes de cola pequeñas, bajo ruido y convergencia desde dos inicializaciones. Cada una de las 64 réplicas desplaza el inicio dentro de su intervalo de muestreo y vuelve a estimar la mediana tardía sobre bloques de residuos de unos 0,16 s. Se necesitan al menos 48 soluciones. Se cambia la ventana final en ±25 % y se omite cada uno de los cuatro sectores por turno. El rango recoge los percentiles empíricos próximos al 5 y 95 %, al menos un cuadro de margen y la sensibilidad a esas variaciones. El rango mide la sensibilidad del cálculo. No tiene calibración de cobertura.

La selección exige el seguimiento de 2.1.6, hasta tres veces el mayor tiempo de referencia o la duración de la guía. Si ambos ajustes difieren en más del mayor entre 0,15 s y 10 % del ajuste libre, se suspende la elección. El orden de comprobación y los demás límites se pueden consultar en [Context.swift](../../Sources/Context.swift). La variación del control vecino es la diferencia entre los cuantiles aproximados del 90 y 10 % de su señal filtrada de 100 × ln(G/R), dividida por la amplitud central. Un valor superior al 15 % bloquea la selección. Por sí sola, esta señal no identifica la causa de la variación. También puede cambiar por presión o movimiento del tejido.

## Evaluación

Se fijaron las reglas en f9686f0 antes de abrir las predicciones nuevas. Se compararon todos los campos de salida previos con b516bfe. La igualdad incluye los rechazos, el inicio de retirada, la región seguida, la decisión de mostrar una cifra y los intervalos. La verificación rechaza cualquier cambio en esos datos.

| Lote | Maniobras | Lecturas | Con cifra | Selección secundaria | Controles | Falsos positivos, antes y después |
|---|---:|---:|---:|---:|---:|---:|
| Banco habitual | 400 | 215 | 6 | 5 | 480 | 2 |
| Escenas con variaciones de luz y curva | 900 | 294 | 5 | 51 | 300 | 1 |
| **Total nuevo** | **1.300** | **509** | **11** | **56** | **780** | **3** |
| [Regresión de 2.1.6](resultados/regresion.csv) | 1.640 | 612 | 7 | 31 | 1.640 | 5 |

Hubo 498 intervalos sin cifra en el lote nuevo. La selección de contraste fue independiente de la autorización de una cifra principal. No hubo selección en ninguno de los tres [controles con falsos positivos](resultados/evaluacion_controles.csv), aunque mantienen sus intervalos. Dos controles mostraban recuperación desincronizada y el tercero, dos manchas. En las 3.280 regresiones, los cinco controles con lectura tampoco recibieron una selección. Esto no elimina los falsos positivos.

### Precisión en muestras emparejadas

| Subgrupo | Vídeos seleccionados | Cruce | Libre | Fija | Selector |
|---|---:|---:|---:|---:|---:|
| Con cruce y ajuste libre | 56 | 0,421 s | 0,367 s | — | 0,359 s |
| Con los tres métodos | 46 | 0,378 s | 0,389 s | 0,371 s | 0,379 s |
| Con guante | 45 | 0,414 s | 0,361 s | — | 0,354 s |
| Sin guante | 11 | 0,452 s | 0,393 s | — | 0,379 s |
| Varios dedos | 13 | 0,447 s | 0,168 s | — | 0,179 s |
| Dos componentes | 21 | 0,481 s | 0,596 s | — | 0,581 s |

Las celdas muestran el error absoluto medio frente al T90 programado menos el tiempo hasta el primer cuadro de retirada observable. Se omite el valor de meseta fija si falta en parte del subgrupo. Los grupos se superponen. El selector eligió el cruce en 8 vídeos, el ajuste libre en 10 y el fijo en 38. En 11 de 56 casos el error del selector superó 0,5 s. En los 46 casos con los tres motores disponibles el ajuste fijo tuvo el menor error medio. En los registros de dos componentes, el cruce superó a la selección.

Los 56 vídeos procedían de 18 escenas. Al ponderar cada semilla por igual y remuestrear escenas completas 10.000 veces, la diferencia de error entre selector y ajuste libre fue de −0,008 s. Los percentiles 2,5 y 97,5 fueron −0,024 y +0,007 s. El rango incluye cero. Excluir las abstenciones puede favorecer a un método selectivo, por lo que las cifras no estiman el error de los 1.300 vídeos positivos ni la precisión en personas.

### Dónde se abstuvo

En las 453 lecturas sin selección hubo 211 casos con seguimiento breve, 113 en los que el final difería del reposo, 62 con color variable en el control vecino, 51 con discordancia espacial, 15 con ajuste insuficiente y uno con segunda referencia. Se registra el primer motivo aplicable. Los 450 vídeos deliberadamente truncados se quedaron sin selección, incluso los 150 con una lectura del método original. Tampoco se produjo una selección bajo el cambio de balance de blancos simulado. Son limitaciones concretas de cobertura.

## Exportación

Los 67 campos previos del CSV palmar se conservan en su orden. La versión cambia a 2.1.7. La [lectura ciega](../../Sources/Review.swift) añade los mismos 14 campos a la derecha. Las celdas sin medida quedan vacías.

| Campos | Significado |
|---|---|
| contexto, motor_contraste, t90_contraste_s | Motivo, método seleccionado y duración experimental desde la retirada. No sustituye desde_retirada_s. |
| registro_tras_retirada_s, seguimiento_objetivo_s | Segundos observados y horizonte mínimo de comprobación del algoritmo. Para grabar se conserva la guía de 10–15 s. |
| variacion_control_fraccion, diferencia_ajustes_s | Variación relativa de la zona vecina y diferencia absoluta de tiempos entre ajustes. |
| t90_meseta_fija_s, sensibilidad_fija_min_s, sensibilidad_fija_max_s | Estimación del ajuste fijo y extremos de sensibilidad. Puede existir un ajuste aunque se descarte la selección. |
| ventana_meseta_fija_s, forma_fija, rms_fija, replicas_fija | Duración de la ventana, exponente, raíz del error cuadrático medio normalizado y número de réplicas útiles. |

## Reproducir

Se necesita macOS con Swift, FFmpeg y Python 3 con NumPy y OpenCV. Usar un clon con el historial de b516bfe y 88ca7d2. La evaluación obtiene las etiquetas después de ejecutar los dos binarios sobre los mismos archivos. El informe HTML se construye con los CSV agregados publicados.

~~~bash
./signal-test.sh
./pulpejo-test.sh
./Research/Motores/ensayar.sh
./Research/Motores/ensayar.sh --regresion
python3 Research/Motores/informe.py build/Motores-T90.html
~~~

La versión del sistema, las bibliotecas y la decodificación de vídeo pueden afectar a los resultados. No se entrenó una nueva red anatómica ni se realizó validación clínica.
