# Capilar 174 · Entrenamiento de las distribuciones temporales

Se ajustan ocho redes en cuatro tareas privadas de Google Cloud Run Jobs. Se asignan dos tareas a us-east4 y dos a us-central1. Cada una utiliza una NVIDIA L4, cuatro CPU y 16 GiB de memoria, con 900 segundos de límite y sin reintentos. Los índices se asignan en pares 0 y 4, 1 y 5, 2 y 6, 3 y 7. Cada par se procesa en serie. La distribución de modelos entre regiones no permite atribuir causalmente a la región diferencias de rendimiento.

El [entrenador](entrenar174.py) utiliza el [modelo de la ronda](../train174.py). Se limita cada inicialización a 2.700 pasos de lote 96 y se consulta un reloj blando de 145 segundos cada 20 pasos. Se conserva la menor pérdida en los perfiles de verificación. Esa pérdida se utilizó para escoger pesos y por tanto se reserva el examen de manos nuevas para evaluar el rendimiento.

## Datos y réplica

La entrada es el banco histórico de 170. Sus [huellas](matrices.json) fijan las 6.968 secuencias de entrenamiento y las 480 de verificación junto con el conjunto auxiliar de 564 pares RGB y comprimidos derivados de 188 perfiles sintéticos. El banco se verifica antes de la carga. Las fuentes y los pesos se vinculan mediante huellas en las [fichas](Entrenamiento.json). El contenedor usa un montaje de lectura en /estudio, con los archivos entrenar174.py, train174.py y banco170.npz bajo /estudio/programa. Cada tarea recibe GRUPO (0 o 1) y CLOUD_RUN_TASK_INDEX (0 o 1), PILOTO_PROYECTO y PILOTO_SALIDA. La cuenta de ejecución puede leer el banco privado y crear objetos únicamente bajo resultado/. Los modelos se guardan en matrices NumPy sin pickle.

En una copia de Investigación con el programa y las matrices se pueden verificar los resultados desde este directorio. El primer comando usa exclusivamente la biblioteca estándar. Los demás requieren PyTorch y NumPy. El último necesita el banco histórico local, que no se incluye en el repositorio.

```sh
python3.12 -B auditar.py
python3.12 -B comprobar.py
python3.12 -B comprobar.py --banco ../../../build/ciclos168/170/banco170.npz
```

[CPU.json](CPU.json) recoge la reproducción de la pérdida y un contraste con una cola distinta por perfil. La prueba conserva un prefijo de 1 a 37 ventanas y reemplaza todas las ventanas posteriores por las de otra secuencia. Se comprueba que las tres salidas de la red en el prefijo se mantienen dentro de las tolerancias numéricas y que la distribución final responde a los cambios. El contraste usa 480 perfiles en precisión simple y 74 de ellos también en doble. Esta prueba solo evalúa la red sobre descriptores ya calculados. No demuestra causalidad en el seguimiento anatómico ni calibración de las probabilidades.

## Recursos

El [registro de ejecución](Nube.json) informa por separado el tiempo desde el inicio del trabajo en el servidor y la espera completa del cliente. Para mantener la comparación con el ciclo 170, se aplican las tarifas de referencia de [Cloud Run](https://cloud.google.com/run/pricing) de 0,0001867 USD por segundo de L4 sin redundancia zonal, 0,000018 por CPU y 0,000002 por GiB de memoria. Para [Cloud Build](https://cloud.google.com/build/pricing) se calculan 0,006 USD por minuto. El cálculo incluye el arranque y la espera del cliente como margen en usdWithWait. No concilia diferencias regionales, red, almacenamiento transitorio, operaciones, descuentos, créditos o impuestos con la factura. El plan de 1,16652 USD corresponde a 900 segundos por tarea y 1.200 de compilación con esas tarifas. La reserva para esta ronda fue de 6 USD dentro del presupuesto acumulado de 100 USD.

La auditoría local comprueba las huellas, los resultados, las duraciones y la coherencia del acta de cierre. La constatación de recursos eliminados y permisos restaurados corresponde al cierre en Google Cloud. Las credenciales y los identificadores privados del proyecto se excluyen del informe.

## Observaciones de la ejecución

Las cuatro tareas completaron sus dos redes de 132.780 parámetros, con 21.600 pasos y 2.073.600 presentaciones de los lotes principales. El máximo solapamiento de los intervalos desde el primer ajuste hasta el segundo de cada tarea fue de tres tareas durante unos 1,42 s. Este dato refleja los inicios escalonados y no mide la ocupación de cada GPU.

Las pérdidas de los ocho estados conservados se reprodujeron en CPU con una diferencia absoluta máxima de 0,0000382. Se mantuvo la salida del prefijo en los 3.840 contrastes de precisión simple y en los 592 de doble. En todos cambió la salida final al cambiar la cola. Las dos precisiones y las ocho redes reutilizan los mismos perfiles.

El cálculo por tiempo de ejecución de los trabajos más la compilación da 0,1860 USD. Al incluir toda la espera del cliente sube a 0,3294 USD y el acumulado estimado desde el ciclo 77 alcanza 22,5572 USD.
