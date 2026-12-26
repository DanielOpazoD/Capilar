# Capilar 623–629 · Separar color de tejido, entorno y procesado

**629 pasa a ser el lector experimental de Directa 570 del iPhone sin accesorios.** Se mantiene 588B para la señal de dos iluminadores modulados. Ninguna instalación del teléfono cambia con esta decisión. Las pruebas son de simulación, sin validación clínica.

[Comparación interactiva](Capilar629.html) · [Explorar las tres señales y el fallo de 627](Capilar627-Optica.html) · [Tabla por escenario y duración](Resumen629.csv) · [Resultados y diferencias pareadas](Resultados629.json) · [Selección](Decision629.json)


## Segunda evaluación, con familias distintas a las de 627

Cada escenario contiene 27.212 secuencias de 3.376 familias o perfiles. Hay 3.472 recuperaciones hasta 8 s, 20.364 controles sin T90 tisular y 3.376 cruces posteriores. Solo cambia el procesado en las 16.384 secuencias de dos luces ambientales. Las dos columnas de escenarios son alternativas, comparten observaciones y no se suman. No son 27.212 grabaciones reales.

| Indicador | 621 ordinaria | 629 ordinaria | 621 con ajuste | 629 con ajuste |
|---|---:|---:|---:|---:|
| Mediciones entre las 3.472 recuperaciones | 1.176 | 1.208 | 1.260 | 1.266 |
| Cobertura | 33,87 % | 34,79 % | 36,29 % | 36,46 % |
| Aciertos con error < 0,5 s | 1.170 | 1.203 | 1.220 | 1.239 |
| Error absoluto medio de las cifras válidas | 0,06992 s | 0,06949 s | 0,12766 s | 0,11559 s |
| Error medio en las mismas recuperaciones | 0,07003 s | 0,07048 s | 0,12757 s | 0,11553 s |
| Falsas alarmas en 20.364 controles | 146 | 135 | 152 | 136 |
| Cifras anticipadas en 3.376 cruces posteriores a 8 s | 9 | 8 | 34 | 34 |
| Mediciones entre 2.152 recuperaciones de 6 a 8 s | 613 | 629 | 688 | 690 |
| Aciertos de 6 a 8 s | 610 | 627 | 659 | 671 |
| Mediciones entre 868 recuperaciones de 7,5 a 8 s | 172 | 172 | 200 | 199 |
| Aciertos de 7,5 a 8 s | 172 | 172 | 187 | 195 |

La cobertura es la proporción de recuperaciones de referencia con una cifra. El error se calcula solo sobre recuperaciones con cifra. Una falsa alarma es asignar un tiempo a un control sin cruce. Una anticipación es asignar un tiempo a una llegada posterior a 8 s. **Ningún control ni cruce tardío rechazado por 621 pasó a recibir una cifra de 629** en estos escenarios. Esto no garantiza que no aparezcan casos nuevos fuera de la prueba.

La cobertura subió 0,92 puntos porcentuales en la condición ordinaria, con intervalo del 95 % de +0,58 a +1,30. Con ajuste subió 0,17 puntos, con intervalo de −0,06 a +0,40. En el segundo caso sigue siendo compatible con no ganar cobertura. El cambio del error absoluto en las 1.172 llegadas comunes ordinarias fue +0,00045 s (−0,00140 a +0,00229). En las 1.255 comunes con ajuste fue −0,01203 s (−0,01565 a −0,00866). El balance U2 mejoró 1,15 puntos (0,77 a 1,56) y 1,08 puntos (0,60 a 1,65), respectivamente.

**De dónde viene la ganancia.** La condición ordinaria recupera 36 cifras y retira cuatro. Con ajuste se recuperan 11 y se retiran cinco. Todas las incorporaciones corresponden a escenas de dos luces. En la serie general se pierden tres lecturas. En las 588 capturas sintéticas que pasaron por Swift se pierde una, de 93 a 92 sobre 144 llegadas, mientras el error común baja de 0,0592 a 0,0562 s y las alarmas de 12 a 10. Los 13 fallos de seguimiento o bloqueo siguen incluidos. La mejora global aún no demuestra una ganancia de cobertura del extractor del iPhone.

**La misma escena con dos cámaras simuladas.** En las 479 recuperaciones que ambos modelos midieron en las dos condiciones, el cambio absoluto del T90 bajó de 0,163 a 0,131 s. La diferencia fue −0,031 s (−0,037 a −0,025). Persiste un adelanto medio de 0,071 s al activar el ajuste. De 2.048 llegadas, 629 acierta en ambas versiones en 478 frente a 453 de 621. También depende más de la versión para decidir si entrega cifra, con 162 casos que solo mide en una condición frente a 152. [Análisis de estabilidad](Estabilidad629.json).

**Qué sigue fallando.** En el escenario ordinario 109 de las 135 falsas alarmas son mezclas de recuperación parcial y luz, 15 son sombras, nueve son copias ópticas y dos giros. Con ajuste son 110, 15, nueve y dos. Hay 34 anticipaciones con ajuste, sin mejora respecto a 621. Quedan sin cifra cerca de dos de cada tres recuperaciones. El siguiente contraste útil es observar la misma maniobra con una referencia de iluminación independiente y un tiempo de referencia anotado sin mirar la salida del lector.


## Prueba adicional fuera de la selección

Se aplicaron 621 y 629, ya fijados, a las 1.024 escenas de la prueba de deriva cromática, antes y después de cambiar el color. Esta prueba usa las mismas 128 familias que CambioLuz627. Se analiza por separado del examen de 629.

| 629 en 128 recuperaciones | Sin perturbación | Con deriva | Con deriva y corrección exploratoria |
|---|---:|---:|---:|
| Superan controles iniciales de 607 | 94 | 32 | 96 |
| Aceptadas por 612R | 26 | 0 | 17 |
| Aciertos del reloj 624 antes de filtrar | 127 | 35 | 120 |
| Mediciones de 629 | 31 | 0 | 19 |
| Aciertos de 629 | 31 | 0 | 18 |
| Falsas alarmas en 768 controles | 2 | 0 | 1 |

El error del reloj 624 sin seleccionar pasó de 0,084 a 1,151 s. Tanto los controles de entrada como la estimación temporal se deterioraron. Esta deriva quedó fuera de la representación aprendida. En un ensayo posterior se estimó la dirección de cambio de color de la compresión y se retiró una componente cromática transversal usando únicamente la toma. El error del reloj antes del filtro bajó a 0,163 s. Apareció una falsa alarma frente a la misma toma perturbada sin corregir. La [corrección exploratoria](estres629.py) conoce una aproximación al eje cromático del generador y **no se usa en el lector promovido**. En [Estres629.json](Estres629.json), fpNuevo compara con 621 bajo el mismo preprocesado, no entre columnas de esta tabla. Una nueva prueba debe variar el espectro, la dirección y la intensidad de la luz independientemente del diseño de la corrección.

## Qué ve cada lector

El objetivo sigue siendo el primer cruce del 90 % de recuperación programada del tejido. La observación empieza en la retirada anotada y llega hasta 10 s. El lector puede dar una cifra en (0, 8] s o abstenerse. Una abstención tampoco identifica un relleno prolongado. Se mantiene 588B para el formato de iluminadores modulados, que tiene entradas distintas.

La entrada pasiva es una exportación de Directa 570 con el sitio ya elegido. Se toman 20 muestras basales y 101 muestras a 10 Hz desde la retirada. El análisis es retrospectivo. Usa 13 zonas del centro y ocho periféricas, sus contrastes de color, textura y ángulos disponibles. No recibe la variante de cámara, la semilla ni la otra exposición. No prueba si localiza correctamente el dedo con guantes o varios dedos, ni si fecha por sí solo el inicio de la retirada.

**623 y 624.** Simular dos versiones de una misma escena y modificar solo la respuesta de la cámara. La red temporal combina proyecciones espaciales con convoluciones dilatadas, una descripción global y tres salidas de contraste. Estas señales vuelven a entrar en el cálculo de la recuperación y del reloj. La pérdida supervisa el cambio de color, penaliza que la suma difiera de la observación y que cambie el tejido al alterar el procesado. El entrenamiento contrasta explícitamente cada llegada con un caso de recuperación parcial que la luz hace parecer completa.

Las tres señales son una descomposición elegida para este simulador. La unidad es 22 × Δlog(R/G) respecto al reposo, promediada en los 13 centros.

1. El **tejido** es el contraste que daría el modelo de absorción bajo luz uniforme, postura fija y la misma curva tonal. Es un indicador óptico indirecto de recuperación.
2. El **entorno** recoge la diferencia entre ese contraste y la escena ordinaria. Incluye iluminación, reflejos, movimiento, ruido y efectos de la respuesta tonal fija.
3. El **procesador** recoge el efecto adicional del ajuste de cámara que tiene memoria temporal.

Esta definición no identifica por separado todos los procesos del iPhone ni mide flujo sanguíneo absoluto. La suma puede ser exacta aunque los componentes sean erróneos. En controles que copian exactamente las señales de una llegada, ningún lector que reciba solo esas señales puede decidir distinto entre las dos.

**Entrenamiento.** Cuatro NVIDIA L4 en Google Cloud, una red por GPU y 10.600 pasos por red con lotes de 128. Las redes 0 y 1 comparten familias, inicialización y exposiciones para la comparación controlada. La 0 omite la supervisión de componentes y de la adaptación, la 1 la incluye. Las réplicas 2 y 3 usan familias y pesos de pérdida distintos. Se usaron 18.432 familias sintéticas distintas, 147.456 escenas y dos versiones de cada escena. Las 5.427.200 presentaciones incluyen repeticiones. Los generadores proceden de 590, 594, 596 y 602. El ajuste para entrenar usa dos escalas de memoria y un vecindario anisótropo. La prueba con ajuste usa la intervención de 618, de una escala. Comparten supuestos y no representan todos los sistemas de procesado móvil.

La ejecución estimó USD 0,35 incluyendo espera, sin comprobante de facturación. [Registro del entrenamiento](nube/Nube.json) y [comprobación de limpieza](nube/Restauracion.json). Se retiraron los trabajos, el depósito y la cuenta temporal. El conjunto de servicios y las vinculaciones de roles revisadas volvieron al estado anterior. Solo se enviaron código y simuladores. No se usaron grabaciones personales, pacientes ni la reserva 2.1.5.


## Qué aportó la red

La [prueba óptica](Optica627.json) utilizó 128 familias nuevas y 1.024 pares. El comparador simple asigna todo el contraste observado al tejido y cero al resto. Esto favorece al comparador para el procesador ordinario, que por definición es cero.

| Error absoluto medio de contraste | Tejido | Entorno | Procesador |
|---|---:|---:|---:|
| Ordinaria, simple | 0,0473 | 0,0473 | 0 |
| Ordinaria, red | 0,0097 | 0,0102 | 0,0040 |
| Con ajuste, simple | 0,0560 | 0,0473 | 0,0227 |
| Con ajuste, red | 0,0114 | 0,0115 | 0,0084 |

Al cambiar únicamente la cámara, la variación media del tejido reconstruido bajó de 0,02266 a 0,00488, un 78,5 %. La red aún atribuyó al entorno una variación espuria de 0,00717. Este porcentaje describe estabilidad del color, sin equivalencia directa en segundos.

En [otra prueba de 1.024 pares](CambioLuz627.json) se añadió solo una perturbación cromática después de la captura, manteniendo fijo el verde. La proyección de la respuesta sobre esa perturbación fue 0,898 para el entorno, 0,084 para el tejido y 0,016 para el procesador. La proyección permite cancelaciones de signo. En valor absoluto, la contaminación media del tejido fue 0,0684 frente a un cambio de luz de 0,1539, un 44,5 %. Una regla que atribuyera siempre todo cambio al entorno acertaría por construcción en esta intervención aislada. Sigue siendo difícil distinguir una luz localizada de la absorción.

En la primera evaluación de tiempo, con dos luces, la supervisión conjunta elevó el área bajo la curva ROC para distinguir llegadas de controles mixtos de 0,9595 a 0,9638 y bajó el error medio sin filtro de 0,1042 a 0,0955 s. Con ajuste local, el área pasó de 0,9567 a 0,9604 y el error subió de 0,1727 a 0,1741 s. En la serie general el área bajó de 0,8900 a 0,8892. Es una sola comparación controlada entre redes individuales. La ganancia final también depende de la combinación de relojes y de la selección de tomas.


## Cómo se tomaron las decisiones

**625 y 626.** Las nueve series de 618 y 619 se usaron para ajustar la corrección robusta del reloj y la puntuación logística. Las dos exposiciones de una misma familia se ponderaron a la mitad. Las ocho series de 620 y 621 también se emplearon para explorar umbrales. Todo ello es desarrollo. La corrección máxima respecto al reloj previo a la abstención es 0,35 s. Una puntuación alta no garantiza que exista un T90. [Reglas iniciales](Criterio626.md) y [resultados de desarrollo](Desarrollo626.json).

**627.** En 4.048 familias nuevas, 32.724 secuencias por escenario, incluidas 980 capturas sintéticas del extractor Swift, [ganó 626S](Decision627.json). Las 54 capturas fallidas se mantuvieron en los denominadores. En la condición ordinaria 626S redujo las falsas alarmas de 216 a 208, perdió una lectura y pasó de 1.474 a 1.473 aciertos. Con ajuste redujo las alarmas de 230 a 215, perdió dos lecturas y pasó de 1.489 a 1.496 aciertos. El [cambio absoluto del T90 al modificar la cámara](Estabilidad627.json) bajó de 0,170 a 0,134 s entre las 456 llegadas que los dos lectores midieron en ambas versiones.

La variante 627 ganó 38 y 16 cifras netas, pero añadió una falsa alarma en ambos escenarios. Era la misma familia 8205018.6. El tejido llegó solo al 85,88 % y la luz compensó el resto. La red informó 5,04 y 4,87 s. El primer ejemplo del [visor óptico](Capilar627-Optica.html) reproduce ese fallo. Se eligió después de examinar los resultados y queda excluido de las estadísticas ópticas. El control 7203091.6 de una ronda anterior, con un máximo de 77,79 %, también se conserva como regresión. [Comparación de variantes](Capilar627.html) y [resultados de la primera prueba](Resultados627.json).

**628 y 629.** La observación que cambió la estrategia fue que tanto la proyección del color centro-periferia como la reconstrucción del tejido pasaban al lado opuesto del reposo en aquel control. Para recuperar una abstención se exige que ambas se mantengan del lado inicial, a menos del 10 % del déficit. Las tres variantes difieren en cuánto penalizan el desacuerdo y la posibilidad de compensación por iluminación. Una recuperación real con sobrepaso también podría perderse. La condición solo permite rescates y se aplica a tiempos propuestos de hasta 7,9 s. Se conservaron las mediciones de 626S. El banco 627 pasó a ser desarrollo y se [congelaron las reglas](Criterio628.md) antes de abrir 629.

En las dos evaluaciones se aplica el mismo criterio. Se descartan candidatos que agreguen un solo falso positivo o una anticipación por identidad en cualquiera de las dos condiciones, o que empeoren más de 0,005 s el error absoluto medio común. U2 vale cien veces la diferencia entre aciertos y errores sobre todas las llegadas, menos dos veces las tasas porcentuales de falsas alarmas y de anticipaciones. Se elige por U2 medio de ambos escenarios y se desempata por cambio de error común. El criterio refleja una política experimental. Las diferencias y sus intervalos del 95 % usan 2.000 remuestreos por familia estratificados por serie. No corrigen la elección entre variantes ni la distancia entre simulación y realidad.

## Uso y reproducción

El selector trabaja con un JSON de Directa 570 y la marca del primer movimiento de retirada en el reloj de la cámara. El valor 4000000 solo corresponde al ejemplo incluido, deliberadamente ambiguo. Una grabación MOV común no contiene las señales requeridas. Desde la raíz de Capilar, con Python 3.12, NumPy y PyTorch, se puede ejecutar lo siguiente.

```bash
python3 -B Research/ModeloActual/actual.py
python3 -B Research/ModeloActual/actual.py Research/Ciclos590/ejemplos/par-identico.json --retirada-us 4000000 --guardar-componentes componentes.csv --guardar-color zonas.csv
```

Los destinos son opcionales y deben ser nuevos. El primer CSV registra el contraste observado, las tres salidas de 624 y su error de suma cada 0,1 s. El segundo conserva la reconstrucción por zona de 609. Las curvas pueden exportarse aunque el resultado sea una abstención, si la señal superó los controles de entrada.

Para repetir las pruebas con pesos incluidos, desde Research/Ciclos623 se necesita también SciPy. Los bancos Swift completos requieren macOS con Xcode. Para repetir ambos ensayos conviene disponer de 12 GB libres. Con Apple Silicon se puede elegir MPS como en la ejecución original.

```bash
bash reproducir629.sh --pruebas
CAPILAR_610=mps CAPILAR_616=mps CAPILAR_624=mps bash reproducir627.sh
CAPILAR_610=mps CAPILAR_616=mps CAPILAR_624=mps bash reproducir629.sh
```

Las pruebas portátiles omiten regresiones que necesitan bancos locales no incluidos. Los scripts crean archivos en build/ciclos623 sin conectarse a la nube. Los CSV Predicciones627 y Predicciones629 contienen la salida por toma. Ambas exposiciones de una familia se identifican por la serie y la misma identidad. Los visores HTML se pueden abrir sin conexión. Los últimos decimales pueden variar con el dispositivo.

El reentrenamiento se documenta por separado del uso del lector. Las fuentes y huellas de integridad están en nube/. Para rehacer la calibración de 625 se necesitan los bancos de desarrollo de Ciclos614 y sus cachés, SciPy y scikit-learn. Tras cargar entorno.sh se ejecutan referencia625.py e inferir625.py sin argumentos y a continuación ajustar625.py y desarrollo626.py. Eso reemplaza el ajuste local. Los scripts de reproducción ordinarios usan los pesos guardados.
