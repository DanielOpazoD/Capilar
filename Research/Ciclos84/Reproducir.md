# Reproducción de los ciclos 84–88

## Auditar desde el paquete

El paquete incluye los modelos y las decisiones de cada ronda, las lecturas y las películas de ejemplo. No incluye las grabaciones personales, la nube privada, los bancos completos ni la cadena histórica de lectores. Para recalcular las estadísticas y verificar los archivos sellados desde esta carpeta basta Python estándar sin optimizaciones.

    python3 -B verificar.py
    python3 -B auditoria/pruebas.py

El panel abre localmente con los MP4 de las subcarpetas. Se verificó con Chrome, Node y playwright-core mediante comprobar.cjs. El lote de confirmación se almacena en r89. No es un sexto entrenamiento. Los remuestreos e intervalos se explican en [auditoría](auditoria/README.md).

## Analizar una grabación

Para inferir es necesario el repositorio Capilar con sus pesos y dependencias anteriores. Desde Research/Ciclos84, cargar el entorno de la serie. El proyecto original usa Python 3.12 con NumPy, OpenCV, SciPy, scikit-learn y PyTorch. En el Mac del proyecto se puede sustituir python por ../../build/r63/verificar/.venv/bin/python.

    . ./entorno.sh
    python -B pruebas.py
    python -B lectorCiclos.py r89/muestra0-0.mp4
    python -B entrada/diagnostico.py r89/muestra0-0.mp4

La orden por defecto ejecuta el campeón experimental seleccionado antes de la confirmación. El parámetro opcional --ciclo selecciona una propuesta concreta. Las lecturas se producen localmente y no actualizan las aplicaciones. Las mediciones son retrospectivas. Se espera encuadre vertical 9∶16, pulpejo visible al principio, retirada identificable del dedo que presiona y unos 10 s de observación posterior. El origen del tiempo es el comienzo de la retirada. Un T90 nulo significa abstención. Un posible movimiento al inicio de una grabación breve nunca se convierte automáticamente en T90.

## Reconstrucción desde fuentes

1. En una copia separada conservar los bancos y pesos de Capilar 83 y sus antecedentes. Revisar [el protocolo](Protocolo.md), [el método de 83](../Optica83/Metodo.md) y las definiciones del [simulador](simulador/README.md). Los grupos se separan por mano. Los datos nuevos se preparan en build/ciclos84. La captura puede calcular observaciones y referentes antes de llevar a cabo el examen, siempre sin abrir métricas.
2. Ejecutar datos.py dev y datos.py K para cada lote K de 84 a 89. El método de desarrollo de 84 tiene 2.810 perfiles de entrenamiento, 466 de selección de paso y 1.308 de calibración. Desde 85 se incorporan los 946 perfiles ya publicados del examen principal de 83, resultando 3.616 y 606 para entrenamiento y selección de paso. Los 1.308 de calibración se mantienen aparte. La selección repetida sobre esta calibración puede ser optimista. Los datos de las otras propuestas no computan como validación del campeón.
3. Crear los bancos con banco.py 84, ampliar.py 85, banco86.py 86 y banco86.py 87. En 87 se puede copiar directamente banco86.npz como banco87.npz ya que el contenido es idéntico. parejas88.py añade una columna de índices de entrenamiento a ese banco. Ninguna red recibe claves, referencias ni el índice de su pareja durante la inferencia. Los dos primeros ciclos reciben 37 rasgos en cada una de 38 ventanas. A partir de 86 se añaden 78 señales espaciales.
4. Cada carpeta contiene su código exacto de entrenamiento. La comprobación ensayar.py K ejecuta cuatro pasos en CPU por familia. En GPU se ejecutó entrenarK.py en dos grupos de tres tareas. Cada tarea entrenó dos redes con 3.000 pasos de 96 presentaciones. Las fichas de Entrenamiento.json registran firma del código, banco, selección de paso, versión de PyTorch y tiempos. Las tareas de pago no se relanzan al verificar ni al medir. Las variaciones de cálculo pueden alterar redes reentrenadas.
5. Los resultados se depositan en build/ciclos84/K/gpu. Solo en una nueva copia de desarrollo sin sello se usa ciclo.py K develop para 84 y 85, e iterar.py K develop desde 86. Una vez registrada la política se ejecuta seal y posteriormente evaluate. Los lectores publicados con sus sellos permiten repetir evaluate sin reentrenar. Confirmar con iterar.py 89 evaluate una vez comprobado Cierre.json. Los diagnósticos auxiliares se obtienen con comun.py, ablation.py y repetir.py. El panel se genera con panel.py. No mezclar los lotes en un único porcentaje de precisión.
6. Las notas de revisión de Gemini se encuentran en Neon.md de cada ciclo. Se enviaron el diseño y las estadísticas agregadas de simulaciones. Las respuestas son sugerencias técnicas, no resultados ni validaciones de los expertos. Las hipótesis y las reglas concretas registran qué se implementó.
