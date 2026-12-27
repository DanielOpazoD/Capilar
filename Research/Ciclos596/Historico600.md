# Capilar 600 · Repetición de las siete evaluaciones históricas

[historico600.py](historico600.py) recupera la señal pasiva de las 15.992 observaciones del [registro comparativo de 588B](../ModeloActual/Comparacion588B.csv). Permite comparar los alumnos con los lectores anteriores en las mismas tomas. El banco histórico ya se utilizó para comparar versiones. No equivale a un conjunto prospectivo de validación ni a 15.992 videos independientes.

## Qué se reconstruye

| Bancos de 588 | Filas | Fuentes pasivas antes de repetir |
|---|---:|---:|
| Cuadros Swift | 328 | 224 |
| Habitual e iluminación difícil | 10.240 | 3.840 |
| Sombras y reflejos, original y réplica | 3.936 | 480 |
| Brillo solapado, original y réplica | 1.488 | 240 |
| **Total** | **15.992** | **4.784** |

En Swift se reutiliza el archivo de origen, incluidas las diez capturas que carecen de soporte suficiente. En las familias habituales y difíciles se reconstruyen tres secuencias pasivas por familia, correspondientes a llegada, detención y llegada tardía. Cinco controles por familia comparten la señal pasiva de llegada. En los otros cuatro bancos hay una única señal pasiva por familia. Se modifican externamente las respuestas a dos iluminadores y la causa asignada a la misma serie pasiva.

Para cada fila se vuelve a calcular la representación de 101 × 60 de la época y se exige coincidencia exacta con la matriz guardada, incluidos los elementos ausentes. A continuación se aplica la extracción de 32 canales definida en [banco596.py](banco596.py) con las mismas entradas de cámara. Los fallos se conservan con el tensor de rechazo a cero. Solo se procesa una vez cada fuente pasiva de una familia, antes de expandir la matriz para conservar el orden de todas las tomas.

Los tiempos de 582 y 588B se leen del [registro por toma](../Ciclos584/Comparacion588.csv) y se comprueban las familias, las causas y las referencias de cada fila. La serie de 582 se compara además con las salidas numéricas originales. Para 594 se recalculan los tres brazos de cámara de 591 sobre la representación pasiva original y se aplica la unión de 593 con su umbral congelado. Se usa el lector principal. La regla experimental de luz continua de 594C queda fuera.

El archivo historico.npz contiene x de forma 15.992 × 101 × 32 y los tres vectores c582, c588b y c594 con NaN en las abstenciones. La red evaluada únicamente debe leer x. El archivo historico.json conserva el mismo orden, con identificador compuesto por banco e identificador original separados por una barra, grupo numérico original, caso, verdad y banco. Esta separación evita presentar al alumno las causas, los tiempos o las decisiones del profesor.

## Interpretación

En este experimento hay 2.096 recuperaciones, 11.864 controles y 2.032 llegadas posteriores a ocho segundos. La construcción favorece a un observador con dos luces moduladas. Ante señales idénticas, cualquier lector pasivo determinista debe dar la misma respuesta, aunque las etiquetas indiquen situaciones diferentes. Un fallo en una copia indica que los datos admiten más de una explicación. Los resultados de estos bancos se deben informar separados de los bancos nuevos de cámara, por familia y por modalidad. No estiman la frecuencia clínica de esos errores.

## Ejecución local

Se requiere haber generado previamente las matrices y las señales de [Ciclos584](../Ciclos584/reproducir588.sh), conservando build/ciclos584/camara588. El script usa los pesos que ya están en el repositorio y no necesita servicios de nube. Desde Research/Ciclos596, con Python 3.12, NumPy y PyTorch en Apple Silicon, se puede ejecutar lo siguiente.

    export CAPILAR_PYTHON=python3
    source entorno.sh
    CAPILAR_591=mps "$P" -B historico600.py
    "$P" -B -m unittest pruebas600h

En CPU se omite la asignación CAPILAR_591=mps. Las [pruebas](pruebas600h.py) controlan los denominadores, los clones y las métricas por banco y lector frente a la tabla de referencia. Se admite una diferencia de 0,0001 s en el error medio debido al redondeo publicado.
