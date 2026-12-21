# Capilar 201 · Integración adaptativa y distribución temporal

[Modelo](../train201.py) · [Entrenador](entrenar201.py) · [Entradas](matrices.json) · [Pesos y pérdidas de selección](Entrenamiento.json) · [Comprobación en CPU](CPU.json) · [Registro de cómputo](Nube.json)

## Comparación

El ensayo usa dos semillas por familia y un diseño factorial. Las ocho redes emplean las mismas 38 ventanas, las dos referencias exteriores y la información de 13 zonas del pulpejo, con dos componentes de gradiente por zona. Un generador separado para el muestreo mantiene emparejados los índices de los lotes entre las cuatro familias de cada semilla. Los cambios de tamaño de las capas impiden interpretar esta condición como igualdad de las inicializaciones o de todas las operaciones aleatorias.

| Archivos de pesos | Agregación | Distribuciones temporales | Parámetros por modelo |
|---|---|---:|---:|
| 0 y 1 | Media | 1 | 263.829 |
| 2 y 3 | Adaptativa | 1 | 264.034 |
| 4 y 5 | Media | 4 | 264.219 |
| 6 y 7 | Adaptativa | 4 | 264.424 |

La integración adaptativa añade resúmenes temporales de tres y siete ventanas, ruido local y desviación espacial, junto con pesos aprendidos por zona. La mezcla temporal combina cuatro distribuciones de fecha con pesos estimados sobre la propia secuencia. El resumen usa una red recurrente bidireccional. La inferencia es retrospectiva.

El [manifiesto de las matrices](matrices.json) coincide byte por byte con el del ciclo 195. Se verificaron la huella del banco completo, los cuatro arreglos de datos y las parejas de etiquetas antes de la transferencia. La matriz de entrenamiento incluye 6.285 perfiles sintéticos, con 5.709 históricos y 576 nuevos de 144 manos con cuatro tomas por mano. Todas las familias pueden extraer perfiles de los dos rangos de duración agregados en el 195. El lote de 96 reúne 12 parejas históricas, 12 parejas adicionales y 48 perfiles históricos de muestreo aleatorio.

Los 1.915 perfiles de 143 se usaron para elegir los pesos de menor pérdida de verificación. Las métricas sobre ellos informan del desarrollo del modelo y no permiten estimar el rendimiento en manos independientes.

## Reproducción

La [auditoría](auditar.py) coteja pesos, código, manifiesto, presupuesto y registro de cierre sin conexiones ni dependencias externas. El segundo comando requiere el banco sintético local, NumPy y PyTorch. Puede usarse la matriz original del 195, que comparte la misma huella. Las diferencias de redondeo dependen del equipo.

```sh
python3.12 -B auditar.py
python3.12 -B comprobar.py --banco ../../../build/ciclos198/banco201.npz
```

La [imagen de ejecución](Dockerfile) recibe el banco y dos scripts en una carpeta de solo lectura. El programa comprueba la disponibilidad de CUDA y la huella del archivo. Usa PILOTO_SALIDA y PILOTO_PROYECTO para el almacenamiento privado y el proyecto. En los dos trabajos, GRUPO e índice de tarea CLOUD_RUN_TASK_INDEX identifican las redes correspondientes. Cada tarea entrena dos modelos sucesivos. Los trabajadores tienen permiso para crear objetos solo bajo el prefijo de resultados. No se enviaron videos, datos personales ni perfiles de examen a la nube.
