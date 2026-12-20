# Entrenamientos privados de Capilar 109–111

La réplica reproduce el entrenamiento de un ciclo. Las pruebas clínicas y la elección de un modelo quedan fuera de este procedimiento. El banco sintético se genera localmente. Contiene 6968 perfiles de entrenamiento y 480 de verificación. Cada perfil incluye 38 ventanas de 244 características y un vector de 1526 etiquetas. Mantener separados los datos de evaluación y los de entrenamiento.

## Comprobar sin conexión

Desde esta carpeta, usar Python 3.11 o posterior y NumPy. Reemplazar 109 por el ciclo elegido. La verificación usa las huellas SHA-256 de los tres archivos de entrada en `huellas.json`. También se descartan coincidencias exactas de las observaciones entre entrenamiento y verificación. Esto no excluye parecidos parciales ni demuestra independencia entre manos. Si se reconstruye el banco se requiere el mismo archivo binario, incluidos el orden de serialización y la compresión.

```sh
K=109
BASE="../../../build/ciclos108/$K"
python3 -B repetir.py "$K" --banco "$BASE/banco$K.npz"
python3 -B repetir.py "$K" --banco "$BASE/banco$K.npz" --verificar "$BASE/gpu"
```

La segunda orden comprueba doce pares de pesos y fichas, los índices asignados a las seis tareas, el origen declarado de cada red y sus pesos finitos. Las huellas sirven para detectar cambios accidentales en archivos de origen conocido. Diferencias de controladores, kernels o tiempos de cómputo pueden afectar al resultado.

## Ejecutar una réplica de pago

Usar un proyecto propio de Google Cloud con facturación y permisos para Cloud Run Jobs, Cloud Storage, Artifact Registry y una identidad de ejecución temporal sin claves. Revisar previamente cuotas para tres L4 en us-east4 y tres en us-central1. Comprobar las [tarifas de Cloud Run](https://cloud.google.com/run/pricing) y la [compilación](https://cloud.google.com/build/pricing) antes de empezar. La réplica no establece límites monetarios en Google Cloud.

1. Construir una imagen privada Linux AMD64 en un repositorio de Artifact Registry en us-central1. Usar como único archivo del contexto el Dockerfile adjunto. Usar el digest SHA-256 de la imagen publicada. Una misma imagen puede servir para los tres ciclos. El Dockerfile fija las versiones de las tres dependencias directas. Conservar el digest para distinguir recompilaciones.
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

## Auditar las tres rondas sin GPU ni credenciales

Ejecutar `python3 -B auditar.py` dentro de esta carpeta. El programa contrasta el código, el manifiesto de los bancos y los pesos con las fichas de cada red. Verifica el número de pasos y de ejemplos procesados, estima el solapamiento de las tareas a partir de sus intervalos de entrenamiento y recalcula los costes registrados. Comprueba la coherencia local de los informes de cierre. No consulta la infraestructura o la facturación.

Los tres ciclos recibieron el mismo banco sintético por copia privada dentro de Cloud Storage. Se compararon los archivos locales con los registros de carga antes de iniciar cada entrenamiento. Cada ciclo usó una identidad de ejecución de la serie, sin claves, con permiso de lectura y permiso de creación restringido al prefijo de resultados de los buckets de la serie. El entrenamiento se realizó en dos grupos regionales. Cada tarea entrenó dos redes de forma sucesiva.

Se aplicó la [tarifa de referencia de Cloud Run](https://cloud.google.com/run/pricing) de USD 0,0002907 por segundo de tarea, con una L4 sin redundancia zonal, 4 vCPU y 16 GiB. Se sumó una sola [compilación](https://cloud.google.com/build/pricing) a USD 0,006 por minuto. La estimación `usdByRun` multiplica la duración de la ejecución de cada grupo por tres tareas. La alternativa `usdWithWait` usa el tiempo transcurrido desde la solicitud del cliente hasta el retorno. Ambas incluyen posibles esperas no facturadas. No se suman entre sí. Son estimaciones del cómputo, sujetas a diferencias por región, tiempos facturados, almacenamiento, red, impuestos, descuentos y créditos.

## Cómputo observado

| Ciclo | Redes | Pasos | Máximo simultáneo de tareas | Segundos con ese máximo | USD por duración | USD con espera |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 109 | 12 | 36 000 | 6 | 64,93 | 0,3423 | 0,5031 |
| 110 | 12 | 36 000 | 6 | 59,89 | 0,3466 | 0,3696 |
| 111 | 12 | 36 000 | 6 | 74,70 | 0,3510 | 0,3840 |

El total estimado fue USD 1,0399 por duración o USD 1,2567 con espera. El ciclo 109 incluye la compilación compartida. El cálculo del máximo simultáneo usa los intervalos entre el inicio de la primera red y el fin de la segunda en cada tarea. Incluye pausas entre redes. El recuento de 10 368 000 presentaciones incluye el muestreo repetido de los mismos perfiles sintéticos. La auditoría también comprueba el acumulado histórico cuando tiene disponible el informe de la serie anterior en `Research/Ciclos102/Nube.json`.
