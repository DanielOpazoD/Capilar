# Capilar 189 · Entrenamiento retrospectivo en Google Cloud

[Diseño de la red](../train189.py) · [Control de entradas](matrices.json) · [Ficha de cada red](Entrenamiento.json) · [Pruebas de sensibilidad](Sondas.json) · [Ejecución y cierre](Nube.json)

## Cómo se aisló cada cambio

Los cuatro grupos tienen la misma arquitectura y utilizan las mismas dos semillas. El diseño es acumulativo. Cada comparación entre grupos vecinos evalúa lo que cambia al añadir un componente sobre los anteriores. No separa todas sus interacciones posibles.

| Pesos | Componente incorporado |
|---|---|
| 0 y 1 | Distribución de T90 y clase de ausencia de cruce. |
| 2 y 3 | Pérdida auxiliar que favorece una mayor puntuación para la recuperación que para su detención asociada. |
| 4 y 5 | Una GRU unidireccional aprende a pronosticar cómo se vería el color un segundo después en controles. El clasificador recibe los errores de pronóstico por zona sin transmitir gradientes al pronosticador. |
| 6 y 7 | Se incorporan posición, gradientes locales, contrastes entre vecinos, diferencia al centro y momentos espaciales orientados. |

Todas las redes usan lotes de 96 secuencias. El muestreo reúne 24 recuperaciones con sus 24 controles y añade 48 secuencias aleatorias. El emparejamiento interviene en el muestreo de todas las ramas. La pérdida adicional se activa a partir del segundo grupo. Los índices de pareja solo intervienen en el entrenamiento y la comprobación. Cada inferencia toma un único perfil.

La matriz sintética se cotejó con el perfil de cada campaña antes del envío. Se verificaron las dimensiones, la ausencia de valores no finitos, la identidad de la mano dentro de cada pareja, el desenlace opuesto, la corrección de índices al concatenar matrices y la separación entre conjuntos. Se usaron 5.709 perfiles de 716 manos de las campañas 125, 131 y 137, con 1.432 parejas. La selección de pesos utilizó 1.915 perfiles de 240 manos de la campaña 143, con 480 parejas. Las filas del 143 participaron en esa selección. Las cifras que siguen son diagnósticos del desarrollo y carecen de validez como examen independiente.

Los datos transferidos fueron las matrices de perfiles y etiquetas sintéticas, con dos archivos Python. La imagen se construyó a partir del [Dockerfile](Dockerfile). El entrenamiento no necesitó las películas ni identificadores personales. Los resultados se guardaron en un contenedor privado de almacenamiento con permisos de creación limitados a la carpeta de resultados para el trabajador. Las redes se cargan como matrices NumPy sin permitir objetos serializados con pickle.

## Cómo repetir las comprobaciones

Desde esta carpeta, con las aserciones activadas, la [auditoría](auditar.py) comprueba los registros locales, los archivos de pesos y los costos sin credenciales ni servicios externos.

```sh
python3.12 -B auditar.py
```

En el repositorio completo, con NumPy y PyTorch, estos dos comandos permiten repetir la verificación de pérdidas y las pruebas de sensibilidad. Se requieren los archivos locales de desarrollo. El redondeo puede variar entre equipos.

```sh
python3.12 -B comprobar.py --banco ../../../build/ciclos186/banco189.npz
python3.12 -B sondas.py ../../../build/ciclos186/banco189.npz ../../../build/ciclos186/z143.npz
```

Para reconstruir el entrenamiento se usa el [programa](entrenar189.py) en una carpeta de lectura con train189.py y banco189.npz. Dos trabajos de Cloud Run tienen GRUPO 0 y 1, respectivamente, con dos tareas por trabajo. Cada tarea entrena dos modelos secuenciales. La ejecución usa PILOTO_SALIDA para el nombre del contenedor y PILOTO_PROYECTO para el proyecto, además de CLOUD_RUN_TASK_INDEX. El programa exige CUDA y verifica la huella de las matrices antes de entrenar.
