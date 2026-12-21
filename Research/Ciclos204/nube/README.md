# Capilar 207 · Ensayo de detenciones cercanas al T90

[Modelo](../train207.py) · [Entrenador](entrenar207.py) · [Manifiesto del banco](matrices.json) · [Pérdidas de entrenamiento](Entrenamiento.json) · [Comprobaciones locales](CPU.json) · [Ejecución y coste](Nube.json)

## Diseño de entrenamiento

Las cuatro familias utilizan dos semillas. El muestreo dispone de un generador separado que mantiene los mismos índices de entrenamiento entre las familias para cada semilla. Se reutilizan las observaciones sintéticas del 201. Se comprobó la igualdad exacta de las entradas de 38 ventanas y 92 variables, y de las primeras cuatro columnas de etiquetas. Las nuevas columnas aportan supervisión durante el entrenamiento. El lector de una toma recibe únicamente las observaciones.

| Pesos | Referencia e integración zonal | Penalización adicional de detenciones | Parámetros |
|---|---|---|---:|
| 0 y 1 | Media | Desactivada | 298.681 |
| 2 y 3 | Adaptativa | Desactivada | 298.886 |
| 4 y 5 | Media | Activa | 298.681 |
| 6 y 7 | Adaptativa | Activa | 298.886 |

La condición adaptativa pondera por canal las dos referencias según ruido y seguimiento. También incorpora información temporal a dos escalas y pesos espaciales aprendidos para las 13 zonas del tejido. Las dos intervenciones se prueban juntas en este factor.

Las cuatro familias aprenden a predecir el T90, la suficiencia a dos márgenes, las detenciones cercanas y el déficit de color. El coste adicional de las familias 2 y 3 refuerza la distinción entre recuperación y control emparejados al penalizar el exceso de confianza en el cruce del control. La incertidumbre de la fecha y las bandas del déficit óptico se calculan por separado. El lector sigue siendo retrospectivo.

| Banco | Perfiles | Cruces | Controles con recuperación entre 85 y menos de 90 % | Perfiles con trayectoria de referencia |
|---|---:|---:|---:|---:|
| Entrenamiento | 6.285 | 2.858 | 2.054 | 5.423 |
| Selección 143 | 1.915 | 862 | 589 | 1.819 |

La [generación de etiquetas](../datos204.py) usa la detención simulada y el déficit residual. Los casos nulos y la campaña 192 quedan fuera de la pérdida por trayectoria. Se verificó que sus 38 columnas de déficit estuvieran a cero al desactivar la máscara. Las observaciones y etiquetas son sintéticas. No se enviaron imágenes, datos identificativos o casos del examen a Google Cloud.

## Cómo interpretar las métricas

La campaña 143 selecciona los pesos con menor pérdida de verificación. Los números de esta carpeta son controles de desarrollo que requieren contraste en un examen independiente. Los resultados por familia son promedios de las métricas individuales de ambas semillas.

La salida de cruce estima si se recuperará el 90 % del color en el horizonte considerado. La puntuación de probabilidad ordenada (RPS) resume el error cuadrático de las probabilidades temporales acumuladas. El Brier cuantifica el error cuadrático de una probabilidad respecto del desenlace binario. El margen de 0,50 s al evaluar la suficiencia se aplica a la media temporal condicionada al cruce. Para los tres errores, una cifra menor es mejor.

La pérdida óptica estima tres cuantiles 0,1, 0,5 y 0,9 con pesos mayores cerca del déficit de 0,10. Al depender del valor simulado, la ponderación modifica la distribución que aprende la red. Se informa la frecuencia observada con que la referencia queda dentro de la banda y su ancho en unidades de déficit. No se presupone una cobertura del 80 %. El análisis del subconjunto de déficit 0,08–0,12 usa la verdad de referencia solo para clasificar ventanas y es descriptivo. Las ventanas de una secuencia no son observaciones independientes.

## Reproducción

La [auditoría](auditar.py) funciona con la biblioteca estándar y las aserciones activas. El segundo comando requiere PyTorch, NumPy y la matriz local. Las diferencias de redondeo pueden variar entre equipos.

```sh
python3.12 -B auditar.py
python3.12 -B comprobar.py --banco ../../../build/ciclos204/banco207.npz
```

La [imagen de trabajo](Dockerfile) recibe dos programas y la matriz sintética en una carpeta de lectura. El programa comprueba la huella del banco y la disponibilidad de CUDA. Dos trabajos de Cloud Run tienen GRUPO 0 y 1, con dos tareas por trabajo. Se usa CLOUD_RUN_TASK_INDEX para asignar dos redes a cada tarea. PILOTO_SALIDA y PILOTO_PROYECTO identifican el contenedor privado y el proyecto. El trabajador únicamente puede crear objetos bajo el prefijo de resultados.
