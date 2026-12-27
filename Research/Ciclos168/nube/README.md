# Entrenamiento privado de Capilar 170

La réplica reproduce el entrenamiento de un ciclo. Las pruebas clínicas y la elección de un modelo quedan fuera de este procedimiento. El banco sintético se genera localmente. Contiene 6968 perfiles de entrenamiento y 480 de verificación. Cada perfil incluye 38 ventanas de 244 características y un vector de 1526 etiquetas. Mantener separados los datos de evaluación y los de entrenamiento.

El banco es idéntico, salvo su nombre, al usado en el ciclo 164. Las cuatro matrices de perfiles y etiquetas conservan los valores binarios del ciclo 152. El archivo contiene además dos matrices de entrenamiento sintéticas, `directo` y `comprimido`, con 564 × 38 × 66 valores cada una en formato float32. Se compararon las cuatro matrices originales con las del ciclo 152 antes de la carga. El archivo `matrices.json` recoge las huellas SHA-256 de las seis matrices en orden C sin cabeceras y las de ambos archivos NPZ. La réplica local comprueba las seis huellas. El archivo ampliado tiene una huella propia.

Los 564 pares proceden de 188 perfiles válidos del conjunto sintético del ciclo 150. Cada perfil se compara en tres variantes (estrés, CRF 18 y HEVC 10) con la referencia RGB de ese perfil. Hay 542 entradas alteradas distintas. En 22 de los perfiles coinciden exactamente las dos primeras variantes y comparten referencia. La réplica comprueba esta estructura, la ausencia de referencias contradictorias y la ausencia de coincidencias exactas de los pares con los últimos 66 canales de los perfiles de entrenamiento y verificación. Estas comprobaciones no excluyen similitudes parciales. En esta ronda los perfiles de procedencia del ciclo 150 cuentan como entrenamiento.

Se entrenan doce redes, tres por familia, con lotes de 96 perfiles y un máximo de 4.500 pasos. La primera validación ocurre después del primer paso y luego se repite cada cien pasos. Hay un control adicional de tiempo cada veinte pasos para finalizar en torno a los 220 segundos por red. Cada tarea entrena dos redes. El arranque y la preparación de datos se contabilizan aparte del tiempo de cada red. Si todas completan los pasos previstos se alcanzan 54.000 pasos y 5.184.000 presentaciones de los lotes principales, con repeticiones. Todas las familias aprenden una confirmación hacia adelante y una reconstrucción retrospectiva de la curva, el intervalo de cruce y la evolución residual. En las familias 1 y 3, antes de aplicar otras intervenciones, se añaden a las entradas principales residuos de compresión de los pares del ciclo 150 con intensidad de 0 a 0,55 y desplazamiento cíclico. Estas dos familias realizan además una tarea de reconstrucción en cada paso con 32 entradas alteradas y 8 directas. Para un entrenamiento completo esto añade 864.000 presentaciones alteradas y 216.000 directas. Se cuentan aparte del campo `presentations` del informe. Los pesos seleccionados corresponden al primer mínimo de pérdida de verificación registrado.

## Comprobar sin conexión

Desde esta carpeta, usar Python 3.11 o posterior y NumPy. La verificación usa las huellas SHA-256 de los tres archivos de entrada en `huellas.json`. También se descartan coincidencias exactas de las observaciones entre entrenamiento y verificación. Esto no excluye parecidos parciales ni demuestra independencia entre manos. Si se reconstruye el banco se requiere el mismo archivo binario, incluidos el orden de serialización y la compresión.

```sh
K=170
BASE="../../../build/ciclos168/$K"
python3 -B repetir.py "$K" --banco "$BASE/banco$K.npz"
python3 -B repetir.py "$K" --banco "$BASE/banco$K.npz" --verificar "$BASE/gpu"
```

La segunda orden comprueba doce pares de pesos y fichas, los índices asignados a las seis tareas, el origen declarado de cada red y sus pesos finitos. Las huellas sirven para detectar cambios accidentales en archivos de origen conocido. Diferencias de controladores, kernels o tiempos de cómputo pueden afectar al resultado.

## Ejecutar una réplica de pago

Usar un proyecto propio de Google Cloud con facturación y permisos para Cloud Run Jobs, Cloud Storage, Artifact Registry y una identidad de ejecución temporal sin claves. Revisar previamente cuotas para tres L4 en us-east4 y tres en us-central1. Comprobar las [tarifas de Cloud Run](https://cloud.google.com/run/pricing) y la [compilación](https://cloud.google.com/build/pricing) antes de empezar. La réplica no establece límites monetarios en Google Cloud.

1. Construir una imagen privada Linux AMD64 en un repositorio de Artifact Registry en us-central1. Usar como único archivo del contexto el Dockerfile adjunto. Usar el digest SHA-256 de la imagen publicada. El Dockerfile fija las versiones de las tres dependencias directas. Conservar el digest para distinguir recompilaciones.
2. Crear un bucket vacío y exclusivo por ciclo en el mismo proyecto, con acceso uniforme y prevención de acceso público. Conceder a la identidad temporal `roles/storage.objectViewer` solo sobre ese bucket y `roles/storage.objectCreator` condicionado al prefijo de salida `projects/_/buckets/BUCKET/objects/resultado/`. La identidad que despliega necesita usar la identidad temporal, administrar los trabajos, listar buckets del proyecto y leer y escribir en el bucket del ciclo.
3. Autenticar la CLI gcloud con el perfil del proyecto. Definir localmente PROJECT, WORKER, IMAGE_DIGEST y BUCKET. WORKER es la cuenta de servicio de ejecución, IMAGE_DIGEST debe terminar en `@sha256:…` y BUCKET se indica sin `gs://`. Elegir una salida nueva.

```sh
python3 -B repetir.py "$K" --banco "$BASE/banco$K.npz" \
  --proyecto "$PROJECT" --cuenta "$WORKER" --imagen "$IMAGE_DIGEST" \
  --bucket "$BUCKET" --salida "$BASE/replica" --ejecutar
```

La opción `--ejecutar` envía solamente `redK.py`, `entrenarK.py` y `bancoK.npz` a `programa/`. El montaje en la tarea es de solo lectura. Los dos trabajos se solicitan en paralelo, cada uno con tres tareas, cero reintentos y un máximo de 900 segundos por tarea. Cada tarea usa una L4, 4 vCPU y 16 GiB. Con grupo g ∈ {0, 1} y tarea t ∈ {0, 1, 2} se entrenan los índices 3g + t y 3g + t + 6, en ese orden. Las seis solicitudes pueden arrancar en momentos distintos.

## Retirar los recursos

El programa intenta retirar cada trabajo en cuanto termina y descarga las doce fichas y sus pesos. Tras una interrupción, comprobar los nombres impresos en ambas regiones y cerrar los trabajos de esa réplica que sigan activos. Una vez verificadas las descargas, retirar los objetos de `programa/` y `resultado/`, el bucket temporal y sus permisos. Al finalizar la serie, retirar la imagen, el repositorio y las identidades creadas exclusivamente para el ensayo. Comparar los permisos y servicios con el inventario previo. Conservar localmente los informes de ejecución y los pesos. La estimación de cómputo excluye almacenamiento, tráfico, impuestos y descuentos.

## Auditar esta ronda sin GPU ni credenciales

Ejecutar `python3 -B auditar.py` dentro de esta carpeta. El programa contrasta el código, el manifiesto de los bancos y los pesos con las fichas de cada red. Comprueba los límites de compilación y de entrenamiento a partir de las duraciones registradas. Enumera las redes que no alcanzaron los 4.500 pasos y comprueba que su entrenamiento duró al menos 220 segundos con 0,1 segundos de margen de reloj. Detecta pesos duplicados, controles de validación omitidos y discrepancias entre las horas de inicio y los retrasos declarados para las tres tareas de cada región. Verifica el número de pasos y de ejemplos procesados, estima el solapamiento de las tareas a partir de sus intervalos de entrenamiento y recalcula los costes registrados. Comprueba la coherencia local de los informes de cierre. No consulta la infraestructura o la facturación.

## Reproducir la pérdida de verificación de la GPU en CPU

Cada red se reconstruye en CPU desde sus 119 tensores guardados, con 221.730 parámetros. El programa comprueba las huellas, tipos, tamaños y valores finitos. Calcula de nuevo la pérdida del estado elegido en los 480 perfiles de verificación con aumentos desactivados. Antes de evaluar los pesos se fijó un margen numérico de 0,0001 más 0,0001 por el valor absoluto de la pérdida de GPU. Este margen sólo compara cálculos de la misma función de pérdida. No mide segundos de error ni permite comparar pérdidas de funciones distintas entre ciclos.

Con PyTorch y NumPy, ejecutar desde esta carpeta después de definir `BASE` y `K` como arriba. Se puede añadir `--descarga "$BASE/gpu"` para comprobar la descarga inicial antes de instalar los pesos locales.

```sh
python3 -B verificar_cpu.py --banco "$BASE/banco$K.npz"
```

El archivo `VerificacionCPU.json` conserva los resultados de la ejecución local. La auditoría con Python estándar contrasta cada entrada con el paso, la pérdida y la huella registrados en la ficha original.

## Comprobar la dependencia de cuadros posteriores

Se ensayan los 37 cortes posibles entre las 38 ventanas del perfil. Cada uno de los 480 perfiles de verificación recibe un corte, en orden cíclico. Se conserva el prefijo y se reemplaza la cola por la de otra secuencia, desplazando las filas 137 posiciones de forma circular. Se comprueba que el reemplazo cambia datos en todos los casos. Se registra la máxima diferencia absoluta antes del corte en las salidas del primer recorrido, incluidas sus características internas, las confirmaciones y las proyecciones. Aparte se cuenta cuántas secuencias presentan un cambio mayor de 10⁻⁶ en el déficit retrospectivo anterior al corte.

Con la misma red se repite en doble precisión para distinguir una dependencia temporal de pequeñas diferencias numéricas del cálculo vectorizado en float32. Se seleccionan 74 perfiles por los índices 113 × i módulo 480, con i de 0 a 73. Así se prueba cada corte dos veces por red en doble precisión. El límite de auditoría para el primer recorrido es 10⁻⁹ en esa segunda prueba. Las comparaciones entre redes reutilizan perfiles. La comprobación se hace sobre descriptores ya extraídos. No determina si la extracción desde el video utiliza información posterior ni si la revisión retrospectiva mejora el T90.

## Cómo interpretar el paso elegido

Si las doce redes completan 4.500 pasos, la auditoría compara la pérdida mínima de verificación de cada red con el mínimo registrado hasta el paso 3.000. Informa la mediana y el rango de las reducciones porcentuales. Los dos valores pertenecen al mismo entrenamiento de 4.500 pasos. Un entrenamiento que programe OneCycleLR para 3.000 pasos sigue otra trayectoria. Esta comparación describe la selección interna de pesos y no mide el efecto causal de prolongar el entrenamiento ni la precisión del T90 en datos independientes.

## Cómo se estimó el coste

El entrenamiento usa seis tareas con una L4 cada una. Los límites de cómputo se calculan con 900 s por tarea, cero reintentos y una compilación de 1200 s como máximo. Se toman las [tarifas de referencia de Cloud Run](https://cloud.google.com/run/pricing) de 0,0001867 USD por segundo de L4 sin redundancia zonal, 0,000018 por vCPU y 0,000002 por GiB. Para 4 vCPU y 16 GiB por tarea, se obtienen 0,0002907 USD por segundo. Para [Cloud Build](https://cloud.google.com/build/pricing) se consideran 0,006 USD por minuto de compilación. El límite teórico sobre estos tiempos de cómputo suma 1,68978 USD. No incluye cobros por almacenamiento, arranque, transferencia, impuestos, descuentos ni créditos.

La primera estimación de ejecución usa la duración de cada grupo regional comunicada por Google Cloud para las tres tareas de ese grupo. La segunda usa el tiempo completo de espera del cliente para cada grupo y también suma la compilación. Ambas son aproximaciones. Esta ronda se planificó con un máximo de 5 USD dentro de un presupuesto acumulado de 100 USD. La simultaneidad se estima desde el inicio de la primera red hasta el final de la segunda en cada tarea, incluidas las pausas intermedias. Las presentaciones se cuentan con repeticiones de los perfiles sintéticos. El acumulado se contrasta contra el cierre de los ciclos 162–166 cuando está disponible el archivo contiguo `Research/Ciclos162/Nube.json`.
