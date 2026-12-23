# Entrenamiento y calibración

Las cuatro familias tienen la misma arquitectura temporal y cuatro inicializaciones comunes. Las redes de referencia reciben 36 variables por instante, con las 20 nuevas entradas anuladas. Las redes con iluminación local reciben 56. El segundo eje de comparación es el refuerzo de errores de la versión anterior. Las entradas de la película se normalizan con estadísticas de entrenamiento y se limitan a cinco desviaciones típicas.

El modelo usa cinco bloques de convolución temporal con dilataciones 1, 2, 4, 8 y 1, activación con compuerta y conexiones residuales. Dos cabezas de atención temporal resumen la secuencia junto a la media general y la media final. Una salida estima el déficit de color en 38 instantes. Otra separa ausencia de señal, recuperación detenida y recuperación con cruce del 90 %. Una tercera predice la distribución condicional del tiempo si hubo cruce, en pasos de 0,25 s de 0,50 a 9,75 s.

La pérdida combina clasificación, nivel y avance del color, distribución del tiempo, error de probabilidad acumulada y lado de los 8 s. El tiempo se supervisa solo para recuperaciones que cruzan. La variante especializada pondera cada error de 376 en el entrenamiento. Se multiplica el peso por 1,9 para un error de tiempo de al menos 0,5 s, 2,8 para error de categoría o 3,7 para una falsa alarma. Se aplica la categoría más grave. Los pesos no cambian la función de validación. La columna de dificultad nunca forma parte de las entradas de predicción.

## Separación

- 4.604 intentos anteriores con perfil de referencia, 4.574 utilizables en 582 manos de entrenamiento. De ellos, 48 tuvieron falsas alarmas de 376, 59 error de categoría y 133 de tiempo. Otros 660 casos históricos sin curva se conservan para regresión.
- En los 840 intentos de 376 se dividieron las manos por paridad de semilla. Se usaron 414 intentos válidos de 70 manos impares para elegir época de cada red. En otras 70 manos pares se conservaron 416 para elegir una temperatura global de clases y otra del tiempo. Estas cifras de desarrollo excluyen duplicados por huella y perfiles sin seguimiento. Las tasas del estudio nuevo incluyen todos los intentos.
- La probabilidad de cruce corresponde a la distribución del simulador. Se promedian probabilidades por inicialización. Se selecciona la temperatura de clases por pérdida logarítmica y la del tiempo por el error cuadrático acumulado de su distribución. Los cuantiles del tiempo se calculan sobre la distribución condicional interpolada. No son garantías de cobertura individual.

## Ejecución

Las matrices contienen exclusivamente valores simulados. La carga temporal se limitó a entrenar378.py, train378.py y banco378.npz. Estos tres archivos se leen desde /estudio/programa en un montaje de solo lectura. Dos trabajos Cloud Run en us-east4 y us-central1 utilizan GRUPO 0 y 1 respectivamente, con dos tareas cada uno. Cada tarea asigna una L4, cuatro CPU, 16 GiB, un máximo de 900 segundos y cero reintentos. Se emplea la imagen pública de PyTorch que identifica Nube.json. El trabajador usa PILOTO_PROYECTO y PILOTO_SALIDA para escribir exclusivamente objetos nuevos bajo resultado/ en el bucket temporal. El programa verifica la huella de entrada y devuelve matrices sin objetos Python serializados. El conjunto de pesos se verifica mediante verificar379.py.

Una nueva ejecución local puede llamar train378.train con un índice de 0 a 15, el diccionario que devuelve entrenar378.prepare, un dispositivo, pasos, lote y segundos. El programa de la nube emplea 1.700 pasos, lote 128 y un máximo interno de 170 segundos por modelo. La reproducción de las tablas usa los pesos guardados. Las diferencias de plataforma y de biblioteca pueden alterar el reentrenamiento.

La estimación orientativa usa 0,0002907 USD por segundo y tarea a [tarifas de Cloud Run](https://cloud.google.com/run/pricing). Excluye almacenamiento, transferencia, impuestos y créditos. La estimación acumulada de otras series no sustituye el extracto de facturación.
