# Reproducción y datos externos

## Paquete de resultados

El ZIP incluye el directorio de esta ronda y el módulo histórico de métricas. En Research/Ciclos456, Python 3.12 y NumPy permiten recalcular las tablas de las 432 tomas y regenerar el panel local. El panel y la experiencia de color también se pueden abrir directamente sin servidores. El ZIP omite videos y dependencias experimentales de rondas anteriores.

```bash
PYTHONPATH=../Ciclos444 python3 -B metricas460.py
python3 -B panel460.py
```

## Repositorio completo

Se necesitan los [entornos y perfiles históricos de 450–454](../Ciclos450/Reproducir.md), Python con PyTorch, OpenCV, SciPy, scikit-learn, FFmpeg y los modelos sellados. Trabajar desde Research/Ciclos456 con las aserciones activas. Los comandos de evaluación son locales. [Método rojo](Metodo456.md), [umbrales](Percepcion457.md), [seguimiento geométrico](Seguimiento459.md) y [simulador](Banco460.md) detallan la preparación. Las ocho manos iniciales sirven para desarrollo. Los lectores se congelaron antes de abrir los resultados de las otras 48. El ensayo adicional tiene un sello separado.

```bash
source ./entorno.sh
mkdir -p "$Z10/nube"
CAP_RENDER=7 bash simular460.sh render
CAP_CPU=7 CAP_COLOR=2 bash simular460.sh capture
bash simular460.sh profiles
"$P" -B colisiones460.py
"$P" -B preparar460.py desarrollo examen replica
"$P" -B optica460.py desarrollo examen replica
"$P" -B mapa459.py desarrollo examen replica
"$P" -B evaluar460.py
"$P" -B perdida458.py
"$P" -B paridad460.py
"$P" -B paridad460.py --verificar
bash extra460.sh
"$P" -B revision460.py
"$P" -B -m unittest pruebas456 pruebasBanco460 pruebas460
"$P" -B pruebas459.py --paridad
"$P" -B panel460.py
node pruebasIdentidad456.cjs
node pruebasPanel460.cjs
```

La prueba final de seguimiento requiere las salidas de verdad459.sh. Las vistas necesitan Playwright y Chromium compatibles. Se cotejaron 27 archivos de entrada individual con sus lecturas por lotes, incluidas ambas tomas idénticas y la única ampliación de 460. Hubo ocho salidas de 460 y una discrepancia temporal máxima inferior a 0,000001 s. Ver [Paridad460.json](Paridad460.json).

En una copia independiente se puede reconstruir el desarrollo con datos458.py, formar460.py, combinar460.py y desarrollo460.py, tras crear los perfiles históricos, el dev.json de 453 y las matrices de 452. Estos pasos regeneran modelos o manifiestos y no son necesarios para evaluar los pesos entregados. El sello de 460 verifica archivos, pesos y sellos anteriores. El de 460R comprueba adicionalmente el criterio posterior y banco nuevo. Los sellos controlan integridad local, sin certificación externa de la fecha.

## Cómputo

[Manifiesto de matrices](nube/matrices.json) · [Registro de ejecución](nube/Nube.json) · [Cierre](nube/Restauracion.json)

Google Cloud Run utilizó cuatro NVIDIA L4 repartidas entre us-east4 y us-central1. El pico registrado fue de tres entrenamientos simultáneos. Se entrenaron 16 modelos de 1.800 pasos y lotes de 160. Las 4.608.000 presentaciones incluyen repeticiones. Había 3.632 secuencias de entrenamiento y 784 de verificación, de 256 manos históricas simuladas. Se enviaron matrices sintéticas de 38 ventanas y 124 variables, sin material personal. Se usan como referencia RGB en el banco 454 y copias de menor compresión en los bancos pareados anteriores. El entrenamiento se define en train458.py y nube/entrenar458.py. Los pesos para inferencia están en nube/pesos.

El costo de esta ronda se estima en USD 0,196 incluida la espera, unos USD 37,07 acumulados al sumar la estimación previa de USD 36,87. El campo acumulado del JSON solo abarca el proceso de la ronda. No se conciliaron factura ni créditos. Se retiraron dos trabajos, un bucket y una cuenta temporal. Se verificaron cero diferencias de servicios y roles respecto del inicio.

## Recepción de películas de investigación

El lector procesa un archivo local. La versión de investigación admite abstención, categorías y cifras. Hay que registrar el origen de cada referencia, la posición de la cámara y el sitio de compresión. Solicitar el protocolo y el permiso de uso, conservar los originales desidentificados en almacenamiento privado y mantener al mismo participante en una sola partición. No publicar los videos, sus hashes ni las predicciones individuales. El análisis de material externo aún está pendiente.

```bash
source ./entorno.sh
"$P" -B lector460.py --video "$VIDEO_LOCAL"
"$P" -B recepcion460.py "$PRIVADO/predicciones.json" --carpeta "$PRIVADO/videos"
"$P" -B recepcion460.py "$PRIVADO/predicciones.json" --referencias "$PRIVADO/referencias.csv"
```

La primera fase por carpeta procesa .mov, .mp4 o .m4v y escribe un archivo nuevo, sin leer anotaciones. La segunda exige cada SHA-256 una vez y correspondencia exacta con las películas procesadas. El CSV UTF-8 usa las columnas `sha256,seleccion,referencia,segundos`, separadas por comas, con punto decimal. La selección admite `incluida`, `descartada` o `desconocida`. Las referencias `T90`, `T95` y `visual` llevan un tiempo positivo. Para `sin_cruce_T90` y `sin_referencia` se deja vacío. Un descarte sin referencia no es un control. Solo usar `sin_cruce_T90` con evidencia explícita del no cruce durante la ventana. Reservar T90 para tiempos con la misma definición de inicio, tejido y final. En T95 y criterio visual se informa la diferencia entre métodos sin declarar aciertos T90. Para varias referencias sobre las mismas películas, preparar una tabla por método.

Se probó el flujo completo con un MP4 simulado y una referencia separada. Esta prueba confirma la operación del importador, sin demostrar validez en otras cámaras, resoluciones ni técnicas de presión.
