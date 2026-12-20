# Cómo revisar la ronda 82

## Sin instalar el proyecto

Abrir Panel.html junto a las doce películas de ejemplo. El panel funciona sin conexión. Comparacion.csv recoge todas las películas del examen principal y Desafio.csv las del ensayo de iluminación simétrica. Para verificar huellas, resultados, identidad de los falsos y repetir la auditoría estadística desde los registros usar Python 3.11 o posterior sin optimizaciones.

```sh
python3 -B verificacion82.py
python3 -B auditoria/pruebas.py
```

El ZIP contiene los materiales de esta ronda. Para ejecutar el lector desde el código fuente se necesitan también el repositorio Capilar y los pesos previos. El ZIP no incluye videos personales, credenciales, el banco masivo ni una aplicación instalable.

## Leer videos individuales

Desde Research/Invariancia82 en el repositorio, usar el entorno científico de Python 3.12 con NumPy, PyTorch, OpenCV, SciPy y scikit-learn del proyecto. En la máquina original el intérprete está en ../../build/r63/verificar/.venv/bin/python.

```sh
. ./entorno.sh
python -B lector82.py Caso1-1.mp4 Caso1-2.mp4
```

El lector hereda de 81 el encuadre vertical 9∶16, el reposo previo y el seguimiento del pulpejo. Para la ruta nueva se requiere disponer de la ventana de diez segundos tras el inicio de la retirada. La duración del T90 se informa en segundos. Los campos retirada y emisión son posiciones dentro del archivo. El valor nulo significa abstención. La fecha de emisión se calcula retrospectivamente. No mide la latencia real de procesamiento.

## Repetir el estudio en otra copia

1. Partir de una carpeta de generación vacía en build/r82. Conservar build/r81 y los bancos previos. Generar los MP4 con FFmpeg siguiendo las [instrucciones del simulador](simulador/README.md). Completar también el grupo de desafío. Para el resto de scripts volver al directorio de esta ronda y cargar entorno.sh. Para revisar fuentes y pruebas sin lanzar entrenamiento, ejecutar pruebas82.py y pruebas_lector82.py.
2. Ejecutar capturar82.py y anticipar82.py. Pueden trabajar en paralelo. El segundo lee el grupo testigo desde el final y luego el desafío. Archivos de igual nombre deben tener la misma huella del MP4. Si se cambian métodos de extracción deben regenerarse las cachés. El lector obtiene perfiles sin usar los datos de la pareja.
3. Ejecutar banco82.py después de extraer los perfiles de ajuste. El [entrenamiento de pago](nube/Repetir.md) es opcional. Con los pesos originales no repetirlo. Para importar una ejecución nueva, colocar resultados en build/r82/gpu y ejecutar inferir82.py. Un entrenamiento nuevo requiere un protocolo y un sello nuevos.
4. Ejecutar datos82.py --dev y politica82.py para reconstruir el ajuste. No modificar los resultados congelados de la copia de referencia. La auditoría e inferencia con sus pesos existentes no requieren ajustar otra vez. Para un experimento nuevo se deben documentar las decisiones antes de evaluar. sellar82.py crea el sello una sola vez. Los exámenes observados nunca vuelven a ser una prueba ciega.
5. Ejecutar datos82.py --test, evaluar82.py y desafio82_eval.py. Después ejecutar relectura82.py y panel82.py. La relectura comprueba todas las emisiones de ambos motores y una muestra de las abstenciones. La tolerancia computacional es de un fotograma a 30 fps. Para la comprobación de la interfaz se usa node comprobar.cjs con playwright-core y Google Chrome en macOS.
6. Conservar Nube.json, el registro de cierre del piloto original. Una ejecución independiente tiene su propio coste y registro. No se debe usar el registro original para acreditar otra ejecución.

## Ensayo posterior de reloj 82B

El [diseño de réplica](replica/Plan.md) se fijó después de observar los resultados de 82. Esta ronda usa otras 96 manos y mantiene invariables las admisiones. Su resultado se puede recalcular desde los registros entregados, con Python estándar, ejecutando `python3 -B replica/resumen.py`. Para regenerar los videos y las predicciones desde el repositorio, en una copia limpia de trabajo y desde Research/Invariancia82, ejecutar lo siguiente.

```sh
. ./entorno.sh
python -B replica/banco.py
python -B replica/correccion.py
python3 -B replica/resumen.py
```

El programa escribe las películas en build/r82/replica82 y las observaciones en build/r82/raw. Se usa el mismo procedimiento de lectura de los MP4 y las referencias del simulador entran en el cálculo de las métricas solo después de obtener las predicciones. La corrección experimental de la réplica no está habilitada en lector82.py.

Para repetir el análisis de sensibilidad del veto de puntuación sin recálculo del modelo, ejecutar `python3 -B auditoria/veto.py`. Solo prueba la condición de puntuación de 82 sobre admisiones de 81. No representa una medición validada de otro lector.

Para probar el lector comparativo 82B desde el mismo entorno ejecutar `python -B lector82b.py Caso1-1.mp4 Caso1-2.mp4`. El campo t90 entrega juntas las tres estimaciones. Para comprobar la correlación entre ejecución individual y por lotes sobre la réplica ejecutar `python -B replica/relectura.py`. La tabla se reconstruye con `python3 -B replica/exportar.py`.
