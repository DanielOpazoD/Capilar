# 409 · Aprender la diferencia entre velocidades

Se parte de los 6.944 perfiles de entrenamiento históricos de 402 y se añaden 766 perfiles de 24 manos. Las 660 observaciones de verificación y las 420 de calibración se mantienen separadas por mano. Las pruebas de desarrollo con los bancos 400 y 406 solo se usan para explorar la decisión. La entrada es una matriz de 38 ventanas por 124 señales del mismo video. No se comunica el orden ni la pertenencia al trío en inferencia.

| Redes | Orden | Magnitud de la diferencia |
|---|---|---|
| 0–3 | Sin penalizar | Sin penalizar |
| 4–7 | Penalizado | Sin penalizar |
| 8–11 | Sin penalizar | Penalizada |
| 12–15 | Penalizado | Penalizada |

Los cuatro grupos usan la misma arquitectura de 402 con reconstrucción auxiliar y especialista activos. Comparten semillas, ejemplos y agrupación. En cada paso hay 40 recuperaciones y sus 40 detenciones, 44 perfiles aleatorios y 12 tríos completos. Se consideran los dos pares consecutivos y el par extremo de cada trío. La estimación diferenciable de tiempo es la media de la distribución de cada ejemplo. La penalización de orden es una función suave que penaliza especialmente los intervalos negativos o menores de 0,25 s. La penalización de magnitud usa la pérdida de Huber suavizada en la diferencia frente a los segundos programados. Sus pesos de entrenamiento son 0,55 y 1,4. En la verificación se evalúa cada perfil por separado y se selecciona el mínimo de la pérdida común.

Se programaron 2.500 pasos por red, con corte por tiempo a los 170 s por red revisado cada 100 pasos. El reparto de las cuatro tareas de Google Cloud Run coloca una semilla de cada variante en cada GPU L4. Se subieron únicamente los dos programas de entrenamiento y la matriz de entrenamiento y verificación sintética. Se comprobaron las huellas de estos archivos, la GPU, los pesos y sus valores finitos. Los pesos se incluyen en el paquete. [Registro de ejecución](Nube.json) y [matrices](matrices.json).

Para auditar los pesos sin conexión se usa verificar408.py. El coste estimado reutiliza el supuesto por segundo de la serie y el tiempo de espera del cliente. La confirmación final de consumo corresponde a la factura del proyecto.
