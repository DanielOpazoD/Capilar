# Capilar 65 · Simulador híbrido del pulpejo

17 de diciembre de 2026 · Investigación técnica en video. Sin validación clínica.

**El nuevo simulador hace más visible el primer pliegue y reproduce una dificultad de la presión real.** A veces la línea que domina la imagen es la interfaz con el operador. Al modificar solo esa sombra, el lector puede cambiar de opinión sobre el final del relleno. Mantuvimos el lector de Capilar 63, los umbrales y las aplicaciones de Mac y iPhone sin cambios.

## Usarlo en el Mac

- Abrir `Laboratorio.html` en la carpeta de entrega. Funciona sin conexión y contiene los videos de ejemplo. En «Presión» se ve la oclusión. En «Retirada» comienza el reloj. El círculo identifica únicamente el objetivo inicial que conoce el simulador. Los tiempos bajo los videos corresponden al análisis de la película completa.
- En «Contacto», elegir «Falso positivo». Se puede comparar el mismo pulpejo con tres sombras durante la presión y después de la retirada. Los otros dos ejemplos corresponden a las primeras manos con contorno medible con guante y sin él.
- Hacer doble clic en `Simular-65.command`. El asistente de Terminal pregunta por la trayectoria, los segundos cuando procede, el guante, el reflejo y la sombra. El Mac usa los pesos ya entrenados y guarda `Caso.mp4`, `Referencia.json` y `Curva.csv` en una carpeta nueva bajo `Casos`. El lanzador depende del proyecto y del entorno Python de este Mac. Para cambiarlo de lugar debe conservarse el vínculo con la carpeta de investigación. El HTML es autónomo.
- El CSV de cada caso expresa el déficit de color simulado desde la retirada. En trayectorias con blanqueamiento, la recuperación se calcula como 100 × (1 − déficit). Un control nulo mantiene el déficit en cero durante toda la escena y no tiene T90. El archivo de referencia contiene la verdad programada, independiente del resultado del lector.

## Cómo se construyó

1. **Forma.** Reutilizamos la selección de [11K Hands](https://sites.google.com/view/11khands/home) de la ronda 64. De 1.793 candidatos del subconjunto de entrenamiento se usó una foto por persona tras filtrar pose y contorno. Treinta personas aportaron los cuantiles de calibración y otras 40 se reservaron para comparar. Se excluyeron las particiones de validación y prueba de 2.1.5. Las 40 personas ya se habían observado en la ronda 64, de modo que la comparación es exploratoria.
2. **Piel.** Se midieron proporciones de la punta, posición y anchura del pliegue y 15 características de intensidad y gradientes del canal verde a dos alturas. Tres redes de 3.417 parámetros cada una transforman 12 entradas aleatorias en nueve parámetros del material. Se ajustaron por cuantiles sobre imágenes generadas. Se proyectan surcos simples y dobles, grano, estrías y relieve sobre una superficie 3D simplificada. Las proporciones se muestrean por separado, lo que deja sin modelar sus correlaciones entre personas. La simulación conserva una forma paramétrica de dedo y un operador simplificado.
3. **Deformación.** Una componente rápida hunde y expande el tejido. Otra permite el deslizamiento tangencial. Atenuamos la deformación hacia el borde. La deformación se integra antes de superponer el operador, desenfocar, aplicar la exposición y comprimir. Los tiempos de relajación sorteados de 0,065 a 0,30 s y de 0,38 a 1,52 s son hipótesis de estrés independientes del T90. El contorno fijo en la periferia, la geometría del contacto y la sombra aproximan la escena. Falta validarlos con maniobras humanas.
4. **Perfusión programada.** Se conserva el peso de cada una de 13 zonas del pulpejo y su retraso local al cambiar la apariencia. El T90 empieza con el primer movimiento de retirada y termina al recuperar el 90 % de la señal media programada de la huella comprimida. El análisis se limita a los primeros 10 s desde esa retirada. Las imágenes previas explican que el archivo dure más. El pliegue ofrece orientación espacial. El color se mide en el pulpejo.
5. **Evaluación.** La anatomía se compara con las fotos. La dinámica se examina con desplazamientos conocidos, casos con el doble de duración, controles sin relleno, una comprobación local exploratoria y un ensayo independiente de sombras. Los pesos del lector permanecen congelados durante todos los análisis.

## Qué se parece a las fotos

D es el ancho local del dedo. Se excluyeron seis de 80 manos de las comparaciones de contorno por carecer de una referencia estable común a las cuatro versiones. Las 80 cuentan en el análisis temporal. Para la posición del primer pliegue se usaron marcas visuales exploratorias de la ronda 64. En tres de las 40 fotos no había referencia clara. En las simulaciones se usó la proyección geométrica.

| Evaluación a 18 píxeles por D | Fotos | Referencia 64 | Solo contorno | Piel 65 en reposo |
|---|---:|---:|---:|---:|
| Pliegue localizado dentro de ±0,12 D | 30/37 | 29/74 | 32/74 | 61/74 |
| Contraste máximo mediano | 3,74 % | 1,43 % | 1,35 % | 3,07 % |
| Distancia entre distribuciones de forma de la punta | 0 | 0,065 D | 0,021 D | 0,021 D |
| Distancia entre distribuciones de posición del pliegue | 0 | 0,040 D | 0,069 D | 0,068 D |

El pliegue es más fácil de localizar y la forma de la punta se acerca a la observada. **Su posición longitudinal sigue siendo un defecto y empeoró.** Las distancias de Wasserstein miden la separación de distribuciones enteras. El criterio de 0,12 D y el umbral de contraste de 1,8 % son convenciones de ingeniería.

Dos clasificadores intentan averiguar si un recorte de la punta procede de una foto o de una simulación. Cada uno examina 40 personas y 40 manos simuladas en cinco particiones, separadas por identidad. El primero usa gradientes y regresión logística. El segundo emplea orientación, patrones locales y árboles aleatorios. Una menor cantidad de aciertos indica menos diferencias detectables por ese clasificador. Por azar se esperan 40/80.

| Imágenes comparadas | Gradientes 64 → 65 | Orientación 64 → 65 |
|---|---:|---:|
| Antes de codificar la simulación | 68 → 65 | 75 → 70 |
| Con el mismo canal H.264 | 68 → 61 | 72 → 66 |
| Foto frente a fotograma del MP4 nativo | 69 → 65 | 75 → 73 |

Solo por recodificar las mismas fotos, los clasificadores distinguieron 65 y 67 de 80. Cámara, muestreo y compresión importan. Con canal común, los intervalos exploratorios del 95 % del cambio en aciertos fueron de −18,75 a +1,25 y de −15 a 0 puntos porcentuales. Se remuestrearon predicciones fijas. La tabla no mide el porcentaje de realismo ni demuestra una dinámica de piel humana.

## Rendimiento del mismo lector

Se generaron 1.600 MP4 de 80 manos nuevas, 39 con guante y 41 sin guante. La mitad con giro y reflejo intensos. Cada mano tiene cuatro apariencias y cinco trayectorias. Incluimos un cruce rápido entre 1,35 y 3,75 s, otro con todos sus tiempos de perfusión duplicados, uno lento de 6 a 9,2 s, un control detenido al 89,5 % y un control sin blanqueamiento. Se alternaron 27 leyes simples, 26 bifásicas y 27 con pausa por mano. Los videos tienen anchos de 108, 144 o 180 píxeles a 20, 24 o 30 fotogramas por segundo. Son pruebas de dificultad deliberada, sin ponderación poblacional.

La cifra es válida cuando el cruce ya ocurrió al emitirla. El acierto exige además un error absoluto menor de 0,5 s. La cobertura cuenta todos los cruces programados. El error medio solo usa las cifras válidas. Los controles carecen de cruce, de modo que cualquier cifra es un falso positivo. En ninguna condición principal hubo anticipaciones en los casos con cruce.

| Apariencia | Cifras válidas | Aciertos en todos los cruces | Aciertos entre cifras | Error absoluto medio | Falsos positivos |
|---|---:|---:|---:|---:|---:|
| 64 con textura | 49/240 · 20,4 % | 33/240 · 13,8 % | 67,3 % | 0,414 s | 5/160 |
| 65 solo contorno | 48/240 · 20,0 % | 31/240 · 12,9 % | 64,6 % | 0,398 s | 0/160 |
| 65 con piel | 46/240 · 19,2 % | 28/240 · 11,7 % | 60,9 % | 0,514 s | 5/160 |
| 65 con piel y deformación | 47/240 · 19,6 % | 28/240 · 11,7 % | 59,6 % | 0,466 s | 3/160 |

El cambio de aciertos entre la versión completa y la referencia fue de −2,08 puntos porcentuales, con intervalo exploratorio del 95 % de −7,08 a +2,92 en 10.000 remuestreos de manos completas. Cambió el aspecto de los videos. No se demostró una mejora del lector.

- La versión completa acertó 16/80 rápidos, 10/80 de tiempo duplicado y 2/80 lentos. Con giro y reflejos intensos acertó 2/120, frente a 26/120 en la condición habitual simulada. Solo 15 manos obtuvieron cifras válidas tanto en el video rápido como en el de tiempo duplicado. En 8 de esas 15, la segunda cifra quedó a menos de medio segundo del doble de la primera.
- En los 35 cruces con cifras válidas al comparar piel estática y deformable, la diferencia absoluta mediana fue de 0,152 s. En tres, la diferencia alcanzó al menos 0,5 s. La máxima fue de 1,094 s. El error medio de seguimiento local pasó de 0,756 a 0,794 píxeles en coordenadas de 90 × 160 entre los 289 videos emparejados que admitían comparación espacial.
- Todos los falsos positivos ocurrieron en controles detenidos al 89,5 %. Con piel y deformación hubo 3/80 en ese grupo y 0/80 en controles nulos. Los tres corresponden a manos distintas de las cinco que fallaron en 64. Escoger la variante de contorno solo porque dio cero errores descartaría dificultades que el simulador debe conservar.
- Los 1.600 archivos tienen huellas distintas. En las 400 comparaciones la curva de déficit coincidió entre las cuatro apariencias. Los primeros fotogramas coincidieron entre trayectorias en los 320 grupos antes y después de codificar. Esto descarta una pista concreta al inicio, sin excluir otras pistas espurias.

### Corrección geométrica posterior

La composición directa e inversa de la deformación local dejaba un error máximo superior a 0,12 píxeles en cinco de las 80 manos. Agregamos un refinamiento iterativo que conserva el mejor punto y solo actúa sobre los píxeles que superan la tolerancia. El máximo pasó de 1,4146 a 0,11983 píxeles. Ocho de las 168 intervenciones en los mapas temporales ocurrieron después de que saliera el operador. Esta medida comprueba coherencia numérica, sin establecer exactitud biomecánica.

Se volvieron a generar los 100 videos de esas cinco manos, incluidos 25 con deformación. Diez archivos cambiaron y cinco cifras variaron hasta 0,2003 s, sin cambiar abstenciones, aciertos, anticipaciones ni falsos positivos. La tabla original se conserva. El generador local y la prueba adicional usan la corrección.

## La sombra que se parece a un pliegue

En la versión completa de las 74 manos con contorno estable, la línea dominante bajo presión se desplazó hacia la punta más de 0,12 D en 35 manos. El contraste mediano por mano llegó hasta 15,67 %. La inspección local de una sola grabación breve motivó una prueba adicional con sombras más marcadas. Los fotogramas humanos y sus medidas individuales se conservan en el Mac.

Se aplicó una atenuación adicional de luz cerca del borde del operador superpuesto al dedo objetivo. Su intensidad cae con la distancia al borde y al retirar el operador. Este parámetro representa una hipótesis óptica. Se usaron 28 manos nuevas, 14 con guante y 14 sin guante. Cada una aporta cinco trayectorias y tres condiciones de sombra, en total 420 MP4. En 26 manos se pudo medir la posición de la línea con contorno común. Se usaron tres instantes en presión y cuatro una vez descubierto el pulpejo en el video rápido de cada condición, a 90 × 160 y con 18 píxeles por D. La posición se compara con una marca de reposo fija. Un cambio de pose también puede desplazarla.

| Sombra adicional | Contraste mediano en presión | Línea hacia la punta en la mayoría de muestras | Cifras | Aciertos | Falsos positivos |
|---|---:|---:|---:|---:|---:|
| Ninguna, solo sombra amplia | 6,2 % | 15/26 | 23/84 | 12/84 | 2/56 |
| De contacto, 0,65 | 22,6 % | 23/26 | 21/84 | 10/84 | 3/56 |
| Profunda, 0,92 | 41,6 % | 23/26 | 18/84 | 12/84 | 2/56 |

**En la mano 2101092, sin guante y con recuperación detenida, el lector dio 2,88 s con sombra intermedia y se abstuvo en las otras dos.** El inicio detectado fue 5,20 s de video en los tres casos. La cifra errónea procedía de una decisión heredada del lector de 60. El resultado aísla el efecto de intervenir sobre la sombra a través de toda la cámara y del lector. Queda por separar el papel de la exposición automática, la compresión, la zona de color elegida y la referencia final. En esta prueba adicional tampoco hubo cifras en controles sin blanqueamiento.

La prioridad siguiente es comprobar en videos reales cortos si el borde del operador sustituye a la referencia de tejido, seguir varias zonas visibles tras la retirada y mantener la abstención cuando sigue habiendo dos finales plausibles. Se necesitan más personas, cámaras, tonos de piel y una referencia temporal independiente. Un primer paso controlable es grabar con distintas cámaras una misma secuencia óptica de tiempo conocido para medir qué añade cada dispositivo. Ese ensayo dejaría pendiente la biomecánica de personas reales.

## Cómputo, datos y reproducción

Fable 5.2 con esfuerzo máximo sugirió el control del códec, el primer fotograma y el doble de tiempo. Gemini 4 Neon con XHigh propuso separar mecánica y perfusión y conservar el movimiento en los controles sin cambio de absorción. El plan de trabajo y la ampliación constan en `plan65.md`.

Se ejecutaron tres tareas CUDA en Google Cloud Run con una NVIDIA RTX PRO 6000 Blackwell por tarea. Cada réplica realizó 2.850 pasos con lotes de 96, para 820.800 ejemplos sintéticos de ajuste entre las tres y 360 mapas de material con sus desplazamientos. La nube recibió código y cuantiles agregados de 30 personas. Los MP4, la evaluación del lector y el procesamiento de material real se hicieron en el Mac. Se comprobaron las huellas SHA-256 de las tres entregas y se retiraron los recursos temporales. La estimación de cómputo es US$0,75 a tarifas de [Cloud Run](https://cloud.google.com/run/pricing) y [Cloud Build](https://cloud.google.com/build/pricing). Se usaron 265,90 s de tiempo de cliente por tres tareas y 397,31 s de compilación. Faltan almacenamiento, tráfico, impuestos y el detalle de créditos aplicados. La facturación final puede diferir.

Para generar un caso a partir de los pesos guardados en el proyecto, ejecutar desde `Research/Hibrido65` en el entorno de investigación local con PyTorch, OpenCV y ffmpeg con libx264.

```bash
bash Simular-65.command --seed 7212 --ley pausa --t90 6.4 --guante --brillo --sombra contacto --ancho 270
bash Simular-65.command --seed 43 --ley detenido --estable --ancho 360
```

El banco completo depende también de los datos locales de entrenamiento anatómico y de los modelos anteriores, incluidos los pesos de 63. La carpeta privada `build/r65/gpu` conserva los tres atlas CUDA y las fichas verificadas. Para una nueva ejecución CUDA, `generar65.py` requiere `fisica_gpu.py` y `estadisticas.json`, un contenedor con PyTorch CUDA y google-cloud-storage, los índices de tarea 0, 1 y 2 en `CLOUD_RUN_TASK_INDEX` y un destino nuevo configurado mediante `PILOTO_PROYECTO` y `PILOTO_SALIDA`. La reproducción local con los atlas existentes no contacta a Google.

```bash
P="${P:-$PWD/../../../work/env/bin/python}"
. ./entorno.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
"$P" -B pruebas65.py
# Rehacer los bancos locales con los insumos de las rondas anteriores y de CUDA.
"$P" -B datos65.py
"$P" -B paquete65.py
NCPU=14 "$P" -Bu banco65.py prueba65
"$P" -B realismo65.py prueba65
"$P" -B leer65.py prueba65
"$P" -B control65.py
NCPU=5 "$P" -Bu banco65.py correccion65
"$P" -B leer65.py correccion65
"$P" -B inversion65.py
"$P" -B dinamica65.py
NCPU=14 "$P" -Bu sombra65.py
"$P" -B evaluar_sombra65.py
"$P" -B estudio65.py
"$P" -B pruebas65.py
NODE_PATH="$PWD/../../build/r46/check/node_modules" node verificar65.cjs "$PWD/../../../outputs/Capilar-65/Laboratorio.html"
```

El piloto previo de cuatro manos en CPU se puede reproducir con `piloto65.py` seguido de `banco65.py piloto65`. El parámetro opcional de `dinamica65.py` acepta únicamente la toma local ya anotada en 64. No se deben aplicar sus coordenadas a otros videos.

Los archivos `Resultados.json` y `Lecturas.csv` contienen la evaluación principal. `Contacto.json`, `Sombras.json` y `Lecturas-sombra.csv` detallan las pruebas complementarias. `Inversion.json` conserva la repetición técnica y `Nube.json` registra la ejecución CUDA. Una propuesta interna en el CSV no equivale a una cifra comunicada.
