# Capilar 66 · Qué se está moviendo y qué está recuperando color

Investigación del 17 de diciembre de 2026. Prueba técnica con secuencias sintéticas. Sin validación clínica.

**Decisión de la ronda.** Conservar el lector de referencia. La red distingue mejor la zona que recupera color cuando observa una secuencia completa. En el examen principal evitó tres tiempos falsos y conservó los 37 aciertos. En otra configuración de cámara dejó pasar los cuatro errores y descartó un acierto. La mejora todavía depende del escenario. El filtro se ejecuta en investigación y la aplicación de iPhone sigue igual.

## Cómo explorarlo

Abre `Laboratorio.html` en la carpeta de entrega. Funciona sin conexión. En **Operador**, pulsa **Presión** y **Retirada** para seguir el dedo que se aparta. En **Huella** puedes verificar el lugar de la compresión. Alterna **Déficit** con **Relleno** para distinguir el color pendiente de recuperar del cambio reciente.

Las seis primeras maniobras se eligieron por condición, sin consultar la decisión del lector. Las dos últimas se eligieron por su desenlace. Ambas se detienen al 89,5 %. Pulsa **Decisión** para ver la última muestra que pudo usar el filtro. En el ejemplo 7 se evitó una lectura de 2,87 s. En el 8 persistió una de 2,67 s. El gráfico muestra actividad relativa en las doce celdas con mayor señal de cada instante. Las celdas pueden cambiar. La altura del gráfico no es el porcentaje recuperado.

`Ver-Capas-66.command` abre en el Mac un video vertical de proporción aproximada 9:16. El visor toma hasta 16 segundos desde el inicio, a cuatro muestras por segundo. Compara el análisis de la secuencia con el de cada imagen. No informa T90 en personas. El HTML resultante contiene fotogramas del video. Se guarda con acceso exclusivo del usuario en `Capilar/build/r66/privados`. Evita compartirlo si la grabación es privada.

## Qué se mide

El cero corresponde al primer movimiento de retirada del operador, incluso si todavía tapa el pulpejo. El T90 simulado corresponde a la recuperación del 90 % en la zona que recibió la presión. Se observan hasta diez segundos después de la retirada. Las imágenes anteriores permiten conocer el reposo y el contacto. El modelo observa cambios de apariencia. Una cámara RGB por sí sola no identifica de manera inequívoca la perfusión ni la fuerza aplicada.

El simulador de la ronda 65 genera otra anatomía y otro material para cada semilla, con pliegues, relieve, textura y deformación. Se mantiene la trayectoria de recuperación sobre 13 zonas de la superficie. Las etiquetas se construyen con la geometría, oclusión, atenuación y reflejo de la escena, antes de codificar el video. Se proyectan con movimiento y desenfoque. La red recibe exclusivamente los fotogramas decodificados. La separación de personas aquí significa semillas de manos simuladas distintas. Todos los bancos comparten la misma familia de generadores.

## Qué aprendieron las tres redes

El primer modelo analiza una imagen. El segundo añade cambios respecto al primer fotograma y a medio segundo antes. El tercero usa también cromaticidad logarítmica y una comparación de un segundo. Los dos últimos integran información pasada a varias escalas. La predicción conjunta es su media con pesos iguales. La entrada tiene 80 × 48 píxeles y cada mapa tiene 40 × 24 celdas. Los mapas pueden superponerse. Por ejemplo, un reflejo y una recuperación pueden coincidir sobre tejido visible.

| Mapa y significado | Imagen individual | Dos redes temporales | Otra cámara, temporales |
|---|---:|---:|---:|
| Tejido visible de la persona, incluidos dedos vecinos | 0,986 | 0,987 | 0,989 |
| Dedo del operador, con uña o guante | 0,973 | 0,982 | 0,983 |
| Sombra proyectada sobre el tejido visible | 0,750 | 0,805 | 0,788 |
| Reflejo especular sobre el tejido | 0,832 | 0,842 | 0,832 |
| Huella de la compresión en el pulpejo | 0,663 | 0,900 | 0,907 |
| Blanqueamiento residual en la huella | 0,599 | 0,783 | 0,824 |
| Recuperación local en los últimos 0,5 s | 0,539 | 0,788 | 0,769 |

Las dos primeras columnas de resultados usan los mismos 960 videos del examen principal. El coeficiente Dice es el doble de la intersección dividido por la suma de los tamaños estimado y simulado. Se agregan celdas e instantes, incluso de videos sin lectura. Los últimos tres mapas se evalúan cuando el pulpejo queda descubierto. Los umbrales de binarización fijados en el plan, en orden, son 0,5, 0,5, 0,10, 0,25, 0,25, 0,05 y 0,02. Los valores Dice reflejan coincidencia espacial con la simulación. No indican la probabilidad de acertar el T90.

La función de pérdida combina entropía cruzada ponderada y Dice suave. Los tres últimos mapas tienen supervisión desde la retirada, sin imputar recuperación bajo el operador y excluyendo celdas saturadas o dominadas por el reflejo. Dos salidas auxiliares estiman cuánto falta y si ya ocurrió el cruce. El instante de retirada, el caso, la anatomía real del simulador y el T90 programado no se proporcionan a la red en inferencia.

## Resultados del lector

La referencia es la cadena protegida de Capilar 63 usada en 65. Una cifra es válida para el cálculo del error si hay un cruce y se emite después de alcanzarlo o en ese instante. Un acierto requiere además error absoluto estrictamente menor de 0,5 s. La cobertura usa todos los videos con cruce como denominador. Un tiempo en un control sin cruce es un falso positivo. Una decisión anticipada también se penaliza y se informa por separado.

| Indicador | Principal previo | Principal con red | Otra cámara previa | Otra cámara con red |
|---|---:|---:|---:|---:|
| Cifras válidas / videos con cruce | 53/480 | 53/480 | 154/288 | 153/288 |
| Cobertura | 11,04 % | 11,04 % | 53,47 % | 53,13 % |
| Aciertos / videos con cruce | 37/480 | 37/480 | 98/288 | 97/288 |
| Aciertos entre cifras válidas | 69,81 % | 69,81 % | 63,64 % | 63,40 % |
| Error absoluto medio entre cifras válidas | 0,409 s | 0,409 s | 0,494 s | 0,495 s |
| Falsos positivos / controles | 11/480 | 8/480 | 4/288 | 4/288 |
| Tasa de falsos positivos | 2,29 % | 1,67 % | 1,39 % | 1,39 % |
| Manos con al menos un falso positivo | 10/160 | 8/160 | 3/96 | 3/96 |
| Anticipaciones | 0 | 0 | 0 | 0 |

El cambio en la tasa de falsos positivos del examen fue de −0,625 puntos porcentuales. El intervalo exploratorio del 95 % va de −1,46 a 0 puntos, mediante 10.000 remuestreos emparejados por mano. Los datos son compatibles con una diferencia nula. Las cámaras corresponden a grupos de manos diferentes. En la segunda serie se redujeron movimiento e inclinación, se quitó el destello dinámico intenso y se variaron exposición automática y compresión. La diferencia de cobertura entre series no se puede atribuir a un solo factor.

| Recuperación programada | Principal, válidas | Principal, aciertos | Otra cámara, válidas | Otra cámara, aciertos |
|---|---:|---:|---:|---:|
| Rápida, 1,2 a 3,0 s | 35/160 | 26/160 | 78/96 | 54/96 |
| Intermedia, 3,1 a 5,9 s | 16/160 | 10/160 | 61/96 | 39/96 |
| Lenta, 6,0 a 9,5 s | 2/160 | 1/160 | 14/96 | 4/96 |

En las 160 recuperaciones lentas del examen principal, 37 no superaron la localización inicial del blanco y 121 llegaron al análisis posterior sin obtener cifra. Solo dos llegaron al filtro. Para mejorar la cobertura habrá que intervenir antes de la decisión original. El diseño elegido para esta ronda permite estudiar los errores con una garantía sencilla de que el filtro no puede añadir tiempos falsos.

## Dónde se producen los errores

- En los 160 controles sin cambio de absorción del examen principal no hubo tiempos falsos. Los 11 iniciales aparecieron cuando el color sí cambió, pero se detuvo al 89,5 %. En los pares sin sombra adicional de contacto se pasó de 7 a 4. En los pares con sombra de contacto se mantuvieron 4. Las tres supresiones ocurrieron con guante y cámara habitual.
- La señal sobre las celdas que realmente cambiaban fue mayor que en el control nulo de la misma mano en 480 de 480 pares. La red de imagen individual también lo consiguió. Esta comparación es insuficiente para demostrar que la red conoce el final. En los controles nulos, durante los primeros tres segundos y con la huella visible, la fracción media de celdas e instantes con actividad espuria fue 0,99 %. Es un indicador distinto de emitir un tiempo falso.
- En el segundo banco el filtro eliminó una cifra rápida con error de 0,388 s. No evitó ninguno de los cuatro falsos positivos. En la revisión posterior de 65 evitó uno de tres falsos positivos en 400 videos del grupo móvil a costa de dos de sus 28 aciertos. En 420 pruebas de sombra evitó uno de siete sin perder aciertos. El fallo conocido de 2,88 s con sombra de contacto persistió.
- La prueba con mapas ópticos perfectos de desarrollo evitó como máximo uno de 22 errores sin perder aciertos mediante cuatro reglas simples. Esto limita la utilidad de esas reglas concretas. Queda abierta la posibilidad de explotar la trayectoria temporal de otra manera.

## Cómo se protegió la comparación

| Banco | Manos | MP4 distintos | Uso |
|---|---:|---:|---|
| Entrenamiento | 256 | 512 | Actualizar pesos |
| Verificación | 32 | 64 | Elegir la iteración |
| Ajuste | 96 | 576 | Diseñar la decisión |
| Estable | 128 | 768 | Ampliar desarrollo |
| Examen principal | 160 | 960 | Medir con regla congelada |
| Otra cámara | 96 | 576 | Medir transferencia |
| Total sin piloto ni casos de 65 | 768 | 3.456 | Sin semillas ni archivos compartidos |

Cada mano de desarrollo o evaluación tiene tres curvas que cruzan el 90 %, un control sin cambio de absorción y un par detenido al 89,5 % con distinta sombra. Se probaron curvas simples, dobles y con pausa. El examen principal contiene 80 manos habituales y 80 con giro. La segunda cámara usa constantes de exposición de 0,11 o 1,9 y compresión CRF 17 o 25. Se mantuvo cerrada la reserva 2.1.5.

La ampliación del desarrollo se decidió antes de examinar los resultados de los bancos de prueba. En las primeras 96 manos solo había cinco falsos positivos y 18 aciertos. Con las 224 manos se compararon doce indicadores. Se pidió conservar al menos el 97,5 % de las cifras válidas y de los aciertos de desarrollo y se priorizó reducir el número de manos con errores. En desarrollo se pasó de 22 a 17 falsos positivos, de 250 a 244 cifras válidas y de 145 a 142 aciertos.

El umbral guardado en `Politica.json` retira la cifra si la media de tres indicadores supera 0,3705717673. Se toman las medianas de las últimas cuatro muestras disponibles de déficit local proyectado sobre la huella, déficit global y duda de cruce. Es un índice sin calibración probabilística. El filtro no puede inventar ni adelantar una lectura, ni cambiar un T90. Conservó las tres marcas temporales de las 479 cifras mantenidas en los cuatro bancos de decisión.

Para recomendar el filtro ambas evaluaciones debían reducir los falsos positivos, retener al menos el 95 % de aciertos y cifras válidas y limitar el aumento del error medio a 0,02 s. La segunda no pasó el primer criterio. No se reajustó el umbral con los errores observados.

En desarrollo se alteraron y eliminaron los fotogramas futuros de 200 secuencias. Ninguna salida previa de las tres redes cambió. Por separado se volvió a generar el MP4 hasta la decisión en 200 emisiones y hasta los 7,5 s posteriores a la retirada en 48 abstenciones. Coincidieron 59.187 y 13.091 fotogramas decodificados respectivamente. No cambió ninguna decisión en esas pruebas, con tolerancia temporal de 0,001 s. No constituyen una prueba de causalidad para cualquier video imaginable.

## Fallo al iniciar la grabación durante la presión

Una observación local motivó una prueba adicional después de congelar la regla. Recortamos la secuencia rápida de cada mano para empezar alrededor de 1,2 s antes de la retirada, en plena presión. Comparamos las mismas doce muestras con y sin imágenes anteriores. El primer fotograma deja de representar la piel descubierta. La red temporal puede intercambiar al operador y al tejido cuando el dedo se retira.

| Coincidencia Dice del operador durante la presión | Secuencia completa | Inicio recortado | Imagen aislada del recorte |
|---|---:|---:|---:|
| 160 manos del examen | 0,983 | 0,031 | 0,975 |
| 96 manos de la otra cámara | 0,984 | 0,027 | 0,974 |

El visor advierte y oculta inicialmente las estimaciones si la red estática reconoce al operador en al menos el 2 % de la imagen en las dos primeras muestras. Este control exploratorio marcó los 256 recortes y ninguno de los 256 inicios completos en estas dos series. Se probó retrospectivamente en un solo tipo de recorte. Su rendimiento real y su respuesta a otras formas de oclusión siguen abiertos. No interviene en las tablas anteriores. Las estimaciones de la red estática también pueden ser erróneas.

Para investigar el inicio completo, graba entre uno y dos segundos con el pulpejo descubierto antes de comprimir. Mantén el encuadre durante la retirada y hasta diez segundos después. La prioridad para la ronda siguiente es entrenar con comienzos completos y recortados de la misma mano, contrastar una referencia de reposo con la reconstrucción del tejido y conectar los mapas con el seguimiento antes de la abstención del lector.

## Entrenamiento y trazabilidad

Se consultó a Fable 5.2 con esfuerzo máximo y a Gemini 4 Neon con XHigh. De la primera revisión se incorporaron la prueba con superficies conocidas, los cortes antes de codificar, la evaluación adicional de cámara y la incertidumbre por mano. De la segunda, la separación entre actividad y déficit, la superposición de causas y el tratamiento de oclusión y saturación. La regla y los resultados son responsabilidad de esta implementación.

Se usaron tres tareas simultáneas de Google Cloud Run con una NVIDIA RTX PRO 6000 Blackwell por tarea. Se enviaron únicamente los programas de entrenamiento, el entorno y las simulaciones de entrenamiento y verificación. No se subieron videos personales. Cada red completó 3.200 pasos de ocho secuencias con repeticiones y aumentos de datos. Son 76.800 presentaciones en total, de 512 secuencias de entrenamiento originales.

| Red | Parámetros | Paso elegido por verificación | Segundos del proceso de entrenamiento |
|---|---:|---:|---:|
| Una imagen | 177.801 | 1.600 | 40,61 |
| Temporal | 426.137 | 1.600 | 51,84 |
| Temporal y cromaticidad | 476.193 | 2.200 | 54,23 |

La fase de ejecución en la nube duró 147,58 s y la construcción del entorno 585,70 s. El cálculo orientativo de US$0,79 usa la duración observada por el cliente de 276,14 s para cada una de las tres tareas, 20 CPU y 80 GiB por tarea y una construcción. Véanse [precios de Cloud Run](https://cloud.google.com/run/pricing) y [precios de Cloud Build](https://cloud.google.com/build/pricing). Excluye posibles impuestos, almacenamiento y transferencias. No se verificó el cargo facturado ni qué parte se cubrió con créditos. Se retiraron el trabajo, el repositorio de imágenes, el almacenamiento y las cuentas temporales. Se comprobó la restauración de los servicios y los permisos temporales.

`Plan.md` registra el diseño. `Entrenamiento.json` conserva parámetros, pérdidas y firmas SHA-256. `Politica.json` identifica la regla, sus alternativas y los archivos congelados. `Resultados.json` recoge los resultados por escenario. En los CSV, `base_` indica el lector original y `red_` el resultado tras el filtro. `T` es el tiempo de cruce programado, vacío en controles. `held` indica que se retiró la cifra. `onset` y `at` son el origen y el instante de emisión del lector, medidos desde el inicio del archivo. `reason=ok` solo indica que se pudo extraer el blanco inicial.

## Reproducción local

Desde `Capilar/Research/Capas66`, usar el entorno compartido de las rondas 61 a 65, con Python 3.12, PyTorch 2.15, NumPy 2.5, OpenCV 5.1, FFmpeg con libx264 y los pesos previos. El laboratorio exportado se abre directamente. Para comprobar la entrega y abrir un video local en macOS se pueden ejecutar estos comandos.

```bash
export P="${P:-$PWD/../../../work/env/bin/python}"
. ./entorno.sh
"$P" -B pruebas66.py
./Ver-Capas-66.command
```

Las dos pruebas que requieren los CSV y la lectura original se omiten si faltan esos archivos. Con los datos completos deben ejecutarse ocho pruebas sin omisiones. La secuencia siguiente reconstruye el estudio con los pesos guardados. Las pruebas históricas requieren además los bancos locales de la ronda 65. Los MP4 intermedios, las predicciones por celda y los datos personales se mantienen fuera de Git.

```bash
mkdir -p ../../build/r66 ../../../outputs/Capilar-66
NCPU=12 "$P" -Bu banco66.py piloto entrena verifica paquete ajuste estable examen camara
for grupo in ajuste estable; do
    "$P" -B referencia66.py "$grupo"
done
"$P" -B inferir66.py piloto ajuste estable causal
"$P" -B metricas66.py ajuste
"$P" -B oraculo66.py ajuste estable
"$P" -B evaluar66.py congelar
"$P" -B evaluar66.py ajuste estable
for grupo in examen camara; do
    "$P" -B referencia66.py "$grupo"
    "$P" -B inferir66.py "$grupo"
    "$P" -B evaluar66.py "$grupo"
    "$P" -B metricas66.py "$grupo"
done
"$P" -B prefijos66.py
"$P" -B prefijos66.py --sin-cifra
"$P" -B inicio66.py
"$P" -B historial66.py
"$P" -B entregar66.py
"$P" -B visor66.py
"$P" -B pruebas66.py
NODE_PATH="$PWD/../../build/r46/check/node_modules" B="$PWD/../../build/r66" node verificar66.cjs ../../../outputs/Capilar-66/Laboratorio.html
```

`evaluar66.py congelar` verifica la igualdad exacta con la regla existente. Una plataforma o un códec distinto puede producir pequeñas diferencias numéricas. Para comparar con los pesos congelados se puede omitir ese paso sin modificar la política. Los tests del visor requieren Chrome y `playwright-core`. Admiten como segundo argumento opcional un HTML local con el aviso de oclusión.

Para repetir el entrenamiento en un experimento independiente se necesitan `entrenar66.py`, `red66.py` y `build/r66/banco66.npz` juntos en el contenedor CUDA, PyTorch 2.15.0 con CUDA 13.2, NumPy 2.5.5 y google-cloud-storage 3.18.2. El punto de entrada es `python entrenar66.py`. Cada tarea recibe un `CLOUD_RUN_TASK_INDEX` distinto entre 0 y 2 y usa `PILOTO_PROYECTO` y `PILOTO_SALIDA` para escribir en un destino nuevo. La verificación de los archivos de salida se implementa en `paquete66.py`. Una ejecución nueva requiere su propio directorio de trabajo y una comparación separada. Los comandos locales de arriba no aprovisionan recursos ni generan cargos de entrenamiento.
