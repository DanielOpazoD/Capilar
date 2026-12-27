# Banco 637 y referencia de 642

Se conserva el diseño de [Banco630.md](../Ciclos630/Banco630.md). El sitio comprimido y la retirada se dan por conocidos. Se simulan 20 muestras de reposo y 101 observaciones entre 0 y 10 segundos en 13 zonas centrales y ocho periféricas. El lector 636 puede emitir un tiempo hasta 8 segundos o abstenerse.

| Uso | Serie | Primera semilla | Familias | Secuencias en tres exposiciones |
|---|---|---:|---:|---:|
| Desarrollo | j636 | 9.400.000 | 2.048 | 49.152 |
| Desarrollo | k636 | 9.500.000 | 2.048 | 49.152 |
| Desarrollo | d630 | 8.600.000 | 1.024 | 24.576 |
| Examen | e642 | 10.000.000 | 2.048 | 49.152 |
| Réplica | f642 | 10.100.000 | 2.048 | 49.152 |
| Confirmación | g643 | 10.200.000 | 2.048 | 49.152 |
| Confirmación | h643 | 10.300.000 | 2.048 | 49.152 |

Cada familia contiene una llegada, seis controles y una recuperación pendiente a los 8 s. Los mismos casos se observan con cámara de referencia, con ajuste local de tono y con deriva cromática. La unidad para medir incertidumbre es la familia. Cada etapa de evaluación tiene 98.304 observaciones de 4.096 familias. El protocolo [de confirmación](Confirmacion643.md) se añadió antes de abrir los resultados de selección. Cada réplica incluye 256 parejas por exposición donde una llegada y un control producen señales idénticas. Se comprueba que reciban la misma respuesta.

Los casos históricos empleados en desarrollo quedan excluidos de la prueba nueva. Las semillas de los exámenes no se superponen entre sí, con desarrollo, con h635 ni con el entrenamiento 638, que empieza en 10.400.000. Todas las réplicas comparten el simulador. La evaluación describe señales sintéticas y no cuantifica la transferencia a videos reales.

## Archivos y comprobaciones

Desde `Research/Ciclos637`, con un intérprete que disponga de NumPy, SciPy y PyTorch, se puede ejecutar lo siguiente. Las variables de dispositivo corresponden al Mac y pueden omitirse para usar CPU.

```bash
source entorno.sh
export CAPILAR_610=mps CAPILAR_616=mps CAPILAR_624=mps CAPILAR_631=mps
"$P" -B -m unittest pruebas_banco637
"$P" -Bu banco637.py j636 k636 d630
"$P" -Bu banco637.py e642 f642 --fase datos
"$P" -Bu banco637.py e642 f642 --fase cache
```

Para desarrollo deben existir los JSON y las cachés históricas en `build/ciclos630`. Se generan señales temporales y se exige igualdad byte por byte de las etiquetas y los parámetros de luz antes de publicar únicamente los bloques `raw*.npz` en `build/ciclos637`. En esta ejecución, la inferencia en MPS de 624 y 631 reprodujo exactamente cada variable de sus cachés en las 122.880 observaciones de desarrollo.

Las dos réplicas se construyen íntegramente en `build/ciclos637`. Para una reproducción desde cero se usa un destino limpio, pues los lectores previos pueden reutilizar archivos intermedios. La opción `--fase check` revisa el diseño sin calcular resultados. La fase `cache` prepara las características `_ref625.npz`, `_625.npz`, `_631.npz` y la referencia congelada `_636.npy` en el orden original. Comprueba la coherencia de las cifras sin calcular el rendimiento. Un NaN en la referencia indica abstención.

El nombre de cada banco concatena serie y exposición, por ejemplo `j636deriva`. Para inferencia, `blocks(bank, size=192)` entrega solo las observaciones z, q y pos. La función `cached(bank)` devuelve las características a, f y g. Las etiquetas se recuperan por separado con `rows(bank)`.
